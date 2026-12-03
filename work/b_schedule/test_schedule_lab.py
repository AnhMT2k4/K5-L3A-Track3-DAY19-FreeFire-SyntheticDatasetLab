import json
import tempfile
import unittest
from pathlib import Path

from schedule_lab import audit, make_task, run, verify


class ScheduleLabTests(unittest.TestCase):
    def test_generated_tasks_have_valid_reference(self):
        for seed in range(100):
            task = make_task(seed)
            self.assertEqual(verify(task, json.dumps(task["reference"])), ("PASS", "all_constraints_satisfied"))

    def test_verifier_rejects_bad_and_adversarial_outputs(self):
        task = make_task(0)
        good = task["reference"].copy()
        missing = good.copy(); missing.pop("D1")
        extra = good.copy(); extra["D7"] = "An"
        unknown = good.copy(); unknown["D1"] = "Unknown"
        unavailable = good.copy()
        unavailable["D1"] = next(p for p, shifts in task["unavailable"].items() if "D1" in shifts)
        no_unavailable = {p: [] for p in task["people"]}
        relaxed = {**task, "unavailable": no_unavailable}
        overloaded = {s: ("An" if i % 2 == 0 else "Binh") for i, s in enumerate(task["shifts"])}
        adjacent = {s: ("An" if i < 2 else good[s]) for i, s in enumerate(task["shifts"])}
        self.assertEqual(verify(relaxed, json.dumps(overloaded)), ("FAIL", "too_many_shifts"))
        self.assertEqual(verify(relaxed, json.dumps(adjacent))[0], "FAIL")
        for value, reason in [(json.dumps(missing), "missing_or_extra_shift"),
                              (json.dumps(extra), "missing_or_extra_shift"),
                              (json.dumps(unknown), "unknown_person"),
                              (json.dumps(unavailable), "unavailable_person"),
                              ("Here is JSON " + json.dumps(good), "invalid_json"),
                              ('{"D1":"An","D1":"Binh"}', "invalid_json"),
                              ("[]", "expected_object")]:
            self.assertEqual(verify(task, value), ("FAIL", reason))

    def test_run_and_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            summary = run(out, 10, 5, None)
            self.assertEqual(summary["attempts"], 50)
            self.assertGreater(summary["pass"], 0)
            self.assertGreater(summary["fail"], 0)
            self.assertEqual(audit(out), summary)


if __name__ == "__main__":
    unittest.main()
