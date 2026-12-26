# Data model, tuning and limitations

All events are fictional, represented as one JSON object per line (NDJSON). All timestamps in the fixture are UTC. Actors are test-domain strings used as normalized join keys in the simulation.

| Event kind | Required fields in addition to id, timestamp, kind, actor |
| --- | --- |
| signin | outcome (success, failure, blocked), ip, device_id, auth, trusted_location (boolean) |
| device | device_id, posture (compliant, noncompliant, unmanaged, unknown) |
| audit | action, target, role |

## Microsoft service mapping

The fields intentionally do **not** mirror exact vendor schemas. A production adapter would map Entra sign-in records to the sign-in contract, Intune device compliance observations to the device contract, and Entra audit role-management records to the audit contract. Verify field names, identity IDs, permissions, ingestion delay and device joins in an authorised sandbox before using real data.

## Time and correlation

- AL-001 looks back 15 minutes inclusively; failures at or after the successful anchor are excluded.
- AL-002 uses the latest observation at or before the anchor for the same actor and device. Unknown posture is a review signal, not a noncompliance verdict.
- AL-005 looks forward 30 minutes inclusively; only matching actor and role-grant action are included.
- Case granularity is one case per flagged sign-in, so repeated anchors may produce overlapping cases.
- The report uses normalized fixture timestamps; real ingestion should normalize to UTC.

## Tuning

Adjust the constants and weights in `accesslens/engine.py` against labelled lab scenarios, then rerun tests. Future cases should include MFA fatigue, legitimate VPN/location changes, stale device observations, split password-spray patterns across accounts, repeated audit operations and missing data.

## Limitations

The rules use in-memory scans and are intended for small lab replays, not a streaming or large-scale SIEM. No cross-account spray correlation, learned baseline, connector, ingestion pipeline or real remediation is implemented. Confidence is not measured. In real environments use immutable identity IDs, scoped approved access and policy-specific trust definitions.

## Policy-impact model

Only observed successful sign-ins are evaluated. Both proposed controls treat unavailable or noncompliant posture as "would block" when in scope. One control applies outside configured trusted locations; the other applies to all evaluated sign-ins. This model does not simulate Microsoft Conditional Access policy combination, exclusions, grant controls, authentication strength, emergency accounts, workload identities or report-only behavior. The additional account impacted by the stricter control is a simulated trusted-location unmanaged-device scenario; validate any real business exception before enforcement.
