"""CPG domain models — typed representations of Joern output."""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional


@dataclass
class CPGNode:
    """A code property graph node with Joern metadata.

    Identity: full_name (stable across line shifts)
    Change detection: hash (content fingerprint from Joern)
    """

    id: str
    node_type: str  # METHOD, CALL, IDENTIFIER, LITERAL, etc.
    full_name: str = ""
    hash: str = ""
    filename: str = ""
    name: str = ""
    code: str = ""
    signature: str = ""
    line_number: Optional[int] = None
    is_external: bool = False
    properties: Dict[str, Any] = field(default_factory=dict)

    @property
    def stable_id(self) -> str:
        """Content-addressed identity for delta comparison."""
        return self.full_name or self.id


@dataclass
class CPGEdge:
    """A code property graph edge with semantic metadata.

    Joern edge types: AST, CFG, CDG, REACHING_DEF, CALL, ARGUMENT, DOMINATE, etc.
    """

    source_id: str
    target_id: str
    edge_type: str  # AST, CFG, CDG, REACHING_DEF, CALL, ARGUMENT
    properties: Dict[str, Any] = field(default_factory=dict)

    @property
    def key(self) -> str:
        """Unique edge identity for diff."""
        return f"{self.source_id}->{self.edge_type}->{self.target_id}"


@dataclass
class Manifest:
    """CPG extraction manifest — tracks the current graph state for a repo."""

    repo: str
    signature: str  # sha256 of sorted method full_name:hash pairs
    job_id: str
    tenant_id: str
    exported_at: str
    nodes_path: str
    edges_path: str
    method_signatures: Dict[str, str] = field(default_factory=dict)  # full_name → hash
