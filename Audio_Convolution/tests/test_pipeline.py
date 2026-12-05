"""Exercise the public entry point with temporary artificial fixtures only."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from convolution_pipeline import run
from single_wall_demo import wall_ir


class PipelineTest(unittest.TestCase):
    def test_four_synthetic_routes(self):
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory)
            cfg=json.loads((ROOT/"config.legacy.json").read_text(encoding="utf8"))
            cfg["fs"]=8000
            rng=np.random.default_rng(100)
            x=rng.normal(0,.08,2800)
            dry=base/cfg["speech"]["file"]
            dry.parent.mkdir(parents=True)
            wavfile.write(dry,8000,np.column_stack([x,-x]).astype("float32"))
            for item in cfg["scenes"]:
                h=np.zeros(4200)
                h[[1800,1900,2150]]=[.5,.2,-.1]
                file=base/item["file"]
                file.parent.mkdir(parents=True,exist_ok=True)
                wavfile.write(file,16000,h.astype("float32"))
                item["kind"]="合成测试"
            conf=base/"config.json"
            conf.write_text(json.dumps(cfg),encoding="utf8")
            result=run(conf,base/"runs")
            rep=json.loads((result/"manifest.json").read_text(encoding="utf8"))
            for item in cfg["scenes"]:
                key=item["id"]
                rec=rep["inputs"][key]
                rate,wet=wavfile.read(result/"processed_audio"/(key+".wav"))
                self.assertEqual(rate,8000)
                self.assertEqual(len(wet),len(x)+rec["inspection"]["samples"]-1)
                self.assertLessEqual(abs(wet).max(),31130)
                self.assertTrue(rec["verification"]["passed"])
                if not item["align"]:
                    h2=signal.resample_poly(h,1,2)
                    ref=signal.convolve(x,h2/np.linalg.norm(h2))*rep["common_playback_gain"]
                    np.testing.assert_allclose(wet/32767,ref,atol=2e-5)
            dry.unlink()
            (base/cfg["scenes"][0]["file"]).write_bytes(b"invalid")
            (base/cfg["scenes"][1]["file"]).unlink()
            result=run(conf,base/"runs")
            records=json.loads((result/"manifest.json").read_text(encoding="utf8"))["inputs"]
            self.assertEqual([records[k]["status"] for k in ("speech","classroom","corridor","chapel")],
                             ["missing","invalid","missing","ready"])
            self.assertFalse((result/"processed_audio").exists())

    def test_zero_delay(self):
        d,h=wall_ir(16000,0,.5)
        self.assertEqual(d,0)
        np.testing.assert_array_equal(h,[1.5])


if __name__=="__main__":
    unittest.main()
