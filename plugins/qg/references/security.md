# S — Security

Nine attributes, each with an ID prefix. ISO/IEC 25010:2023 **Security**: SE-Confidentiality,
SE-Integrity, SE-Non-repudiation, SE-Accountability, SE-Authenticity, SE-Resistance.
OWASP refs: Top 10:2025 (`A01`…`A10`), API Security Top 10:2023 (`API1`…`API10`), ASVS 5.0.

`qg decide` K1 knocks out any option whose design forces a violation of a **Blocker** below.

| Prefix | Attribute | ISO |
|---|---|---|
| S-Au | Authentication | SE-Authenticity |
| S-Az | Authorization | SE-Confidentiality, SE-Integrity |
| S-In | Input, injection, output encoding | SE-Integrity |
| S-Se | Secrets | SE-Confidentiality |
| S-Cr | Cryptography | SE-Confidentiality, SE-Integrity |
| S-Pv | Privacy (law: `privacy_law` in config) | SE-Confidentiality |
| S-Ac | Accountability and error exposure | SE-Accountability, SE-Non-repudiation |
| S-Dp | Dependencies and build | SE-Integrity |
| S-Rs | Resistance to abuse | SE-Resistance |

## Checks

| ID | Check | Applies when | How to verify | Ref | Sev |
|---|---|---|---|---|---|
| S-Au1 | New routes and handlers require authentication unless deliberately public | Adds a route, handler, RPC, consumer | Auth middleware/decorator on the route, or an `assumed_controls` entry | CWE-306; A07 | Blocker |
| S-Au2 | Passwords stored with an adaptive hash | Stores or compares passwords | argon2id, scrypt or bcrypt with a per-user salt; never plain, MD5, SHA-x | CWE-916; A04 | Blocker |
| S-Au3 | Sessions and tokens expire, rotate on login, can be revoked | Creates sessions or tokens | Expiry set, ID regenerated after login, logout/revoke path exists | CWE-613; CWE-384 | Major |
| S-Au4 | Login, reset and OTP are rate-limited with generic errors | Changes login, reset, OTP, invite | Limiter or lockout present; same message for unknown user and bad password | CWE-307; CWE-204 | Major |
| S-Au5 | Incoming webhooks and callbacks verify signature and replay | Adds or changes a webhook/callback endpoint | HMAC or signature check with constant-time compare, timestamp or nonce window | CWE-345; CWE-294 | Blocker |
| S-Az1 | Server-side permission check on every changed action | Any action that reads or changes protected data | Explicit role/scope/policy check in the handler or service, not only in the UI | CWE-862; A01; API5 | Blocker |
| S-Az2 | Users reach only their own records | Loads or changes an object by ID from the request | Query scoped by owner/tenant, or ownership checked after load | CWE-639; API1 | Blocker |
| S-Az3 | No decision trusts client-supplied role, price, owner or status | Request body or params feed a security or money decision | Server derives these values; mass-assignment guarded by an allow-list | CWE-602; CWE-915; API3 | Blocker |
| S-Az4 | Deny by default; new roles and scopes are least privilege | Adds roles, scopes, IAM policies, API keys | Default branch denies; no wildcard permissions | CWE-276; A01 | Major |
| S-In1 | Queries and commands are parameterized | Builds SQL, NoSQL, shell, LDAP, XPath or template input | Bound parameters or safe APIs; no string concatenation of input | CWE-89; CWE-78; A05 | Blocker |
| S-In2 | Input validated server-side against an allow-list schema | Accepts external input (class A) | Type, length, range and format checked before use | CWE-20; ASVS V2 | Major |
| S-In3 | Output encoded for its context; no raw HTML from input | Renders input in HTML, JS, URL, CSV, logs | Framework auto-escaping kept; no `innerHTML`, `dangerouslySetInnerHTML` or template `safe` filter on input | CWE-79; CWE-1236 | Blocker |
| S-In4 | File paths and outbound URLs from input are restricted | Uses input in a path, file name, redirect or fetch URL | Canonicalize and check against a base dir; allow-list hosts; block internal IPs | CWE-22; CWE-918; CWE-601; API7 | Blocker |
| S-In5 | Untrusted data never reaches an unsafe parser | Deserializes or parses external data | No `pickle`, `yaml.load`, `eval`, native deserialization; XML external entities off | CWE-502; CWE-611; A08 | Blocker |
| S-Se1 | No secret in code, config, logs, client bundle or tests | Any change | Grep for keys, tokens, passwords, private keys, connection strings | CWE-798; CWE-532; A02 | Blocker |
| S-Se2 | Secrets come from the environment or a secret manager | Adds a credential or config value | Read at runtime; `.env` files not committed; example file has placeholders | CWE-522 | Major |
| S-Cr1 | No weak or home-made cryptography | Uses hashing, encryption, signing | No MD5/SHA-1 for security, no ECB, no static IV, no custom algorithms | CWE-327; CWE-329; A04 | Blocker |
| S-Cr2 | Security tokens and IDs come from a CSPRNG | Generates tokens, reset codes, session IDs, nonces | `secrets`, `crypto.randomBytes`, `getrandom`; never `Math.random`/`random` | CWE-338 | Blocker |
| S-Cr3 | TLS certificate verification is never disabled | Makes outbound TLS calls | No `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify` | CWE-295 | Blocker |
| S-Pv1 | Personal data is not logged or returned beyond need | Handles PII (class C) | Logs and responses mask or omit PII; DTOs exclude unused fields | CWE-359; CWE-532; API3 | Major |
| S-Pv2 | New personal data has a purpose, retention and deletion path | Adds a PII field, table or export | Purpose stated; retention or delete job exists; matches `privacy_law` | GDPR Art. 5, 25 (or `privacy_law`); ISO SE-Confidentiality | Major |
| S-Pv3 | Sensitive data is encrypted in transit and at rest when newly stored | Stores PII, money or health data in a new place | TLS on the link; column, disk or field encryption per project standard | CWE-311; CWE-319 | Major |
| S-Ac1 | Security-relevant actions are audit-logged with the actor | Login, permission change, money movement, admin action | Log line or audit table with who, what, when; no secrets in it | CWE-778; A09 | Major |
| S-Ac2 | Errors fail closed and do not leak internals | Adds error handling on a request path | Generic client message; no stack trace or SQL; failure denies access | CWE-209; CWE-636; A10 | Major |
| S-Dp1 | New dependencies are pinned, maintained, licensed and free of known critical CVEs | Adds or upgrades a dependency | Lockfile updated; project active; license allowed; no critical advisory | CWE-1395; A03 | Major |
| S-Dp2 | CI and build changes do not widen trust | Changes CI, build scripts, Dockerfile base images | Least-privilege tokens; no untrusted PR code with secrets; actions/images pinned by digest or SHA | CWE-829; A03; A08 | Blocker |
| S-Rs1 | Unbounded work is limited | Accepts page sizes, uploads, regex, batch sizes, recursion | Max limits enforced; regex free of catastrophic backtracking | CWE-770; CWE-1333; API4 | Major |
| S-Rs2 | State changes with cookie auth are protected against CSRF | Adds a state-changing endpoint using cookie sessions | CSRF token or SameSite=Strict/Lax plus origin check | CWE-352 | Major |
| S-Rs3 | Sensitive business flows resist automation | Sign-up, checkout, voucher, vote, OTP send | Rate limit, CAPTCHA or per-account quota | API6 | Minor |

## Notes

- A check whose evidence is outside the diff (middleware, gateway) is ✅ only through an `assumed_controls` entry; otherwise ❓.
- Sources: OWASP Top 10:2025; OWASP API Security Top 10:2023; OWASP ASVS 5.0; MITRE CWE 4.x and CWE Top 25 (2024); ISO/IEC 25010:2023; GDPR (EU 2016/679); VN Decree 13/2023/ND-CP.
