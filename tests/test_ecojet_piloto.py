"""Tests for ecojet-piloto/validar.py, run as a CLI on the real folder and on broken temp copies."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "ecojet-piloto"


def validar(folder: Path):
    p = subprocess.run([sys.executable, "-I", str(SRC / "validar.py"), str(folder)], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


class ValidarTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()) / "ecojet-piloto"
        shutil.copytree(SRC, self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp.parent)

    def edit(self, rel: str, fn):
        p = self.tmp / rel
        d = json.loads(p.read_text())
        fn(d)
        p.write_text(json.dumps(d))

    def test_real_folder_passes(self):
        code, out = validar(SRC)
        self.assertEqual(code, 0, out)
        self.assertIn("ok automations/avisar-pmo.json", out)

    def test_unknown_event_type_fails(self):
        self.edit("automations/avisar-pmo.json", lambda d: d["trigger"]["event"].update(type="ENTITY_TOUCHED"))
        code, out = validar(self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("automations/avisar-pmo.json: unknown event type ENTITY_TOUCHED", out)

    def test_literal_token_fails(self):
        self.edit("automations/avisar-pmo.json",
                  lambda d: d["invocationMethod"]["headers"].update(Authorization="Bearer ghp_" + "a" * 36))
        code, out = validar(self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("automations/avisar-pmo.json: looks like a literal secret", out)

    def test_published_automation_fails(self):
        self.edit("automations/avisar-pmo.json", lambda d: d.update(publish=True))
        code, out = validar(self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("automations/avisar-pmo.json: must stay unpublished (publish: false)", out)

    def test_undeclared_secret_fails(self):
        self.edit("actions/lanzar-ronda-droid.json",
                  lambda d: d["invocationMethod"]["headers"].update(Authorization="Bearer {{ .secrets.OTHER }}"))
        code, out = validar(self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("actions/lanzar-ronda-droid.json: undeclared secret OTHER", out)

    def test_file_without_prediction_fails(self):
        shutil.copy(self.tmp / "automations/avisar-pmo.json", self.tmp / "automations/nueva.json")
        code, out = validar(self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("automations/nueva.json: no prediction section in PREDICCIONES.md", out)


if __name__ == "__main__":
    unittest.main()
