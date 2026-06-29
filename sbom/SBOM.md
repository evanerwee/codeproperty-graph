# Software Bill of Materials — codeproperty-graph

- **Subject:** `codeproperty-graph` 0.1.0
- **Generated:** 2026-06-29
- **Source of truth:** installed packages in `.venv/lib/python3.12/site-packages` (versions + licenses read from each package's `dist-info/METADATA`), plus `pyproject.toml` and upstream `document-graph` metadata.
- **Machine-readable:** see [`codeproperty-graph.cdx.json`](./codeproperty-graph.cdx.json) (CycloneDX 1.6, includes both components and AWS services).
- **Required AWS services:** see [`AWS-SERVICES.md`](./AWS-SERVICES.md).

## Scope note

`lexical-graph` (`graphrag-lexical-graph`) is the foundation layer in the architecture but is **not installed in this repo's venv**. It is an optional `[graphrag]` extra of `document-graph` and runs in the helper containers. Its dependency set (version `3.18.5` and the pinned deps in Layer 3) was resolved from the PyPI `graphrag-lexical-graph==3.18.5` metadata (`requires_dist`), not from a local install.

## Layer 1 — Domain (this package)

| Component | Version | License | Role |
|-----------|---------|---------|------|
| codeproperty-graph | 0.1.0 | Apache-2.0 | CPG delta ingestion, manifests, Joern semantics (root) |

Declared direct dependencies (`pyproject.toml`): `document-graph>=3.0.7`, `boto3>=1.26.0`.

## Layer 2 — Infra + runtime transitive (installed)

| Component | Version | License | Why present |
|-----------|---------|---------|-------------|
| document-graph | 3.0.7 | Apache-2.0 | Typed nodes/edges, Cypher gen, multi-tenancy |
| boto3 | 1.43.36 | Apache-2.0 | AWS SDK (S3 + Neptune) |
| botocore | 1.43.36 | Apache-2.0 | boto3 core |
| s3transfer | 0.19.0 | Apache-2.0 | S3 transfer manager (boto3) |
| jmespath | 1.1.0 | MIT | JSON query (boto3) |
| python-dateutil | 2.9.0.post0 | Apache-2.0 OR BSD-3-Clause | Date parsing (botocore) |
| six | 1.17.0 | MIT | py2/3 compat (dateutil) |
| urllib3 | 2.7.0 | MIT | HTTP transport (botocore) |
| networkx | 3.6.1 | BSD-3-Clause | Graph algorithms (document-graph) |
| pandas | 3.0.4 | BSD-3-Clause | ETL / dataframes (document-graph) |
| numpy | 2.5.0 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | Array backend (pandas) |
| pydantic | 2.13.4 | MIT | Schema/models (document-graph) |
| pydantic-core | 2.46.4 | MIT | Pydantic core (Rust) |
| annotated-types | 0.7.0 | MIT | Pydantic dependency |
| typing-extensions | 4.15.0 | PSF-2.0 | Typing backports |
| typing-inspection | 0.4.2 | MIT | Pydantic dependency |
| pluggy | 1.6.0 | MIT | Plugin hooks (document-graph + pytest) |

## Layer 3 — Foundation: lexical-graph (declared, NOT installed here)

`graphrag-lexical-graph` is an optional `[graphrag]` extra of `document-graph` and is not installed in this venv. The versions below are the **pinned declared dependencies** from PyPI `graphrag-lexical-graph==3.18.5` (`requires_dist`), resolved 2026-06-29. Their own deeper transitive closures (e.g. everything `llama-index-core` and `spacy` pull in) are **not expanded** because the layer is not installed here.

| Component | Version | License | Notes |
|-----------|---------|---------|-------|
| graphrag-lexical-graph | 3.18.5 (declared `>=3.18.0`) | Apache-2.0 | GraphStore, Neptune/AOSS writers, LexicalGraphIndex (root of this layer) |
| llama-index-core | 0.14.20 | MIT | LlamaIndex core framework |
| llama-index-embeddings-bedrock | 0.8.0 | MIT | Embeddings adapter for Amazon Bedrock |
| llama-index-llms-anthropic | 0.11.2 | MIT | LLM adapter for Anthropic |
| llama-index-llms-bedrock-converse | 0.14.6 | MIT | LLM adapter for Bedrock Converse API |
| anthropic-bedrock | 0.8.0 | unverified | Anthropic client for Bedrock |
| spacy | 3.8.7 | MIT | NLP pipeline |
| smart-open | 7.1.0 | MIT | Streaming S3/file IO |
| python-dotenv | 1.2.2 | BSD-3-Clause | .env loading |
| lru-dict | 1.3.0 | MIT | LRU cache |
| json2xml | 5.2.0 | unverified | JSON→XML conversion |
| pipe | 2.2 | unverified | Infix pipe utilities |
| tfidf-matcher | 0.3.0 | unverified | TF-IDF string matching |
| boto3 / botocore | >=1.40.61 | Apache-2.0 | Shared with the installed layer (satisfied by 1.43.36) |

Licenses marked **unverified** are not asserted because the package is not installed locally — confirm them from the helper-container environment. The MIT/BSD/Apache entries are from well-known project licensing.

### Backend extras (installed separately, per lexical-graph docs)

These are NOT in `requires_dist`; the docs install them on demand for a chosen backend:

- Amazon OpenSearch Serverless: `opensearch-py`, `llama-index-vector-stores-opensearch`
- Postgres/pgvector: `psycopg2-binary`, `pgvector`
- Neo4j: `neo4j`

### document-graph optional extras not installed here

`graphrag-lexical-graph>=3.18.0` (`graphrag`), `neo4j>=5.0.0` (`neo4j`), `graph-notebook>=4.0.0` (`visualization`).

## Dev / test only (installed, not shipped at runtime)

| Component | Version | License |
|-----------|---------|---------|
| pytest | 9.1.1 | MIT |
| pytest-asyncio | 1.4.0 | Apache-2.0 |
| pytest-cov | 7.1.0 | MIT |
| coverage | 7.14.3 | Apache-2.0 |
| iniconfig | 2.3.0 | MIT |
| packaging | 26.2 | Apache-2.0 OR BSD-2-Clause |
| pygments | 2.20.0 | BSD-2-Clause |
| pip | 24.2 | MIT |

## License summary (installed components)

| License | Count |
|---------|-------|
| MIT | 12 |
| Apache-2.0 | 6 |
| BSD-3-Clause | 2 |
| BSD-2-Clause | 1 |
| PSF-2.0 | 1 |
| Apache-2.0 OR BSD-3-Clause (dual) | 1 |
| Apache-2.0 OR BSD-2-Clause (dual) | 1 |
| BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | 1 |

All installed dependencies use permissive (non-copyleft) licenses. No GPL/LGPL/AGPL detected.

## How to regenerate

The values here were read from each `*.dist-info/METADATA`. To produce a fresh CycloneDX BOM from the live environment:

```bash
pip install cyclonedx-bom
cyclonedx-py environment .venv -o sbom/codeproperty-graph.cdx.json
```
