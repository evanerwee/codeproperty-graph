# Required AWS Services — codeproperty-graph

Services are grouped by requirement level:

- **Required** — directly exercised by `codeproperty-graph` code; the library cannot run without them.
- **Conditional** — required for the full platform / hybrid-graph and helper services described in the architecture docs, but not called directly by this library.
- **Supporting** — operational dependencies implied by running the above (not named in code or docs).

## Required (confirmed in code and/or in use)

| Service | Purpose | Evidence |
|---------|---------|----------|
| Amazon S3 | Stores CPG artifacts (`manifest.json`, `nodes.json`, `edges.json` under `cpg-exports/`); Bedrock Knowledge Bases data source | `manifest_manager.py` → `boto3.client("s3")`; user-confirmed |
| Amazon Neptune | Graph store for CPG nodes/edges; tenant-scoped writes and `DETACH DELETE` (openCypher) | `tenant_ops.py`, `delta_ingestor.py` → `graph_store.execute_query()`; user-confirmed |
| Amazon OpenSearch Serverless | Vector store (AOSS) for lexical-graph embeddings and the Bedrock Knowledge Bases vector index | user-confirmed; `ARCHITECTURE.md`, document-graph README (`aoss://`) |
| Amazon Bedrock | Foundation models for lexical-graph extraction/query, plus the managed features below | user-confirmed; `HYBRID-GRAPH.md` |
| &nbsp;&nbsp;↳ Bedrock Prompt Management | Stores/versions prompts for the extraction and query pipelines | user-confirmed ([console](https://us-east-1.console.aws.amazon.com/bedrock/home?region=us-east-1#/prompt-management)) |
| &nbsp;&nbsp;↳ Bedrock Knowledge Bases | Managed RAG: S3 data source + OpenSearch Serverless vectors + Bedrock embeddings | user-confirmed ([console](https://us-east-1.console.aws.amazon.com/bedrock/home?region=us-east-1#/knowledge-bases)) |
| &nbsp;&nbsp;↳ Bedrock Batch Inference | Batch extraction mode for large-scale ingestion | user-confirmed ([console](https://us-east-1.console.aws.amazon.com/bedrock/home?region=us-east-1#/batch-inference)) |
| AWS IAM | Identity/permissions for boto3 calls to S3, Neptune, Bedrock, OpenSearch | Implicit — boto3 requires credentials/role |

## Conditional (full platform / helper services)

| Service | Purpose | Evidence |
|---------|---------|----------|
| Amazon Bedrock AgentCore | A2A runtime for cpg-agent, neptune-ingest-agent, graph-query-agent, graph-index-agent | `ARCHITECTURE.md` |
| Amazon ECS | Orchestrates GraphRAG Helper + Joern CPG Helper (`ccms-cluster`) | `ARCHITECTURE.md` |
| AWS Fargate | Serverless compute for the ECS helper services | `ARCHITECTURE.md` |
| Amazon SageMaker | Notebook instance provisioned in the graphrag-toolkit stack | document-graph README |
| Amazon VPC | Network boundary for Neptune / AOSS / SageMaker | document-graph README |
| AWS CloudFormation | Provisions Neptune + OpenSearch Serverless + SageMaker | document-graph README |
| AWS Glue | Optional schema discovery source via document-graph Glue schema provider | document-graph schema providers |

## Supporting (implied operational dependencies)

| Service | Purpose | Evidence |
|---------|---------|----------|
| Amazon ECR | Container image registry for Fargate helper services | Implied (ECS/Fargate) |
| Amazon CloudWatch | Logs/metrics for ECS/Fargate, AgentCore, Neptune | Implied (standard observability) |
| AWS STS | Temporary credentials / role assumption for cross-service access | Implied (boto3 role assumption) |
| AWS KMS | Encryption at rest for S3 / Neptune / OpenSearch | Implied (encryption at rest) |

## Two footprints

**A. `codeproperty-graph` standalone** (delta ingestion + manifests only, no lexical/hybrid graph):

1. **Amazon S3** — manifest + export storage
2. **Amazon Neptune** — graph writes/deletes
3. **AWS IAM** — access to the above

**B. Your deployment (hybrid graph + RAG), user-confirmed:**

1. **Amazon S3** — artifacts + Knowledge Bases data source
2. **Amazon Neptune** — CPG + lexical graph store
3. **Amazon OpenSearch Serverless** — vector store / KB vector index
4. **Amazon Bedrock** — foundation models, plus Prompt Management, Knowledge Bases, Batch Inference
5. **AWS IAM** — access to all of the above

Everything in the Conditional and Supporting tiers is for the broader platform (helper services, A2A agents, provisioning, and operations).
