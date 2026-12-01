# O — Operability

Can the team deploy it, see it failing, and roll it back. ISO/IEC 25010:2023 has no single
characteristic for this; checks map to MA-Analysability, FL-Installability and RE-Recoverability,
plus Google SRE practice and the Twelve-Factor App.

| ID | Check | Applies when | How to verify | Ref | Sev |
|---|---|---|---|---|---|
| O1 | New failure paths are logged with context and without PII | New error path, external call, background job | Structured log with operation, IDs and correlation/trace ID; no secrets or PII | ISO MA-Analysability; OpenTelemetry logs | Major |
| O2 | New critical path has metrics or alerts | Class E or a new endpoint, job or consumer | Rate, errors, duration (RED) or saturation metrics; alert or SLO named | Google SRE book ch. 6 | Minor |
| O3 | Risky user-visible change can be turned off without a deploy | Class G with user-visible behavior change | Feature flag, kill switch or config toggle | Google SRE book ch. 8 (Release Engineering) | Major |
| O4 | New config comes from the environment, is validated at startup and documented | Adds a config key or env var | Read from env; fail fast on invalid value; default and docs updated | Twelve-Factor III; ISO FL-Installability | Major |
| O5 | Rollback path is clear | Migration, deploy-order dependency, config change | Steps stated in PR or runbook: deploy order, down migration or restore, flag off | ISO RE-Recoverability; Google SRE book ch. 8 | Major |

Sources: ISO/IEC 25010:2023; Google, *Site Reliability Engineering* (2016); The Twelve-Factor App; OpenTelemetry specification.
