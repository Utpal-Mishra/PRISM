# PRISM AI roadmap — 2026-12-24
Status: proposed architecture, not implemented. Baseline: v1.12.3, main commit b4d0d71fe1525494593e1fc2b14ecb2ee10f907f; CHANGELOG confirms lexical retrieval preview, four versioned public editorial sections, authenticated workspace knowledge routes. Public demo remains browser-local. Enterprise deployment and issue #37 remain gates.
## Architecture
Reuse FastAPI, PostgreSQL/RLS, durable workers, evidence graph, model gateway and five-team control plane. Add pgvector and PostgreSQL full-text search, versioned ingestion, source manifests, document/article chunks, hashes, effective dates, jurisdiction and approval status. Separate public source corpus, approved interpretation/obligation mappings and tenant-private evidence with ACL enforced before retrieval. Store structured metrics in SQL, not vector chunks. Official sources (EUR-Lex, EFRAG, official national authorities) are candidate inputs; check licensing, effective dates and applicability. Raw immutable versions -> normalized chunks -> reviewed mappings -> evidence IDs -> hybrid retrieval -> governed tool execution -> cited answer -> human decision -> outcome.
## Proposed releases
- v1.13.0 P0: persistent source registry, idempotent ingestion, refresh/versioning, quarantine, provenance and retention tests.
- v1.14.0 P1: hybrid retrieval, obligation-to-evidence mapping, citations and refusal; legal interpretation requires review.
- v1.15.0 P1: read-only MCP tools for source search, metric query, forecast, scenario and evidence graph; typed contracts, bounded inputs, identity propagation, timeouts, audit and injection tests.
- v1.16.0 P1: orchestrate existing teams, model evaluation and synthetic evidence-to-decision showcase; no automatic compliance or causal claims.
- v1.17.0 P2: approved private staging, pilot, monitoring and rollback; enterprise gate requires #37 and security/privacy approval.
## Acceptance
Proposed targets: zero cross-tenant leakage in adversarial tests; 100% resolvable citations for cited claims; >=90% recall@5 on reviewed benchmark; deterministic numerical reconciliation; forecast backtests against naive baseline; refusal on missing evidence. Measure latency and cost, do not claim targets achieved.
## Delivery
GitHub is code/release authority; Asana is delivery/governance authority. Read-only reconciliation of PR merge SHA, CI and deployment evidence; human approval before writes or closure. Public repository contains only public-safe architecture and synthetic fixtures. Private operational records remain private. Use separate backend host, secrets manager, OIDC, PostgreSQL and encrypted backups; no API secrets in Pages. No deployment or paid services authorized by this document.
