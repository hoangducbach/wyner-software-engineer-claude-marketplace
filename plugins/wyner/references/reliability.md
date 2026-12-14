# R — Reliability

Does the change keep working, or fail safely, when dependencies are slow, down or repeat messages.
ISO/IEC 25010:2023 **Reliability**: RE-Faultlessness, RE-Availability, RE-Fault tolerance, RE-Recoverability.

| ID | Check | Applies when | How to verify | Ref | Sev |
|---|---|---|---|---|---|
| R1 | Errors are handled explicitly; none swallowed | Any new error path | No empty `catch`, `except: pass`, ignored `err`, or log-and-continue on a failed write | CWE-390; CWE-703 | Major |
| R2 | Outbound calls have a timeout | HTTP, RPC, DB, queue or SDK call | Explicit timeout on the client or call; not the library's infinite default | CWE-1088 | Major |
| R3 | Retries are bounded, back off with jitter, and only retry idempotent operations | Adds retries | Max attempts, exponential backoff, jitter; no retry of non-idempotent writes without a key | ISO RE-Fault tolerance; Azure Retry pattern | Major |
| R4 | Writes are idempotent or deduplicated | Webhooks, queue consumers, payments, any at-least-once delivery | Idempotency key, unique constraint or processed-message table | CWE-837; ISO RE-Faultlessness | Blocker |
| R5 | Multi-step writes are atomic; no partial state on failure | Two or more writes, or a write plus a message/event | One transaction, or transactional outbox / saga with compensation | ISO RE-Recoverability; Outbox pattern | Blocker |
| R6 | Migrations are backward compatible and safe to run on live data | Schema or data migration | Expand/contract steps; no table-locking change on large tables; old code still runs; down path or restore plan | ISO RE-Recoverability | Blocker |
| R7 | Resources are released on every path | Opens connections, files, locks, transactions, subscriptions | `with`/`using`/`defer`/`finally` or pool-managed; locks have a timeout | CWE-404; CWE-772 | Major |
| R8 | Stale data shows its age and locks actions; no fallback to a weaker or older source | Reads a cache, replica, snapshot or worker view, or adds a fallback branch for missing or old data | The fallback does not switch to a weaker source (history, inference, default); status and allowed actions come from one function; an irreversible fact (settled, paid, deleted) is never dropped by the fallback | ISO RE-Faultlessness; ISO FS-Correctness | Major |

Sources: ISO/IEC 25010:2023; MITRE CWE 4.x; Microsoft Azure Architecture Center cloud design patterns (Retry, Circuit Breaker, Transactional Outbox, Saga); Google SRE book ch. 22 "Addressing Cascading Failures".
