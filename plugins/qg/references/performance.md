# P — Performance

Graded at strict level, or when Step 1 class E (hot path) is Y.
ISO/IEC 25010:2023 **Performance efficiency**: PE-Time behaviour, PE-Resource utilization, PE-Capacity.

| ID | Check | Applies when | How to verify | Ref | Sev |
|---|---|---|---|---|---|
| P1 | No query or remote call inside a loop (N+1) | Data access or remote calls in iteration | Batch, join, `IN (…)`, prefetch or dataloader | CWE-1073; ISO PE-Time behaviour | Major |
| P2 | New filters, joins and sorts on large tables are indexed | Adds a query or `WHERE`/`ORDER BY`/`JOIN` on a large table | Matching index exists or is added in the migration | ISO PE-Time behaviour | Major |
| P3 | Result sets and lists are bounded or paginated | Returns or loads a collection | `LIMIT`, cursor pagination, max page size | CWE-770; API4 | Major |
| P4 | No blocking I/O or heavy CPU on the request path or event loop | Hot path, async runtime, UI thread | Async I/O, worker or queue for heavy work; no sync file/network calls in async handlers | CWE-1050; ISO PE-Time behaviour | Major |
| P5 | Caches have a size bound, TTL and invalidation | Adds a cache or memoization | Max size or eviction, TTL, invalidation on write | ISO PE-Resource utilization | Minor |
| P6 | Large data is streamed, not loaded whole into memory | Files, exports, imports, big responses | Streaming, chunking or pagination | CWE-400; ISO PE-Capacity | Minor |

Sources: ISO/IEC 25010:2023; MITRE CWE 4.x (CISQ quality measures); OWASP API Security Top 10:2023 API4.
