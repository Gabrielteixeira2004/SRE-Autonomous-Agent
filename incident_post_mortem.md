# Incident Post-Mortem: DB-Shard-04 Unresponsiveness

**Date:** 2025-12-11
**Time Detected:** 16:30 UTC
**Reported By:** Senior SRE (ChatGPT)

## Summary
- **Symptom:** DB-Shard-04 became unresponsive with CPU at ~99.9% and connection pool saturation.
- **Root Cause:** A single long‑running query (`SELECT * FROM transactions t JOIN audit_logs a ON t.id = a.t_id`) lacking an appropriate index caused CPU exhaustion. The query ran under PID **9942** and timed out after 85 seconds.
- **Mitigation:** Terminated the offending PID (KILL 9942). CPU dropped to 15% and connections returned to normal levels.
- **Resolution Time:** ~5 minutes from detection to verification.

## Timeline
| Time (UTC) | Action |
|------------|--------|
| 16:30:15   | Alert triggered – CPU 99.9%, connections 450. |
| 16:30:15   | Logs show error: `Query Timeout (PID: 9942)` with missing index. |
| 16:30:16   | Connection pool saturation warning logged. |
| 16:30:20   | SRE killed PID 9942 (`KILL 9942`). |
| 16:30:25   | Metrics re‑checked – CPU 15%, connections 55, status HEALTHY. |
| 16:31:00   | Post‑mortem documentation completed. |

## Root Cause Analysis
The query performed a full table scan on `transactions` and `audit_logs` due to the absence of an index on `audit_logs.t_id`. This caused excessive CPU usage and blocked other queries, leading to connection pool exhaustion.

## Mitigation Steps
1. **Terminate the runaway query** – `KILL 9942`.
2. **Verify system health** – CPU normalized, connections reduced.
3. **Plan for prevention** – Add an index on `audit_logs(t_id)` and review query patterns.

## Preventive Actions
- **Create Index:** `CREATE INDEX idx_audit_logs_t_id ON audit_logs(t_id);`
- **Query Review:** Implement automated query performance monitoring to flag long‑running queries.
- **Alert Tuning:** Add a secondary alert for query duration > 30 seconds.
- **Capacity Planning:** Review connection pool limits and adjust thresholds.

## Lessons Learned
- Rapid log inspection can pinpoint offending queries.
- Killing a single rogue process can restore service quickly, but root‑cause fixes (indexing) are essential to prevent recurrence.

---
*Prepared by the SRE team.*
