# GraphRAG-Aligned Federated Architecture

## 1. Purpose

This document rewrites the proposed architecture using the terminology and reference model from **GraphRAG.com** so that the client team and our team share a common domain vocabulary.[^graphrag-home][^graphrag-intro]

The architecture is intentionally grounded in the two primary graph shapes emphasized by GraphRAG.com:

- **Lexical Graph** for human-authored content such as Confluence pages, chunks, extracted entities, diagrams, and other multimodal documentation artifacts.[^lexical-graph]
- **Domain Graph** for structured domain knowledge: real-world entities and relationships. In our case, the Code Property Graph (CPG), canonical application/repository/API identity, and later the Evidence Graph are all domain-graph instances.[^domain-graph]

The runtime retrieval pattern is a **multi-graph GraphRAG** approach where vector search identifies entry points and graph traversal assembles grounded context, consistent with GraphRAG.com’s **Graph-Enhanced Vector Search** pattern.[^gevs]

---

## 2. Architecture Intent

We are **not** building one monolithic graph. We are building a **phased, federated architecture** consisting of:

### Phase 1 (Green)
- **Confluence Lexical Graph**
- **Program Domain Graph** implemented as a **Code Property Graph**
- **Semantic Code Overlay** on top of the raw CPG
- **Minimal canonical identity/domain nodes** required to link documentation to code

### Phase 2 (Amber)
- **Evidence Domain Graph**
- Additional artifacts such as **SBOM**, **CVE**, **scanner findings**, **tickets/exceptions**, **attestations**, and other assessment artifacts
- Expanded cross-graph linking and retrieval over those evidence objects

---

## 3. Terminology

| Term | GraphRAG.com alignment | Definition |
|---|---|---|
| Lexical Graph | Graph shape | Graph derived from human-authored content such as documents, pages, chunks, statements, facts, topics, images, and diagrams.[^lexical-graph] |
| Multimodal Lexical Graph | Lexical Graph instance | A Lexical Graph for Confluence pages, attachments, diagrams, tables, screenshots, and images. |
| Domain Graph | Graph shape | Graph containing structured domain knowledge: real-world entities and their relationships.[^domain-graph] |
| Program Domain Graph | Domain Graph instance | A Domain Graph representing program/code behavior. |
| Code Property Graph (CPG) | Program Domain Graph implementation | Program graph combining code structure and program-analysis relationships such as AST, call graph, control flow, and data flow. |
| Semantic Code Overlay | Program Domain Graph overlay | Higher-level semantic layer over the raw CPG, including method summaries, endpoint behavior summaries, source-to-sink path summaries, and vulnerability pattern summaries. |
| Canonical Domain Nodes | Domain Graph instance | Minimal identity spine for applications, repositories, services, APIs, and controls needed to connect documentation to implementation. |
| Evidence Domain Graph | Domain Graph instance | Graph of evidence artifacts such as SBOM, CVEs, scanner findings, tickets, exceptions, signed attestations, and assessment results. |
| Multi-Graph GraphRAG | Retrieval pattern | Retrieval pattern that plans across multiple graph/vector indexes, traverses relationships, and assembles grounded context for generation.[^gevs] |

---

## 4. Phase Legend

- **Green** = **Phase 1** scope  
- **Amber** = **Phase 2** scope  
- **Gray** = shared orchestration/runtime components

Recommended colors for Mermaid:
- Phase 1 Green: `#D9F2E6`
- Phase 2 Amber: `#FFBF00`
- Shared Gray: `#ECEFF1`

---

## 5. Architecture at a Glance

```mermaid
flowchart TB
    Q[User Question]
    ORCH[GraphRAG Retrieval Orchestrator]
    CTX[Context Assembly]
    LLM[LLM Answer]
    OUT[Grounded Answer + Provenance]

    Q --> ORCH
    ORCH --> CTX
    CTX --> LLM --> OUT

    subgraph LG[Phase 1 - Lexical Graph]
        CONF[Confluence Pages]
        MEDIA[Diagrams / Images / Tables]
        CHUNK[Chunks + Embeddings]
        LEXENT[Extracted Entities / Topics / Statements]

        CONF --> CHUNK
        MEDIA --> CHUNK
        CHUNK --> LEXENT
    end

    subgraph DG1[Phase 1 - Program Domain Graph]
        APP[Application]
        REPO[Repository]
        API[API Endpoint]
        CTRL[Control]
        CPG[Code Property Graph]
        SEM[Semantic Code Overlay]
        METHOD[Method / Class / Module]
        PATH[Call / Control / Data Flow Path]

        APP --> REPO
        APP --> API
        APP --> CTRL
        REPO --> CPG
        CPG --> METHOD
        METHOD --> PATH
        SEM --> METHOD
        SEM --> PATH
    end

    subgraph DG2[Phase 2 - Evidence Domain Graph]
        SBOM[SBOM Package]
        CVE[CVE]
        SCAN[Scanner Finding]
        TICKET[Ticket / Exception]
        ATTEST[Attestation / Assessment]
        FINDING[Security Finding]

        CVE --> SBOM
        SCAN --> FINDING
        TICKET --> FINDING
        ATTEST --> FINDING
    end

    LEXENT -. describes / mentions .-> APP
    LEXENT -. describes / mentions .-> API
    LEXENT -. describes / mentions .-> CTRL

    PATH --> CTX
    CHUNK --> CTX
    APP --> CTX
    API --> CTX
    FINDING --> CTX

    SBOM --> REPO
    FINDING --> APP
    FINDING --> CTRL
    FINDING --> PATH

    classDef phase1 fill:#D9F2E6,stroke:#2E7D32,color:#1B4332,stroke-width:1.5px;
    classDef phase2 fill:#FFBF00,stroke:#B26A00,color:#5C3A00,stroke-width:1.5px;
    classDef shared fill:#ECEFF1,stroke:#607D8B,color:#263238,stroke-width:1.5px;

    class CONF,MEDIA,CHUNK,LEXENT,APP,REPO,API,CTRL,CPG,SEM,METHOD,PATH phase1;
    class SBOM,CVE,SCAN,TICKET,ATTEST,FINDING phase2;
    class Q,ORCH,CTX,LLM,OUT shared;
```

**Interpretation**
- The **Confluence Lexical Graph** is a **Lexical Graph** per GraphRAG.com.[^lexical-graph]
- The **CPG and Semantic Code Overlay** are a **Domain Graph instance** for the program/code domain.[^domain-graph]
- The **Evidence Graph** is introduced in **Phase 2** as an additional **Domain Graph instance**.

---

## 6. Source-to-Graph Mapping by Phase

```mermaid
flowchart LR
    subgraph SRC[Source Systems]
        CONF_SRC[Confluence]
        CODE_SRC[Source Code Repositories]
        SBOM_SRC[SBOM Sources]
        SCAN_SRC[Security Scanners]
        TICKET_SRC[Ticketing / Exceptions]
        ATTEST_SRC[Assessments / Attestations]
    end

    subgraph P1L[Phase 1 - Lexical Graph]
        DOC[Document / Page]
        CH[Chunk + Embedding]
        MM[Image / Diagram / Table Summary]
        ENT[Extracted Entity / Statement]
    end

    subgraph P1D[Phase 1 - Program Domain Graph]
        APP2[Application]
        REPO2[Repository]
        API2[API Endpoint]
        CPG2[Code Property Graph]
        SEM2[Semantic Code Overlay]
        FLOW2[Method / Path / Slice]
    end

    subgraph P2E[Phase 2 - Evidence Domain Graph]
        SBOM2[Package]
        CVE2[CVE]
        FIND2[Finding]
        TICK2[Ticket / Exception]
        ATT2[Attestation]
    end

    CONF_SRC --> DOC
    DOC --> CH
    DOC --> MM
    CH --> ENT
    MM --> ENT

    CODE_SRC --> CPG2
    SEM2 --> FLOW2
    CPG2 --> FLOW2

    SBOM_SRC --> SBOM2
    SCAN_SRC --> FIND2
    TICKET_SRC --> TICK2
    ATTEST_SRC --> ATT2
    CVE2 --> SBOM2
    TICK2 --> FIND2
    ATT2 --> FIND2

    ENT -. links to .-> APP2
    ENT -. links to .-> API2
    APP2 --> REPO2
    APP2 --> API2
    REPO2 --> CPG2
    API2 --> FLOW2

    FIND2 --> APP2
    FIND2 --> FLOW2
    SBOM2 --> REPO2

    classDef phase1 fill:#D9F2E6,stroke:#2E7D32,color:#1B4332,stroke-width:1.5px;
    classDef phase2 fill:#FFBF00,stroke:#B26A00,color:#5C3A00,stroke-width:1.5px;
    classDef shared fill:#ECEFF1,stroke:#607D8B,color:#263238,stroke-width:1.5px;

    class DOC,CH,MM,ENT,APP2,REPO2,API2,CPG2,SEM2,FLOW2 phase1;
    class SBOM2,CVE2,FIND2,TICK2,ATT2 phase2;
    class CONF_SRC,CODE_SRC,SBOM_SRC,SCAN_SRC,TICKET_SRC,ATTEST_SRC shared;
```

---

## 7. Retrieval Model by Phase

This architecture follows the GraphRAG pattern of using semantic retrieval to find entry points and graph traversal to gather connected context.[^gevs]

```mermaid
flowchart TB
    ASK[Question]
    PLAN[Query Planner]
    LEX[Lexical Retrieval]
    CODE[Program Retrieval]
    EVID[Evidence Retrieval]
    XTRAV[Cross-Graph Traversal]
    PKG[Grounded Context Package]
    RESP[Answer + Provenance]

    ASK --> PLAN
    PLAN --> LEX
    PLAN --> CODE
    PLAN --> EVID

    subgraph P1R[Phase 1 Paths]
        LCH[Confluence Chunk / Section]
        LENT[Doc Entity / Statement]
        CAPI[Application / API Candidate]
        CMETH[Method / Path Candidate]
        CPROOF[CPG Proof Path]

        LEX --> LCH --> LENT --> CAPI
        CODE --> CAPI --> CMETH --> CPROOF
    end

    subgraph P2R[Phase 2 Paths]
        EFIND[Finding / Evidence Candidate]
        EPKG[SBOM / CVE / Ticket Context]

        EVID --> EFIND --> EPKG
    end

    CAPI --> XTRAV
    CPROOF --> XTRAV
    EFIND --> XTRAV
    EPKG --> XTRAV
    XTRAV --> PKG --> RESP

    classDef phase1 fill:#D9F2E6,stroke:#2E7D32,color:#1B4332,stroke-width:1.5px;
    classDef phase2 fill:#FFBF00,stroke:#B26A00,color:#5C3A00,stroke-width:1.5px;
    classDef shared fill:#ECEFF1,stroke:#607D8B,color:#263238,stroke-width:1.5px;

    class LCH,LENT,CAPI,CMETH,CPROOF phase1;
    class EFIND,EPKG phase2;
    class ASK,PLAN,LEX,CODE,EVID,XTRAV,PKG,RESP shared;
```

### Phase 1 retrieval examples
- “Which Confluence pages describe this application or API?”
- “Where is this API implemented in code?”
- “What method or path handles this request?”
- “Does the code path reflect the documented behavior?”

### Phase 2 retrieval examples
- “Which findings relate to this API or method?”
- “Which packages and CVEs affect this repository?”
- “What evidence supports this security conclusion?”

---

## 8. Phase 1 Scope Detail

### 8.1 Goal
Phase 1 should prove that documentation and code can be linked and queried together using GraphRAG-aligned graph shapes.

### 8.2 In Scope
- Confluence ingestion
- Multimodal lexical extraction for pages, sections, diagrams, and images
- Chunking and embeddings
- Entity/topic/statement extraction
- CPG extraction for the selected repositories
- Semantic Code Overlay generation
- Minimal canonical domain nodes: application, repository, API, control
- Cross-linking between lexical artifacts and code/domain artifacts
- Retrieval, traversal, and grounded answer assembly

### 8.3 Out of Scope
- Full enterprise evidence coverage
- SBOM/CVE integration
- Scanner findings and ticketing integration
- Attestation workflows
- Broad control catalog ingestion beyond the minimum needed for the pilot

### 8.4 Phase 1 Success Criteria
1. Link Confluence pages to the correct application/repository/API.
2. Traverse from a documented API or control to the relevant code implementation.
3. Return code-grounded context with provenance.
4. Demonstrate that semantic retrieval identifies the right entry points and graph traversal provides the proof path.

---

## 9. Phase 2 Scope Detail

### 9.1 Goal
Phase 2 expands the architecture into a richer **Evidence Domain Graph** so that code and documentation can be interpreted alongside security and assurance evidence.

### 9.2 In Scope
- SBOM ingestion and package normalization
- CVE ingestion and mapping to packages/repositories
- Scanner finding ingestion and normalization
- Tickets, exceptions, waivers, and remediation tracking
- Attestations and assessment results
- Linking findings to applications, repositories, controls, and code paths
- Cross-graph retrieval that combines lexical, code, and evidence contexts

### 9.3 Phase 2 Success Criteria
1. Trace from an application or API to evidence artifacts affecting it.
2. Explain findings using linked documentation, code paths, and evidence objects.
3. Show provenance for evidence, including source system and freshness.
4. Support richer risk and control questions across all graphs.

---

## 10. Implementation Guidance

### 10.1 Core design rule
Use vectors as **entry points**, not as proof.

- **Lexical Graph** embeddings find relevant documentation chunks and multimodal summaries.
- **Program Domain Graph** embeddings find relevant methods, endpoints, or source-to-sink summaries.
- **Evidence Domain Graph** embeddings find relevant findings or evidence bundles.
- **Graph traversal** provides the connected context and provenance.

### 10.2 Embedding targets
**Good Phase 1 embedding targets**
- Confluence chunks
- table summaries
- image/diagram summaries
- method summaries
- endpoint summaries
- source-to-sink summaries
- semantic path summaries

**Good Phase 2 embedding targets**
- finding summaries
- evidence bundle summaries
- package risk summaries
- control intent summaries

**Do not use as primary embedding units**
- raw AST nodes
- raw identifiers
- raw edges
- control IDs alone
- CVE IDs alone

---

## 11. Client Questions to Confirm

### 11.1 Phase 1 - Confluence Lexical Graph
1. Which Confluence spaces are in scope for the pilot?
2. Should we ingest only pages, or also attachments, comments, diagrams, PDFs, and images?
3. Is OCR required for embedded diagrams and screenshots?
4. Which metadata must be preserved: author, timestamps, labels, version, permissions?
5. Must Confluence permissions be enforced at retrieval time?

### 11.2 Phase 1 - Program Domain Graph / CPG
1. Which CPG extractor is in use?
2. Which languages and repository types are in scope?
3. Are AST, call graph, control flow, and data flow all available?
4. What is the stable identifier for application, repository, API, file, method, and graph node?
5. Which semantic overlays are required first: method summaries, endpoint summaries, source-to-sink paths, or vulnerability patterns?
6. How should APIs be mapped from documentation to code implementation?

### 11.3 Phase 2 - Evidence Domain Graph
1. Which evidence sources are in scope first: SBOM, CVE, scanners, tickets, attestations?
2. What is the canonical finding model?
3. How should findings link to applications, repositories, packages, APIs, controls, and code paths?
4. What evidence is authoritative versus advisory?
5. How is evidence versioned, refreshed, and invalidated?

### 11.4 Cross-Graph Identity and Retrieval
1. What is the canonical identifier for an application/service across Confluence, source code, and evidence systems?
2. How are aliases and renamed services handled?
3. When documentation and code disagree, which source wins and how is the disagreement surfaced?
4. What provenance must be returned with every answer?
5. What confidence signals should be included: vector score, graph path strength, freshness, authority, or all of the above?

---

## 12. Recommended Pilot

A practical pilot should use one vertical slice:

- one application
- one repository
- one Confluence space
- one API or control family
- one CPG extraction
- and, in Phase 2, one SBOM source and one scanner source

This keeps the architecture testable while still proving the full end-to-end model.

---

## 13. Footnotes

[^graphrag-home]: GraphRAG.com, **GraphRAG with a Knowledge Graph**, https://graphrag.com/
[^graphrag-intro]: GraphRAG.com, **Intro to GraphRAG**, https://graphrag.com/concepts/intro-to-graphrag/
[^lexical-graph]: GraphRAG.com, **Lexical Graph**, https://graphrag.com/reference/knowledge-graph/lexical-graph/
[^domain-graph]: GraphRAG.com, **Domain Graph**, https://graphrag.com/reference/knowledge-graph/domain-graph/
[^gevs]: GraphRAG.com, **Graph-Enhanced Vector Search**, https://graphrag.com/reference/graphrag/graph-enhanced-vector-search/
