---
name: sec-secure-coding
description: Wyner security standards to look up while writing or reviewing code. OWASP Top 10:2025 map, OWASP API Security Top 10, authentication, sessions and authorization, input validation and output encoding, secrets management, cryptography, privacy and personal data, software supply chain (SLSA, SBOM, pinning), container and infrastructure security, threat modeling (STRIDE), agent and prompt-injection safety, and the security review and pre-release checklists. Use when code touches login, permissions, tokens, user input, files, URLs, queries, secrets, keys, hashing, encryption, personal data, dependencies, Dockerfiles or cloud config, or when a threat model is needed. Not for running a security review with a verdict (use wyner:sec-appsec-review).
metadata:
  author: wyner
  version: 1.0.0
---

# Security standards (wyner:sec-secure-coding)

A lookup, not a procedure. Start with `secure-coding.md` (the OWASP map), then read only the
topic the code touches. Files are in `${CLAUDE_SKILL_DIR}/references/`.

| The code touches | Read |
|---|---|
| Anything security-relevant: the OWASP Top 10:2025 map | `references/secure-coding.md` |
| Login, sessions, tokens, roles, permissions | `references/auth-session.md` |
| HTTP, gRPC or GraphQL endpoints | `references/api-security.md` |
| Request data, files, URLs, queries, templates, parsing, LLM input | `references/input-output.md` |
| Credentials, keys, config, environment | `references/secrets.md` |
| Hashing, encryption, TLS, tokens, randomness | `references/crypto.md` |
| Personal or sensitive data, retention, logging of PII | `references/privacy-data.md` |
| Dependencies, CI, build, release artifacts | `references/supply-chain.md` |
| Dockerfile, Kubernetes, Terraform, cloud config | `references/infra-container.md` |
| A new service, trust boundary or kind of external input | `references/threat-modeling.md` |
| Claude's own safety: prompt injection, destructive commands | `references/agent-safety.md` |
| Quick security pass in a code review | `references/checklists/security-review-checklist.md` |
| Before a release | `references/checklists/pre-release-security-checklist.md` |

Never print a secret's value; name its location and say it must be rotated.
