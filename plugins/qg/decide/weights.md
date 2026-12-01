# Decide — attributes, weights and profiles

Weights: **H = 3** · **M = 2** · **L = 1** · **0** = not compared.
Attributes follow ISO/IEC 25010:2023; RV and EF are decision attributes (ATAM business drivers).

## Attributes

| Code | Attribute | ISO/IEC 25010:2023 | Compare by |
|---|---|---|---|
| FC | Functional correctness | FS-Correctness | Fewer ways to produce a wrong result |
| AC | Access control | SE-Confidentiality, SE-Integrity, SE-Authenticity | Server-side enforcement, revocation, least privilege |
| DI | Data integrity | SE-Integrity, RE-Faultlessness | Atomicity, constraints, idempotency, no lost updates |
| PV | Confidentiality and privacy | SE-Confidentiality | Less personal data stored or exposed, encryption |
| AV | Availability and fault tolerance | RE-Availability, RE-Fault tolerance | Fewer single points of failure, graceful degradation |
| RC | Recoverability | RE-Recoverability | Backup, replay, rollback, time to restore |
| PF | Latency and throughput | PE-Time behaviour | Fewer hops, no N+1, async where it matters |
| SC | Scalability | FL-Scalability, PE-Capacity | Grows by adding instances, no global lock |
| IO | Interoperability and compatibility | CO-Interoperability | Standard protocols, versioned contracts |
| MD | Modifiability | MA-Modifiability, MA-Modularity | Smaller blast radius per change |
| TS | Testability | MA-Testability | Can be tested without real external services |
| OB | Observability and operability | MA-Analysability | Easier to see, debug and operate |
| RV | Reversibility | — (one-way vs two-way door) | Cheaper to undo or migrate away later |
| EF | Effort to build and run | — | Less code, infrastructure and on-call load |

## Profiles

| Code | default | crud | public-api | money | auth | data | realtime | prototype | platform |
|---|---|---|---|---|---|---|---|---|---|
| FC | H | H | H | H | H | H | M | M | M |
| AC | M | M | H | H | H | M | M | L | H |
| DI | M | M | M | H | M | H | M | L | M |
| PV | M | M | M | H | H | M | L | 0 | M |
| AV | M | L | H | H | H | M | H | 0 | H |
| RC | M | L | M | H | M | H | M | 0 | H |
| PF | L | L | M | M | M | M | H | 0 | M |
| SC | L | L | M | M | L | H | H | 0 | M |
| IO | L | L | H | M | M | M | L | 0 | M |
| MD | M | M | M | M | M | M | M | L | M |
| TS | M | M | M | H | H | M | M | L | M |
| OB | L | L | M | H | M | M | H | 0 | H |
| RV | M | M | M | M | M | M | M | H | H |
| EF | M | H | M | L | L | M | M | H | M |

## Profile hints (router step 2b and decide step 2)

- **default** — nothing below clearly fits.
- **crud** — internal admin or back-office screens, low traffic, few users.
- **public-api** — endpoints or SDKs used by third parties; contracts are hard to change.
- **money** — balances, payments, payouts, refunds, settlement, ledgers, wallets.
- **auth** — login, sessions, tokens, roles, permissions, API keys, identity providers.
- **data** — pipelines, ETL, batch jobs, migrations of large datasets, analytics.
- **realtime** — websockets, streaming, low-latency user interaction, high fan-out.
- **prototype** — spike or experiment to be thrown away; speed and reversibility first.
- **platform** — shared infrastructure, CI/CD, libraries many teams depend on.

Several profiles match → take the highest weight per row (e.g. `--profile money,public-api`).

## Overrides

`--w AC=H,EF=L` sets single weights after the profile. `--w PF=0` removes an attribute from the comparison.

Sources: ISO/IEC 25010:2023; Kazman, Klein, Clements, *ATAM*, CMU/SEI-2000-TR-004; Pugh, *Total Design* (1991).
