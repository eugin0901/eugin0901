import unittest
from sfx import plan, safe, ROOT

class Tests(unittest.TestCase):
    rows = [dict(id="test", path="audio/a.wav", source="test",
                 duration_ms=800, sync_ms=200)]
    def cue(self, **kwargs):
        return plan(self.rows, {"cues": [dict(id="test", event_seconds=1, **kwargs)]})["cues"][0]
    def test_sync(self):
        self.assertAlmostEqual(self.cue()["start_seconds"], .8)
    def test_speed(self):
        self.assertAlmostEqual(self.cue(speed=2)["start_seconds"], .9)
    def test_end(self):
        self.assertAlmostEqual(self.cue(align="end")["start_seconds"], .2)
    def test_negative_start(self):
        v=plan(self.rows, {"cues":[dict(id="test", event_seconds=.05)]})["cues"][0]
        self.assertEqual(v["start_seconds"],0)
        self.assertAlmostEqual(v["trim_source_seconds"], .15)
    def test_bad_speed(self):
        with self.assertRaises(ValueError): self.cue(speed=0)
    def test_bad_anchor(self):
        with self.assertRaises(ValueError): self.cue(align="start")
    def test_path(self):
        with self.assertRaises(ValueError): safe("../outside")
        self.assertEqual(safe("catalog.json"), ROOT/"catalog.json")
if __name__ == "__main__":
    unittest.main()
