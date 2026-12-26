# AccessLens — Identity Investigation Lab

**Investigate identity alerts — then estimate the access impact of a proposed security control.**

A reproducible, offline Microsoft identity-security training project. AccessLens correlates synthetic Entra ID-style sign-ins, Intune-style device posture and identity audit events, explains each triggered rule and generates an interactive analyst workbench. The policy-impact comparison models two hypothetical compliance controls against the same replay, showing the trade-off between risk and operational access.

[**Download the offline workbench**](docs/demo/index.html) · [View the investigation report](docs/incident-report.md)

## What the lab demonstrates

| Scenario | Outcome |
| --- | --- |
| Eight failed sign-ins → successful access from a noncompliant device → privileged role grant | High, 100/100 (heuristic) |
| Successful access from an unmanaged device outside a trusted location | Medium, 40/100 |
| Successful trusted-location access from an unmanaged device (possible BYOD) | Low, 25/100 |
| Blocked legacy authentication | Low, 10/100 |
| Two password errors followed by normal access on a compliant device | No case |

The bundled replay contains **22 fictional events**, producing **4 triage cases**. It deliberately includes a benign comparison to show why a failed sign-in alone does not prove compromise.

## Conditional Access change-planning exercise

Compare two proposed compliance controls against the **four observed successful sign-ins**:

| Hypothetical control | Would block | Would allow |
| --- | ---: | ---: |
| Require compliant device outside trusted locations | 2 | 2 |
| Require compliant device for all access | 3 | 1 |

The stricter rule would additionally block the synthetic trusted-location unmanaged device. That may be desired or may disrupt an approved BYOD workflow. Review exceptions, emergency accounts and service requirements before enforcement. This is a transparent offline simulation, **not** an actual Microsoft Conditional Access evaluation.

## Quick start

Python 3.10+; no dependencies, credentials, cloud subscription or internet required.

```bash
python -m accesslens
python -m unittest discover -s tests -v
```

Open `output/index.html` in a browser. Filter by priority, choose a case and inspect the evidence timeline, rule explanations, and next steps. The same run exports machine-readable `output/cases.json`.

To run the sample report without Python, download [docs/demo/index.html](docs/demo/index.html) and open the file locally.

```bash
python -m accesslens --input data/events.ndjson --out output
```

## Architecture

```mermaid
flowchart LR
  A["Synthetic sign-in events"] --> D["Validate & sort"]
  B["Synthetic device posture"] --> D
  C["Synthetic identity audit events"] --> D
  D --> E["Correlate by actor, device & time"]
  E --> F["Explainable rules & priority"]
  F --> G["Interactive HTML workbench"]
  F --> H["JSON evidence export"]
  D --> I["Policy-impact comparison"]
  I --> G
```

## Detection logic

| ID | Signal | Weight |
| --- | --- | ---: |
| AL-001 | ≥5 failures for the same actor within 15 minutes preceding success | 40 |
| AL-002 | Latest prior device posture missing or other than compliant | 25 |
| AL-003 | Successful sign-in outside a configured trusted location | 15 |
| AL-004 | Blocked legacy authentication | 10 |
| AL-005 | Privileged role grant by same actor within 30 minutes of another flagged successful sign-in | 35 |

Priority: **High ≥70**, **Medium ≥40**, otherwise **Low**. Total is capped at 100. These are lab thresholds for human prioritisation, not vendor risk scores or calibrated probabilities.

## Explore the investigation

- [Incident report](docs/incident-report.md) — evidence, confidence and actions for the high-priority case
- [Analyst runbook](docs/runbook.md) — identification, verification, containment approval and closure
- [Data contract and tuning](docs/data-contract.md) — normalized schema, thresholds, limitations and Microsoft service mapping
- [Tests](tests/test_engine.py) — 15 local tests, including time boundaries, benign activity, cross-account isolation, malformed data and output escaping
- [Sample JSON output](docs/demo/cases.json) — evidence and reasons from the bundled replay

## Repository layout

```
accesslens/         Python ingestion, correlation, policy comparison and report generation
data/               Reproducible fictional event stream
docs/               Case report, runbook, data contract and static demo
tests/              Automated validation
.github/workflows/  CI test configuration
```

## Scope and responsible use

This is a portfolio **simulation**, not a live Microsoft tenant integration or production security product. It uses fictional accounts and documentation-only IPs; no client data, credentials or actual tenant identifiers. All actions are recommendations for an authorised analyst. The tool never contacts a tenant, disables accounts or modifies permissions.

A real deployment would require mapping actual Entra, Intune and audit schemas, approved log access, immutable actor identifiers, ingestion-latency handling, rule calibration and organisation-specific response playbooks. Correlation is not causation. Test results describe the synthetic fixture, not production detection accuracy.
