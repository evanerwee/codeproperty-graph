# codeproperty-graph — Dependency Architecture

## Library Stack

```mermaid
graph TD
    CPG[codeproperty-graph 0.1.0] --> DG[document-graph 3.0.7]
    DG --> GRT[graphrag-toolkit / lexical-graph 3.18.5]
    GRT --> Neptune[(Amazon Neptune)]
    GRT --> AOSS[(OpenSearch Serverless)]
    CPG --> S3[(Amazon S3)]
    CPG --> Boto3[boto3]
    DG --> Boto3
    DG --> Pydantic
    DG --> NetworkX
    DG --> Pandas
```

## HELPER Services That Use This Stack

```mermaid
graph LR
    subgraph "ECS Fargate — ccms-cluster"
        GH[GraphRAG Helper<br/>graphrag.ccms.local:8080]
        JH[Joern CPG Helper<br/>joern-cpg-sidecar]
    end

    subgraph "Libraries (installed in containers)"
        CPG[codeproperty-graph]
        DG[document-graph]
        LG[lexical-graph]
    end

    subgraph "Storage"
        Neptune[(Neptune)]
        S3[(S3: graphrag-artifacts)]
    end

    GH -->|imports| CPG
    GH -->|imports| DG
    GH -->|imports| LG
    JH -->|imports| CPG

    GH -->|writes nodes/edges| Neptune
    GH -->|reads/writes manifests| S3
    JH -->|writes CPG JSON| S3
```

## A2A Agents (AgentCore) and Their Dependencies

```mermaid
graph TD
    subgraph "AgentCore Runtime (A2A Protocol)"
        CPA[cpg-agent<br/>cpgagent_cpg_agent]
        NIA[neptune-ingest-agent<br/>neptuneingestagent]
        GQA[graph-query-agent<br/>graphqueryagent]
        GIA[graph-index-agent<br/>graphindexagent]
    end

    subgraph "HELPER Services (backends)"
        JH[Joern CPG Helper]
        GH[GraphRAG Helper]
    end

    subgraph "Libraries"
        CPG[codeproperty-graph<br/><i>DeltaIngestor, ManifestManager<br/>GraphDiff, tenant_ops</i>]
        DG[document-graph<br/><i>Node, Edge, batch_*_unwind<br/>CypherBuilder</i>]
        LG[lexical-graph<br/><i>GraphStore, NeptuneWriter<br/>LexicalGraphIndex</i>]
    end

    subgraph "Storage"
        S3[(S3<br/>cpg-exports/{repo}/manifest.json<br/>nodes.json, edges.json)]
        Neptune[(Neptune<br/>CPG nodes + edges<br/>tenant-scoped)]
    end

    CPA -->|delegates to| JH
    NIA -->|delegates to| GH
    GQA -->|delegates to| GH
    GIA -->|delegates to| GH

    JH -->|uses| CPG
    JH -->|writes| S3
    GH -->|uses| CPG
    GH -->|uses| DG
    GH -->|uses| LG
    GH -->|writes| Neptune
    GH -->|reads/writes| S3

    CPG -.->|depends on| DG
    DG -.->|depends on| LG
```

## Delta Ingest Flow (P4)

```mermaid
sequenceDiagram
    participant User
    participant RUN as AI-RUN (workflow engine)
    participant CPA as cpg-agent (A2A)
    participant JH as Joern Helper
    participant S3
    participant NIA as neptune-ingest-agent (A2A)
    participant GH as GraphRAG Helper
    participant Neptune

    User->>RUN: Run cpg-pipeline (repo=amigo-core.zip)
    RUN->>CPA: analyze_repo(repo_s3_uri)
    CPA->>JH: /export
    JH->>JH: joern-parse → joern-export → parse CSVs
    JH->>S3: Write nodes.json + edges.json
    JH->>JH: Compute method signatures (FULL_NAME + HASH)
    JH->>S3: Write manifest.json (signature, job_id, method_sigs)
    JH-->>CPA: output: s3://bucket/cpg-exports/amigo-core/{job}/nodes.json
    CPA-->>RUN: step result

    RUN->>NIA: ingest_cpg(source_s3_uri)
    NIA->>GH: /extract/structured
    GH->>S3: Read nodes.json
    GH->>S3: Read manifest.json (previous)
    
    alt Signature matches (no code changes)
        GH-->>NIA: {"status": "SKIPPED", "reason": "no_changes"}
    else Signature differs (code changed)
        GH->>Neptune: Write new nodes + edges (new tenant_id)
        GH->>Neptune: DETACH DELETE old tenant
        GH->>S3: Update manifest.json
        GH-->>NIA: {"status": "INGESTED", "delta": "+2 -1 ~3 =150"}
    end
    NIA-->>RUN: step result
```

## codeproperty-graph Module Structure

```mermaid
classDiagram
    class CPGNode {
        +id: str
        +node_type: str
        +full_name: str
        +hash: str
        +filename: str
        +signature: str
        +stable_id: str
    }

    class CPGEdge {
        +source_id: str
        +target_id: str
        +edge_type: str
        +properties: dict
        +key: str
    }

    class Manifest {
        +repo: str
        +signature: str
        +job_id: str
        +tenant_id: str
        +method_signatures: dict
    }

    class GraphDiff {
        +compare(previous, current): DiffResult
    }

    class DiffResult {
        +added: dict
        +removed: dict
        +modified: dict
        +unchanged: int
        +has_changes: bool
        +summary: str
    }

    class ManifestManager {
        +compute_signature(method_sigs): str
        +get(repo): Manifest
        +put(manifest): void
        +has_changes(repo, sigs): tuple
    }

    class DeltaIngestor {
        +ingest(repo, job_id, nodes, edges, ...): dict
    }

    DeltaIngestor --> ManifestManager
    DeltaIngestor --> GraphDiff
    DeltaIngestor --> Manifest
    GraphDiff --> DiffResult
    ManifestManager --> Manifest

    note for CPGNode "Identity: full_name\nChange detection: hash\nFrom Joern CPG spec"
    note for CPGEdge "Types: AST, CFG, CDG,\nREACHING_DEF, CALL,\nARGUMENT, DOMINATE"
```

## Relationship to Platform

```mermaid
graph TB
    subgraph "AI-RUN (cyber-agentic.com)"
        Builder[Builder Tab]
        Workflows[Workflows Tab]
        Agents[Agent Registry]
    end

    subgraph "AI-GOV (cyber-ai-governance.com)"
        Assets[AI Assets]
        Trace[AIGP Trace]
    end

    subgraph "A2A Agents"
        CPA[cpg-agent]
        NIA[neptune-ingest-agent]
    end

    subgraph "Libraries"
        CPG[codeproperty-graph]
    end

    Builder -->|creates workflows using| CPA
    Builder -->|creates workflows using| NIA
    Workflows -->|executes| CPA
    Workflows -->|executes| NIA
    Agents -->|registers + names| CPA
    Agents -->|registers + names| NIA
    CPA -->|uses internally| CPG
    NIA -->|uses internally| CPG
    Assets -->|discovers| CPA
    Assets -->|discovers| NIA
    Trace -->|traces invocations of| CPA
    Trace -->|traces invocations of| NIA
```
