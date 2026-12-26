# Incident investigation: CASE-S09

**Environment:** Synthetic Microsoft identity-security lab  
**Disposition:** High-priority suspicious activity — compromise not yet confirmed  
**Actor:** alex@example.test (fictional)  
**Anchor:** 2026-12-20 09:09 UTC

## Executive summary

The rules engine correlated eight failed sign-ins followed by a successful sign-in on a device recorded as noncompliant, outside the configured trusted location. A privileged role grant was subsequently attributed to the same actor. The combination warrants immediate review, while a legitimate account owner or approved admin action remains possible.

## Evidence

| Time UTC | Event IDs | Observation | Interpretation |
| --- | --- | --- | --- |
| 08:45 | D01 | DEV-A recorded as noncompliant | Device posture at anchor requires review |
| 09:00–09:07 | S01–S08 | Eight failures for actor, same IP/device | Possible repeated password guesses; not proof |
| 09:09 | S09 | Successful sign-in, modern MFA, untrusted location flag | Validate actor and authentication details |
| 09:21 | A01 | User Administrator role granted to casey@example.test | Same actor, 12 minutes later; verify authorisation |

**Score:** 40 + 25 + 15 + 35 = 115 raw points, capped at 100.  
**Classification:** High. This is a heuristic, not a likelihood of compromise.

## Alternative explanations

- A legitimate user repeatedly entered incorrect credentials, connected from a VPN and then signed in.
- Device compliance telemetry was stale or a device had recently been enrolled.
- A role assignment was part of a separately authorised administrative workflow.

## Proposed analyst actions

1. Preserve Entra sign-in, authentication and audit evidence; compare correlation identifiers and authoritative actor IDs.
2. Contact the account owner through a trusted channel. Review MFA method, conditional access result, device status and actual network context.
3. Confirm that the role assignment is approved; review its target and scope with the identity team.
4. If compromise is confirmed or containment is authorised, follow the organisation's approved session-revocation, credential-reset and privilege-review processes.
5. Record the outcome, timestamp, approval and remaining risk in the incident ticket.

No live action was taken. All observations in this report come from the bundled synthetic events.
