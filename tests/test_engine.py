import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from accesslens.engine import investigate, load_events, summarize
from accesslens.report import render_report
from accesslens.policy import compare_policies

FIXTURE = Path(__file__).parents[1] / "data" / "events.ndjson"


def signin(id_, t, *, actor="a@example.test", outcome="success", device="D1", trusted=True, auth="modern_mfa"):
    return {"id": id_, "timestamp": f"2026-01-01T{t}:00Z", "kind": "signin", "actor": actor,
            "outcome": outcome, "ip": "192.0.2.1", "device_id": device,
            "trusted_location": trusted, "auth": auth}


def posture(t, actor="a@example.test", state="compliant"):
    return {"id": "dev", "timestamp": f"2026-01-01T{t}:00Z", "kind": "device", "actor": actor,
            "device_id": "D1", "posture": state}


def audit(t, actor="a@example.test"):
    return {"id": "audit", "timestamp": f"2026-01-01T{t}:00Z", "kind": "audit", "actor": actor,
            "action": "add_privileged_role", "role": "User Administrator", "target": "b@example.test"}


class EngineTests(unittest.TestCase):
    def test_fixture_expected_cases(self):
        events = load_events(FIXTURE)
        cases = investigate(events)
        self.assertEqual(summarize(events, cases), {"events": 22, "cases": 4, "high": 1, "medium": 1, "low": 2})
        self.assertEqual([c["score"] for c in cases], [100, 40, 25, 10])
        self.assertNotIn("jordan@example.test", [c["actor"] for c in cases])
        self.assertEqual(len(cases[0]["evidence"]), 11)

    def test_old_failure_is_excluded(self):
        old = [signin(f"f{i}", f"08:0{i}", outcome="failure") for i in range(5)]
        self.assertEqual(investigate(old + [posture("09:00"), signin("s", "09:05")]), [])

    def test_boundary_and_threshold(self):
        failures = [signin(f"f{i}", f"09:0{i}", outcome="failure") for i in range(5)]
        cases = investigate(failures + [posture("09:00"), signin("s", "09:15")])
        self.assertEqual(cases[0]["score"], 40)
        self.assertEqual(cases[0]["findings"][0]["code"], "AL-001")

    def test_other_account_not_correlated(self):
        other = [signin(f"f{i}", f"09:0{i}", outcome="failure", actor="other@example.test") for i in range(5)]
        self.assertEqual(investigate(other + [posture("09:00"), signin("s", "09:08")]), [])

    def test_future_device_not_used(self):
        case = investigate([signin("s", "09:08"), posture("09:10")])[0]
        self.assertIn("unknown", case["findings"][0]["detail"])
        self.assertEqual([e["id"] for e in case["evidence"]], ["s"])

    def test_unrelated_audit_not_correlated(self):
        case = investigate([signin("s", "09:00", trusted=False), audit("09:01", "other@example.test")])[0]
        self.assertEqual(case["score"], 40)

    def test_role_outside_window_not_correlated(self):
        case = investigate([signin("s", "09:00", trusted=False), audit("09:31")])[0]
        self.assertEqual(case["score"], 40)

    def test_role_in_window_correlated(self):
        case = investigate([signin("s", "09:00", trusted=False), audit("09:30")])[0]
        self.assertEqual(case["score"], 75)

    def test_blocked_legacy_is_not_success(self):
        case = investigate([signin("b", "09:00", outcome="blocked", auth="legacy", trusted=False)])[0]
        self.assertEqual([f["code"] for f in case["findings"]], ["AL-004"])

    def test_clean_signin_not_flagged(self):
        self.assertEqual(investigate([posture("09:00"), signin("s", "09:05")]), [])

    def test_duplicate_event_rejected(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "events.ndjson"
            row = json.dumps(signin("s", "09:05"))
            path.write_text(row + "\n" + row)
            with self.assertRaisesRegex(ValueError, "Duplicate event ID"):
                load_events(path)

    def test_invalid_timestamp_rejected(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "events.ndjson"
            ev = signin("s", "09:05")
            ev["timestamp"] = "2026-01-01T09:05:00"
            path.write_text(json.dumps(ev))
            with self.assertRaisesRegex(ValueError, "UTC offset"):
                load_events(path)

    def test_policy_comparison(self):
        result = compare_policies(load_events(FIXTURE))
        self.assertEqual((result["evaluated"], result["external_only"], result["all_access"]), (4, 2, 3))
        taylor = next(r for r in result["rows"] if r["actor"] == "taylor@example.test")
        self.assertEqual((taylor["external_only"], taylor["all_access"]), ("Would allow", "Would block"))

    def test_policy_uses_only_prior_device_posture(self):
        result = compare_policies([signin("s", "09:00", trusted=False), posture("09:01")])
        self.assertEqual(result["rows"][0]["posture"], "unknown")
        self.assertEqual(result["external_only"], 1)

    def test_report_escapes_input(self):
        event = signin("s", "09:05", actor="<script>alert(1)</script>")
        cases = investigate([event])
        report = render_report({"summary": summarize([event], cases), "cases": cases})
        self.assertNotIn("<script>alert(1)</script>", report)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", report)


if __name__ == "__main__":
    unittest.main()
