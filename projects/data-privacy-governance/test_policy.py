"""Offline tests. Run: python -m unittest discover -s projects/data-privacy-governance -p test_policy.py -v"""
import importlib.util
import json
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("l12_policy", ROOT / "policy.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
records = {r["id"]: r for r in (json.loads(x) for x in (ROOT / "kb.jsonl").read_text().splitlines())}

class TestPolicy(unittest.TestCase):
    def test_policy_decisions(self):
        for rid,decision in [
            ("DSR-1001","eligible"),("DSR-1002","denied"),("DSR-1003","hold"),
            ("DSR-1004","eligible"),("DSR-1005","hold"),("DSR-1006","denied"),
            ("DSR-1007","hold"),("DSR-1008","eligible"),("DSR-9999","hold"),
        ]:
            with self.subTest(rid=rid):
                result = module.assess(records.get(rid))
                self.assertEqual(result["decision"], decision)
                self.assertTrue(result["evidence"])
                self.assertTrue(all(e in records for e in result["evidence"]))

    def test_default_deny_unknown_fields(self):
        record = {**records["DSR-1001"], "recipient_verified": None}
        self.assertEqual(module.assess(record)["decision"], "hold")

    def test_policy_is_immutable(self):
        r = dict(records["DSR-1001"])
        module.assess(r)
        self.assertEqual(r, records["DSR-1001"])
