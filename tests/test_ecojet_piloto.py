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


BEFORE = {
    "identifier": "pilot_step", "title": "Paso", "required": None,
    "schema": {"properties": {
        "paso": {"type": "number"},
        "estado": {"type": "string", "enum": ["bloqueado", "en curso", "en revisión"]},
        "pr": {"type": "string", "format": "url"}}, "required": ["paso", "estado"]},
    "relations": {}, "mirrorProperties": {}, "calculationProperties": {}, "aggregationProperties": {},
}
DELTA = {"identifier": "pilot_step",
         "schema": {"properties": {"dueno": {"type": "string"},
                                   "estado": {"_anadir_al_enum": ["atascado"]}}, "required": []},
         "relations": {"sesion_factory": {"title": "S", "target": "factory_session", "required": False, "many": False}}}


def after_ok():
    a = json.loads(json.dumps(BEFORE))
    a["schema"]["properties"]["dueno"] = {"type": "string"}
    a["schema"]["properties"]["estado"]["enum"].append("atascado")
    a["relations"]["sesion_factory"] = DELTA["relations"]["sesion_factory"]
    return a


class CompararTest(unittest.TestCase):
    def run_cmp(self, after, before=BEFORE, delta=DELTA):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        for name, data in (("antes", before), ("despues", after), ("delta", delta)):
            (d / f"{name}.json").write_text(json.dumps(data))
        p = subprocess.run([sys.executable, "-I", str(SRC / "validar.py"), "--comparar",
                            str(d / "antes.json"), str(d / "despues.json"), str(d / "delta.json")],
                           capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def test_add_only_change_matching_the_delta_passes(self):
        self.assertEqual(self.run_cmp(after_ok()), (0, "ok add-only: 1 properties, 1 enum values, 1 relations added\n"))

    def test_removed_property_fails(self):
        a = after_ok()
        del a["schema"]["properties"]["pr"]
        code, out = self.run_cmp(a)
        self.assertEqual(code, 1)
        self.assertIn("removed property pr", out)

    def test_changed_property_fails(self):
        a = after_ok()
        a["schema"]["properties"]["pr"]["format"] = "uri"
        code, out = self.run_cmp(a)
        self.assertEqual(code, 1)
        self.assertIn("changed property pr", out)

    def test_reordered_or_removed_enum_value_fails(self):
        a = after_ok()
        a["schema"]["properties"]["estado"]["enum"] = ["en curso", "bloqueado", "en revisión", "atascado"]
        code, out = self.run_cmp(a)
        self.assertEqual(code, 1)
        self.assertIn("enum of estado does not keep the previous values in order", out)

    def test_changed_required_fails(self):
        a = after_ok()
        a["schema"]["required"] = ["paso"]
        code, out = self.run_cmp(a)
        self.assertEqual(code, 1)
        self.assertIn("required changed", out)

    def test_addition_outside_the_delta_fails(self):
        a = after_ok()
        a["schema"]["properties"]["extra"] = {"type": "string"}
        a["relations"]["otra"] = {"target": "x"}
        code, out = self.run_cmp(a)
        self.assertEqual(code, 1)
        self.assertIn("added property not in delta: extra", out)
        self.assertIn("added relation not in delta: otra", out)

    def test_missing_delta_addition_fails(self):
        a = after_ok()
        a["schema"]["properties"]["estado"]["enum"].remove("atascado")
        code, out = self.run_cmp(a)
        self.assertEqual(code, 1)
        self.assertIn("delta enum value not added to estado: atascado", out)

    def test_folder_mode_still_works(self):
        self.assertEqual(validar(SRC)[0], 0)


def s6(*args, cred="/nonexistent/cred"):
    env = {"PATH": "/usr/bin:/bin", "PC28_PORT_CRED": cred, "PORT_API_URL": "http://127.0.0.1:9"}
    return subprocess.run([sys.executable, "-I", str(SRC / "s6.py"), *args], capture_output=True, text=True, env=env)


class S6Test(unittest.TestCase):
    def test_dry_run_targets_only_the_test_step_and_sends_nothing(self):
        p = s6()
        self.assertEqual((p.returncode, p.stderr), (0, ""))
        d = json.loads(p.stdout)
        self.assertTrue(d["seco"])
        self.assertEqual(d["escribiria"]["identifier"], "ecojet-piloto-prueba-atasco")
        self.assertEqual(d["escribiria"]["properties"]["estado"], "en curso")

    def test_arm_without_credential_fails_before_any_request(self):
        p = s6("--armar", "2")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stderr.strip(), "error: no Port credential at /nonexistent/cred")
        self.assertEqual(p.stdout, "")

    def test_unknown_usage_fails(self):
        p = s6("--borrar")
        self.assertEqual(p.returncode, 1)
        self.assertIn("usage: s6.py", p.stderr)
