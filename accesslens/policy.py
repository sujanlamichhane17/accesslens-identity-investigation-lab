"""Offline policy comparison; not Microsoft's Conditional Access evaluation."""
from .engine import time_of


def compare_policies(events: list[dict]) -> dict:
    """Compare two proposed controls on observed successful sign-ins only."""
    rows = []
    ordered = sorted(events, key=lambda e: (time_of(e), e["id"]))
    for sign in ordered:
        if sign["kind"] != "signin" or sign["outcome"] != "success":
            continue
        observed = [e for e in ordered if e["kind"] == "device" and e["actor"] == sign["actor"]
                    and e["device_id"] == sign["device_id"] and time_of(e) <= time_of(sign)]
        posture = observed[-1]["posture"] if observed else "unknown"
        untrusted = not sign["trusted_location"]
        rows.append({
            "id": sign["id"], "actor": sign["actor"], "posture": posture,
            "location": "Outside trusted location" if untrusted else "Trusted location",
            "external_only": "Would block" if untrusted and posture != "compliant" else "Would allow",
            "all_access": "Would block" if posture != "compliant" else "Would allow",
        })
    return {
        "evaluated": len(rows),
        "external_only": sum(r["external_only"] == "Would block" for r in rows),
        "all_access": sum(r["all_access"] == "Would block" for r in rows),
        "rows": rows,
    }
