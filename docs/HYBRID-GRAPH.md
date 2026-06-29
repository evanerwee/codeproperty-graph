# Hybrid Graph: Lexical + Code Property Graph

> PRIVATE AND PROPRIETARY. Owned by Kanjani AI Research. See [NOTICE.md](NOTICE.md).

## 1. Concept

A software repository is not just code. It's code **plus** documentation, design decisions, commit history, compliance notes, and human intent. To fully understand a codebase, you need both:

| Layer | Source | Extraction | Purpose |
|-------|--------|-----------|---------|
| **Code Property Graph** | Source files (.py, .java, .ts) | Joern (deterministic, AST-based) | Structure, data flow, call graph, vulnerabilities |
| **Lexical Graph** | Docs, README, comments, ADRs | LLM extraction (semantic) | Concepts, decisions, requirements, compliance |

Separately, each graph answers different questions. Together, they answer questions neither can alone.

## 2. Architecture

```mermaid
graph TB
    subgraph "Source Repository"
        Code[Source Code<br/>.py .java .ts]
        Docs[Documentation<br/>README, ADR, comments, PDFs]
    end

    subgraph "Extraction"
        Joern[Joern CPG Export<br/>deterministic, no LLM]
        LLM[LLM Extraction<br/>entity + relationship extraction]
    end

    subgraph "Neptune (same tenant)"
        CPG[Code Property Graph<br/>METHOD, CALL, CFG, AST<br/>REACHING_DEF, DOMINATE]
        LG[Lexical Graph<br/>Concept, Decision, Requirement<br/>RELATES_TO, MENTIONED_IN]
        Cross[Cross-Graph Edges<br/>IMPLEMENTS, DOCUMENTS<br/>VIOLATES, TESTS]
    end

    subgraph "Resolution"
        ER[Entity Resolution<br/>match lexical entities to code nodes]
    end

    Code --> Joern --> CPG
    Docs --> LLM --> LG
    CPG --> ER
    LG --> ER
    ER --> Cross
```

## 3. Graph Layers in Detail

### Code Property Graph (document-graph / codeproperty-graph)

Extracted by Joern. Deterministic. No LLM cost.

**Node types**: METHOD, CALL, IDENTIFIER, LITERAL, LOCAL, TYPE_DECL, FILE, NAMESPACE  
**Edge types**: AST, CFG, CDG, REACHING_DEF, CALL, ARGUMENT, DOMINATE, POST_DOMINATE  
**Identity**: `full_name` (stable across line shifts)  
**Change detection**: `hash` (Joern content fingerprint per method)

### Lexical Graph (graphrag-toolkit / lexical-graph)

Extracted by LLM (Claude/Nova). Semantic. Captures human intent.

**Node types**: Concept, Decision, Requirement, Risk, Control, Component  
**Edge types**: RELATES_TO, DEPENDS_ON, IMPLEMENTS, MITIGATES, MENTIONED_IN  
**Identity**: Entity name (resolved via embeddings)  
**Source**: Chunked text with provenance back to source document

### Cross-Graph Edges (entity resolution)

Created by matching lexical entities to code nodes. This is the bridge.

| Edge Type | From | To | Meaning |
|-----------|------|-----|---------|
| IMPLEMENTS | Concept/Requirement | METHOD | This method implements this concept |
| DOCUMENTS | Chunk | METHOD/TYPE_DECL | This text documents this code |
| TESTS | Concept | METHOD | This test validates this requirement |
| VIOLATES | METHOD | Decision/Policy | This code violates this policy |
| DEPENDS_ON | Component (lexical) | NAMESPACE (code) | Architectural dependency |

## 4. Entity Resolution Strategy

The bridge between graphs requires matching fuzzy lexical entities to precise code identifiers:

```mermaid
sequenceDiagram
    participant LG as Lexical Graph
    participant ER as Entity Resolver
    participant CPG as Code Property Graph

    LG->>ER: Entity: "rate limiter"
    ER->>CPG: Search full_name CONTAINS "rate_limit"
    CPG-->>ER: METHOD: services.rate_limiter.check_quota
    ER->>ER: Confidence: 0.92 (name similarity + file proximity)
    ER-->>LG: Create IMPLEMENTS edge
```

Resolution methods (in priority order):
1. **Exact match**: entity name == method `name` field
2. **Fuzzy match**: normalized entity ∈ method `full_name` (underscore/camel split)
3. **Embedding similarity**: entity embedding vs. method docstring/code embedding
4. **Co-location**: entity mentioned in same file as the method

## 5. Query Examples

### Questions only the hybrid graph can answer:

**"Which design decisions have no implementing code?"**
```cypher
MATCH (d:Decision)
WHERE NOT (d)-[:IMPLEMENTS]->(:METHOD)
RETURN d.name, d.source_document
```

**"Which methods are undocumented?"**
```cypher
MATCH (m:METHOD)
WHERE NOT (:Chunk)-[:DOCUMENTS]->(m)
AND m.is_external = false
RETURN m.full_name, m.filename
```

**"What's the blast radius of changing this method?"**
```cypher
MATCH (m:METHOD {full_name: "auth.validate_token"})
OPTIONAL MATCH (m)<-[:CALLS*1..3]-(caller:METHOD)
OPTIONAL MATCH (m)<-[:IMPLEMENTS]-(concept)
OPTIONAL MATCH (concept)<-[:DEPENDS_ON]-(component)
RETURN caller.full_name, concept.name, component.name
```

**"Show me code that violates our security policy"**
```cypher
MATCH (m:METHOD)-[:VIOLATES]->(p:Policy)
RETURN m.full_name, m.filename, m.line_number, p.name
```

**"Trace from compliance requirement to code to test"**
```cypher
MATCH (r:Requirement)-[:IMPLEMENTS]->(m:METHOD)<-[:TESTS]-(t:Concept)
RETURN r.name, m.full_name, t.name
```

## 6. Implementation Path

### What exists today:
- Code Property Graph: Joern → nodes.json/edges.json → Neptune (via codeproperty-graph)
- Lexical Graph: Documents → LLM extraction → Neptune (via graphrag-toolkit)
- Both write to the same Neptune cluster with tenant isolation

### What's needed for hybrid:
1. **Shared tenant scope** — both graphs use same `tenant_id` for a repo
2. **Entity resolution pass** — after both graphs are built, run matching
3. **Cross-edge writer** — create IMPLEMENTS/DOCUMENTS/VIOLATES edges
4. **Hybrid query API** — single endpoint that traverses across both layers

### Where it lives:
- Entity resolution logic → `codeproperty-graph` library (new module: `entity_resolver.py`)
- Cross-edge types → defined in `codeproperty-graph.models`
- The resolution pass is triggered after both extraction pipelines complete
- graphrag-toolkit's existing entity resolution infrastructure is reused

## 7. Relationship to Master Evidence Graph

The hybrid graph IS the Master Evidence Graph for software:
- **Code property graph** = structural evidence (what the code does)
- **Lexical graph** = intent evidence (what it should do, why it exists)
- **Cross-graph edges** = traceability (proof that intent is implemented)
- **Verdicts** = queries across the hybrid graph that produce pass/fail determinations

This is the foundation for automated software verdicts: "Does this code do what the docs say, comply with policy, and pass all stated requirements?"
