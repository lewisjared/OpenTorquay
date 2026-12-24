"""Exercise the same C++ state machine compiled into the bridge."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class LightTests(unittest.TestCase):
    def test_torquay(self):
        source = r"""
#include "torquay.h"
#include <cassert>
#include <initializer_list>

int main() {
  TorquayLearning learning;
  assert(!learning.accept(42,0,0,0));
  learning.arm(1,0);
  assert(!learning.accept(42,0,0,30000));
  learning.arm(2,0);
  assert(!learning.accept(42,42,0,100));
  learning.arm(1,0);
  assert(!learning.accept(42,43,0,100));
  learning.arm(1,0);
  assert(learning.accept(42,0,43,29999)==1);
  assert(!learning.accept(44,0,43,29999));
  learning.arm(2,UINT32_MAX-300);
  assert(learning.accept(43,42,0,200)==2);
  TorquayLight m;
  assert(!m.tick(0));
  m.restore(-1100);
  assert(!m.on && !m.calibrated && !m.tick(5000));
  assert(m.quantize(.1f)==10 && m.quantize(.55f)==50 && m.quantize(.95f)==100);
  for (int start : {10,50,100}) {
    for (int target : {10,50,100}) {
      for (bool power : {true,false}) {
        m.correct(power,start);
        assert(!m.tick(0));
        m.request(true,target/100.0f);
        int ons=0, offs=0;
        for (int t=0;t<=8000;t+=50) {
          int cmd=m.tick(t);
          if (cmd==0x5C) ++offs;
          if (cmd==0x5B) ++ons;
        }
        int steps=start==target ? 0 : (m.next(start)==target ? 1 : 2);
        assert(offs==steps && ons==steps+(!power || !steps));
        assert(m.target==-1 && m.on && m.level==target);
        TorquayLight restored;
        restored.restore(m.saved());
        assert(restored.level==target && restored.calibrated && restored.on && !restored.tick(0));
      }
    }
  }
  m.correct(true,50);
  m.request(true,1);
  assert(m.tick(0)==0x5C && !m.tick(499) && m.tick(500)==0x5B && m.level==10);
  assert(!m.tick(2499) && m.tick(2500)==0x5C && m.tick(3000)==0x5B && m.level==100);
  m.request(false,0);
  assert(m.tick(4000)==0x5C);
  m.request(true,1);
  assert(!m.tick(4600) && m.tick(7200)==0x5B && m.level==100);
  m.observe(0xBC,8000);
  m.observe(0xBC,8500);
  assert(m.level==50 && m.on && !m.tick(8501));
  m.observe(0xBC,9000);
  m.observe(0xBC,12500);
  assert(m.level==50 && m.on);
  m.request(true,1);
  assert(m.tick(13000)==0x5C);
  m.observe(0xBC,13500);
  assert(m.level==10 && m.on && !m.tick(14000));
  m.observe(0x5C,15000);
  m.observe(0x5C,15100);
  assert(!m.on && m.saved()==-10 && !m.tick(16000));
  m.observe(0x5B,19000);
  assert(m.on && m.level==10 && !m.tick(19500));
}
"""
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / 'lights'
            subprocess.run(['c++', '-std=c++17', '-I', str(Path(__file__).parent),
                            '-x', 'c++', '-', '-o', exe], input=source, text=True, check=True)
            subprocess.run([exe], check=True)
