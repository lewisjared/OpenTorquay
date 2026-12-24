"""Compile the ESPHome encoder and decoder together with synthetic room IDs."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class BridgeTest(unittest.TestCase):
    def test_radio_roundtrip(self):
        root = Path(__file__).parent
        encode = (root / 'bridge.yaml').read_text().split('!lambda |-')[1].split('      - delay:')[0]
        decode = (root / 'eglo-bridge.yaml').read_text().split('lambda: |-')[1]
        decode = decode.replace('${eglo_a_prefix}', '0x1234').replace('${eglo_b_prefix}', '0x5678')
        source = """
#include "torquay.h"
#include <cassert>
#include <cstdint>
#include <cstddef>
#include <vector>
#define ESP_LOGI(...)
#define id(x) x
uint32_t now = 0;
uint32_t millis() { return now; }
int learned_a = 0, learned_b = 0;
struct Discover { void execute(int) {} } discover;
TorquayLight lamp;
struct Sink {
  int last = -1, calls = 0;
  void execute(int cmd, bool send) {
    assert(!send);
    if (cmd == 0xBC) lamp.observe(cmd, now);
    last = cmd;
    ++calls;
  }
} command_a, command_b;
std::vector<int32_t> encode(int word) {
""" + encode + """
}
void decode(const std::vector<int32_t>& x) {
""" + decode + """
}
int main() {
  auto tap = encode(0x1234BC);
  tap.resize(49);
  tap.push_back(-5000);
  lamp.correct(false,10);
  for (auto t : {0,34,68,158,192,226}) { now=t; decode(tap); }
  assert(lamp.on && lamp.level==10 && command_a.calls==1);
  // A missing repeat within a single hold must not cause a second toggle.
  command_a = {};
  lamp.correct(true,100);
  for (auto t : {500,534,602,636,670}) { now=t; decode(tap); }
  assert(!lamp.on && command_a.calls==1);
  // A quick second press from off must advance exactly one brightness step.
  for (auto t : {750,784,818}) { now=t; decode(tap); }
  assert(lamp.on && lamp.level==50 && command_a.calls==2);
  command_a = {};
  now += 500;
  // Replay measured remote frame gaps for ten taps, including two 146 ms gaps.
  lamp.correct(true,10);
  for (auto gap : {0,34,34,146,34,34,34,671,34,34,146,34,34,198,34,34,34,
                   676,34,34,34,979,34,34,34,38,815,34,34,34,38,1226,34,34,34,38,598,34,34,34}) {
    now += gap;
    decode(tap);
  }
  // Two presses start 214 ms after the preceding accepted toggle.
  assert(command_a.calls==8 && lamp.on && lamp.level==100);
  for (int spacing : {191,197,209,249,250,306,425,432}) {
    now += 4000;
    command_a = {};
    lamp.correct(false,50);
    uint32_t start = now;
    for (int dt : {0,34,68,spacing,spacing+34,spacing+68}) {
      now = start + dt;
      decode(tap);
    }
    assert(command_a.calls == (spacing < 250 ? 1 : 2));
    assert(lamp.on == (spacing < 250));
  }
  // A rejected press must not extend the window, including at clock rollover.
  command_a = {};
  for (int dt : {0,34,160,194,320,354}) {
    now = UINT32_MAX - 200u + dt;
    decode(tap);
  }
  assert(command_a.calls == 2);
  command_a = {};
  now += 500;
  for (int cmd : {0,21,13,9,10,1,188,14,22,20,6,8}) {
    auto a = encode(0x123400 | cmd);
    assert(a.size() == 300);
    decode(a);
    assert(command_a.last == cmd && command_a.calls == 1 && !command_b.calls);
    decode(encode(0x567800 | cmd));
    assert(command_b.last == cmd && command_b.calls == 1 && command_a.calls == 1);
    command_a = {}; command_b = {};
    now += 500;
    a.resize(50);
    decode(a);
    assert(!command_a.calls);
    for (int i=0; i<90; ++i) {
      now += 34;
      decode(a);
    }
    assert(command_a.calls == 1 && command_a.last == cmd);
    command_a = {};
    decode(encode(0x999900 | cmd));
    assert(!command_a.calls && !command_b.calls);
  }
}
"""
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / 'roundtrip'
            subprocess.run(['c++', '-std=c++17', '-I', str(root), '-x', 'c++', '-', '-o', exe],
                           input=source, text=True, check=True)
            subprocess.run([exe], check=True)
