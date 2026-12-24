#pragma once
#include <cstdint>

// Inferred state only. Signed percent stores power and the last level.
// Add 1000 to the magnitude until a person confirms the initial level.
struct TorquayLight {
  bool ready = false, publishing = false, calibrated = false, on = false;
  int level = 100;
  int target = -1;  // -1 idle, 0 off, otherwise percent
  uint32_t off_at = 0, changed = 0;
  bool recent_off = false, cycling = false, settling = false;

  static int quantize(float brightness) {
    return brightness < .30f ? 10 : brightness < .75f ? 50 : 100;
  }
  static int next(int value) { return value == 100 ? 50 : value == 50 ? 10 : 100; }
  void restore(int saved) {
    on = saved > 0;
    int magnitude = on ? saved : -saved;
    calibrated = magnitude < 1000;
    level = magnitude % 1000;
    ready = true;
  }
  int saved() const { return (on ? 1 : -1) * (level + (calibrated ? 0 : 1000)); }
  void correct(bool power, int value) {
    *this = TorquayLight{};
    restore(power ? value : -value);
  }
  void observe(int cmd, uint32_t now) {
    target = -1;
    cycling = settling = false;
    bool power = cmd == 0xBC ? !on : cmd == 0x5B;
    if (on && !power) { recent_off = true; off_at = now; }
    if (!on && power && recent_off && now - off_at < 3000) level = next(level);
    on = power;
    if (on) recent_off = false;
  }
  void request(bool power, float brightness) {
    target = power ? quantize(brightness) : 0;
  }
  // Advance one RF step only when the shared transmitter is available.
  int tick(uint32_t now) {
    if (recent_off && now - off_at >= 3200) recent_off = false;
    if (target < 0) return 0;
    if (!target) {
      observe(0x5C, now);
      return 0x5C;
    }
    if (!on) {
      if (recent_off && now - off_at < 500) return 0;
      if (recent_off && (!cycling || target == level || now - off_at >= 2800)) return 0;
      if (recent_off) level = next(level);
      recent_off = cycling = false;
      on = true;
      changed = now;
      settling = true;
      if (target == level) target = -1;
      return 0x5B;
    }
    if (level == target) {
      target = -1;
      return 0x5B;
    }
    if (settling && now - changed < 2000) return 0;
    on = settling = false;
    recent_off = cycling = true;
    off_at = now;
    return 0x5C;
  }
};

// Each package instance has a distinct room key.
template<char Room> inline TorquayLight &torquay_lamp() {
  static TorquayLight lamp;
  return lamp;
}

struct TorquayLearning {
  int slot = 0;
  uint32_t started = 0;
  void arm(int room, uint32_t now) { slot = room; started = now; }
  bool active(uint32_t now) const { return slot && now - started < 30000; }
  int accept(int candidate, int a, int b, uint32_t now) {
    int room = active(now) ? slot : 0;
    slot = 0;
    if (!candidate || candidate == a || candidate == b || (room == 1 ? a : b)) return 0;
    return room;
  }
};

inline TorquayLearning &torquay_learning() {
  static TorquayLearning learning;
  return learning;
}
