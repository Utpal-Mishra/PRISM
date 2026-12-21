# PRISM public-source knowledge retrieval preview

The v1.12.3 stabilization release introduces an offline, deterministic retrieval
baseline for the future RAG pipeline. It is not a full RAG system, MCP server,
legal-text mirror, compliance opinion, or activated enterprise deployment.

## Scope

- One public reference: Regulation (EU) 2024/1781, original Official Journal
  edition dated 28 June 2024, [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1781/oj/eng).
- Four short editorial summaries, each with a stable section ID, article locator,
  document edition, publisher, public classification, catalogue version and
  SHA-256 digest of the editorial record (not a hash of the official PDF).
- No current applicability, amendment, exemption or product-level assessment.
- No network calls, model invocation, credentials, tenant documents or
  persistence of questions. Search is lexical overlap, not semantic retrieval.
  Its score is an overlap fraction, not probability or legal confidence.
- Results without enough lexical support return insufficient evidence.

## Authenticated enterprise API

Existing workspace membership, viewer role and public clearance are required.

| Method | Route |
|---|---|
| GET | /v1/workspaces/{workspace_id}/knowledge/sources |
| GET | /v1/workspaces/{workspace_id}/knowledge/sources/{section_id} |
| POST | /v1/workspaces/{workspace_id}/knowledge/search |

Example request body: `{"query":"persistent identifier data carrier","top_k":3}`.
Queries are bounded to 240 characters; top_k is 1–5. Results contain a source
link, exact locator, source and catalogue version, editorial summary and digest.
The response explicitly prohibits compliance determinations.

The public Pages application remains browser-local and does not call these
routes. Before any confidential enterprise use, satisfy the existing repository
and infrastructure controls in repository_controls.md and production_readiness.md.

## Validation

Pure retrieval tests cover deterministic ranking, refusal, record integrity
and lookup, limits and nonexecution of instructions. API tests cover viewer
access, denial on no membership/clearance/role, invalid request and missing ID.
The full repository suite runs through existing CI.

## Next increment

Add an approved-source registry, verified document download and version/change
detection, provenance and exact excerpts, durable store and hybrid retrieval,
then evaluated MCP tool contracts and the governed AI model gateway. Do not
substitute these four summaries for official sources.
