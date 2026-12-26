"""Correlate normalized, synthetic identity events with explainable rules."""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

FAILURE_WINDOW = timedelta(minutes=15)
ROLE_WINDOW = timedelta(minutes=30)
FAILURE_THRESHOLD = 5
REQUIRED = {
    "signin": {"outcome", "ip", "device_id", "auth", "trusted_location"},
    "device": {"device_id", "posture"},
    "audit": {"action", "target", "role"},
}


def time_of(event: dict) -> datetime:
    ts = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
    if ts.tzinfo is None:
        raise ValueError("Timestamps must include a UTC offset")
    return ts


def load_events(path: str | Path) -> list[dict]:
    """Validate NDJSON and reject malformed or duplicated records."""
    events, seen = [], set()
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            e = json.loads(line)
            if not isinstance(e, dict):
                raise ValueError("Expected an object")
            for key in ("id", "timestamp", "kind", "actor"):
                if not isinstance(e.get(key), str) or not e[key]:
                    raise ValueError(f"Missing/invalid {key}")
            time_of(e)
            if e["kind"] not in REQUIRED or not REQUIRED[e["kind"]] <= e.keys():
                raise ValueError("Unknown kind or missing required fields")
            for key in REQUIRED[e["kind"]] - {"trusted_location"}:
                if not isinstance(e[key], str) or not e[key]:
                    raise ValueError(f"Invalid {key}")
            if e["kind"] == "signin":
                if e["outcome"] not in {"success", "failure", "blocked"}:
                    raise ValueError("Invalid sign-in outcome")
                if type(e["trusted_location"]) is not bool:
                    raise ValueError("trusted_location must be boolean")
            if e["kind"] == "device" and e["posture"] not in {"compliant", "noncompliant", "unmanaged", "unknown"}:
                raise ValueError("Invalid device posture")
            if e["id"] in seen:
                raise ValueError("Duplicate event ID")
            seen.add(e["id"])
            events.append(e)
        except (ValueError, TypeError, KeyError) as exc:
            raise ValueError(f"{path}:{line_no}: {exc}") from exc
    return sorted(events, key=lambda e: (time_of(e), e["id"]))


def investigate(events: list[dict]) -> list[dict]:
    """Create one case per triggered sign-in, using prior device observations."""
    events = sorted(events, key=lambda e: (time_of(e), e["id"]))
    cases = []
    for sign in (e for e in events if e["kind"] == "signin"):
        anchor = time_of(sign)
        actor, outcome = sign["actor"], sign["outcome"]
        findings, evidence = [], {sign["id"]: sign}

        def flag(code, title, points, detail, records):
            findings.append({"code": code, "title": title, "points": points, "detail": detail,
                             "evidence_ids": [r["id"] for r in records]})
            evidence.update({r["id"]: r for r in records})

        if outcome == "blocked" and sign["auth"] == "legacy":
            flag("AL-004", "Legacy authentication blocked", 10,
                 "A legacy-authentication request was blocked; this does not show account access.", [sign])
        if outcome == "success":
            failures = [e for e in events if e["kind"] == "signin" and e["actor"] == actor
                        and e["outcome"] == "failure" and anchor - FAILURE_WINDOW <= time_of(e) < anchor]
            if len(failures) >= FAILURE_THRESHOLD:
                flag("AL-001", "Failure burst followed by success", 40,
                     f"{len(failures)} failed attempts for this account in the preceding 15 minutes.", failures + [sign])
            devices = [e for e in events if e["kind"] == "device" and e["device_id"] == sign["device_id"]
                       and e["actor"] == actor and time_of(e) <= anchor]
            device = devices[-1] if devices else None
            posture = device["posture"] if device else "unknown"
            if posture != "compliant":
                flag("AL-002", "Device trust requires verification", 25,
                     f"Latest available device posture: {posture}. Unknown is not proof of noncompliance.",
                     [sign] + ([device] if device else []))
            if not sign["trusted_location"]:
                flag("AL-003", "Outside configured trusted location", 15,
                     "The synthetic location-trust flag is false; VPNs and travel can be legitimate.", [sign])
            if findings:
                grants = [e for e in events if e["kind"] == "audit" and e["actor"] == actor
                          and e["action"] == "add_privileged_role" and anchor <= time_of(e) <= anchor + ROLE_WINDOW]
                if grants:
                    flag("AL-005", "Privileged role grant after flagged access", 35,
                         f"{len(grants)} role grant(s) attributed to the same actor within 30 minutes. "
                         "Correlation is not proof that the sign-in caused the change.", [sign] + grants)
        if not findings:
            continue
        score = min(100, sum(f["points"] for f in findings))
        severity = "High" if score >= 70 else "Medium" if score >= 40 else "Low"
        steps = ["Validate the sign-in and device with the account owner through a trusted channel.",
                 "Review authentication, location and access-policy context; retain the event IDs."]
        if any(f["code"] == "AL-005" for f in findings):
            steps.append("Verify role approval, scope and target with the identity team; escalate promptly.")
        if severity == "High":
            steps.append("If compromise is confirmed or containment is authorised, follow the approved session-revocation and credential-reset runbook.")
        elif severity == "Low":
            steps = ["Confirm the block was expected; check for repeated legacy attempts before escalating."]
        cases.append({
            "case_id": "CASE-" + sign["id"], "actor": actor, "anchor": sign["timestamp"],
            "score": score, "severity": severity, "findings": findings,
            "evidence": sorted(evidence.values(), key=lambda e: (time_of(e), e["id"])),
            "next_steps": steps,
        })
    return sorted(cases, key=lambda c: (-c["score"], c["anchor"], c["case_id"]))


def summarize(events: list[dict], cases: list[dict]) -> dict:
    return {"events": len(events), "cases": len(cases),
            "high": sum(c["severity"] == "High" for c in cases),
            "medium": sum(c["severity"] == "Medium" for c in cases),
            "low": sum(c["severity"] == "Low" for c in cases)}
