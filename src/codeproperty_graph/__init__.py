"""Code Property Graph — domain layer for Joern CPG delta ingestion.

Built on document-graph for typed property graph primitives.
Adds CPG-specific models, delta comparison, manifest management,
and tenant lifecycle for incremental code analysis.
"""

__version__ = "0.1.0"

from .models import CPGNode, CPGEdge, Manifest
from .graph_diff import GraphDiff
from .manifest_manager import ManifestManager
from .delta_ingestor import DeltaIngestor
from .tenant_ops import delete_tenant

__all__ = [
    "CPGNode", "CPGEdge", "Manifest",
    "GraphDiff", "ManifestManager", "DeltaIngestor",
    "delete_tenant",
]
