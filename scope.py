"""Convert scope CSV (seconds, volts by default) to signed pulse widths in us."""
import argparse
import csv
import math
from pathlib import Path


def pulses(rows, threshold, hysteresis):
    previous = start = high = None
    for time, volts in rows:
        if previous is not None and time <= previous:
            raise ValueError("Time must increase. Export one acquisition per file.")
        previous = time
        if high is None:
            high = volts >= threshold
            continue
        if (high and volts < threshold - hysteresis) or (
            not high and volts > threshold + hysteresis
        ):
            if start is not None:
                yield (time - start) * (1 if high else -1)
            high = not high
            start = time
    # Discard both partial pulses at the acquisition boundaries.


def samples(path, x, y, scale):
    with path.open(encoding="utf-8-sig") as stream:
        started = False
        increment_col = None
        for n, row in enumerate(csv.reader(stream), 1):
            if not row:
                continue
            if not started:
                labels = [cell.strip().lower() for cell in row]
                if "increment" in labels and labels[0] == "x" and x == 1:
                    increment_col = labels.index("increment")
                    continue
                if increment_col is not None:
                    # Indexed Rigol CSV puts seconds per sample in the units row.
                    try:
                        step = float(row[increment_col])
                    except (IndexError, ValueError):
                        raise ValueError("Missing Rigol sample increment") from None
                    if not math.isfinite(step) or step <= 0 or scale != 1e6:
                        raise ValueError("Expected positive Rigol increment in seconds")
                    scale = step * 1e6
                    increment_col = None
                    continue
            try:
                t, v = float(row[x-1]) * scale, float(row[y-1])
                if not (math.isfinite(t) and math.isfinite(v)):
                    raise ValueError
            except (ValueError, IndexError):
                if started:
                    raise ValueError(f"Invalid sample on line {n}") from None
                continue
            started = True
            yield t, v
        if not started:
            raise ValueError("No numeric samples. Check column numbers and CSV format.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--time-col", type=int, default=1, help="one-based column")
    p.add_argument("--volts-col", type=int, default=2, help="one-based column")
    p.add_argument("--unit", choices=["s", "ms", "us"], default="s")
    p.add_argument("--threshold", type=float, required=True, help="midpoint in volts")
    p.add_argument("--hysteresis", type=float, default=0.1, help="volts either side")
    a = p.parse_args()
    if min(a.time_col, a.volts_col) < 1 or a.hysteresis < 0:
        p.error("Use positive column numbers and nonnegative hysteresis.")
    scale = {"s": 1e6, "ms": 1e3, "us": 1}[a.unit]
    try:
        widths = list(pulses(samples(a.file, a.time_col, a.volts_col, scale),
                             a.threshold, a.hysteresis))
    except (ValueError, OSError) as e:
        p.error(str(e))
    if not widths:
        p.error("No complete pulses. Check threshold, time window and channel.")
    print("pulse,signed_us")
    for i, width in enumerate(widths, 1):
        print(f"{i},{width:.3f}")


if __name__ == "__main__":
    main()
