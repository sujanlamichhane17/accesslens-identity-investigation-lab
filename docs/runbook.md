# Analyst runbook

## 1. Identify and prioritise
- Record case ID, anchor time and triggered rule IDs.
- Validate that related evidence belongs to the same authoritative actor and device.
- Treat high priority as a triage request, not proof of compromise.

## 2. Verify
- Inspect sign-in outcome, authentication method, access-control decisions, IP/location context and prior behaviour.
- Check the latest trustworthy device posture at the time of access.
- Review role change authorisation, scope, target and audit trail.
- Validate with the account owner using a trusted communication channel.

## 3. Contain if authorised
- Obtain incident lead/identity owner approval and consider service impact.
- Use official organisation procedures for session revocation, credential reset and privilege review.
- Preserve evidence; provide the service desk and relevant owner with clear context.
- Avoid automatic changes solely based on this lab score.

## 4. Recover and close
- Confirm legitimate access and required privileges are restored.
- Record disposition: confirmed incident, benign explanation, or inconclusive.
- Document evidence, approvals, timestamped actions and impact.
- Tune thresholds on validated outcomes and review false positives.
