import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
from train_quantize import make_windows, quantize_int8, ROOT

class TestTinyML(unittest.TestCase):
    def test_dataset_shape_and_reproducible(self):
        X1, y1 = make_windows(10); X2, y2 = make_windows(10)
        self.assertEqual(X1.shape, (30, 12)); self.assertTrue(np.allclose(X1, X2))
    def test_quantize_range(self):
        q, s = quantize_int8(np.array([[0.5, -1.0]]))
        self.assertEqual(q.dtype, np.int8); self.assertLessEqual(np.abs(q).max(), 127); self.assertGreater(s, 0)
    def test_results_and_header(self):
        r = json.loads((ROOT/"results/results.json").read_text())
        self.assertGreater(r["accuracy_float32"], 0.9)
        self.assertGreater(r["accuracy_int8_weights_simulated"], 0.9)
        self.assertLess(r["weight_storage_int8_bytes"], r["weight_storage_float32_bytes"])
        hdr = (ROOT/"firmware/tinyml_weights.h").read_text()
        self.assertIn("tinyml_w1_int8[192]", hdr); self.assertIn("not on-target", hdr)

if __name__ == "__main__":
    unittest.main()
