"""Tests for codeproperty-graph core components."""

from codeproperty_graph.graph_diff import GraphDiff, DiffResult
from codeproperty_graph.manifest_manager import ManifestManager
from codeproperty_graph.models import CPGNode, CPGEdge, Manifest


def test_graph_diff_no_changes():
    prev = {"pkg.Foo.bar": "hash1", "pkg.Foo.baz": "hash2"}
    curr = {"pkg.Foo.bar": "hash1", "pkg.Foo.baz": "hash2"}
    result = GraphDiff.compare(prev, curr)
    assert not result.has_changes
    assert result.unchanged == 2
    assert result.summary == "+0 -0 ~0 =2"


def test_graph_diff_added():
    prev = {"pkg.Foo.bar": "h1"}
    curr = {"pkg.Foo.bar": "h1", "pkg.Foo.new_method": "h2"}
    result = GraphDiff.compare(prev, curr)
    assert result.has_changes
    assert "pkg.Foo.new_method" in result.added


def test_graph_diff_removed():
    prev = {"pkg.Foo.bar": "h1", "pkg.Foo.old": "h2"}
    curr = {"pkg.Foo.bar": "h1"}
    result = GraphDiff.compare(prev, curr)
    assert "pkg.Foo.old" in result.removed


def test_graph_diff_modified():
    prev = {"pkg.Foo.bar": "hash_v1"}
    curr = {"pkg.Foo.bar": "hash_v2"}
    result = GraphDiff.compare(prev, curr)
    assert "pkg.Foo.bar" in result.modified
    assert result.modified["pkg.Foo.bar"] == "hash_v2"


def test_graph_diff_mixed():
    prev = {"a": "1", "b": "2", "c": "3"}
    curr = {"a": "1", "b": "CHANGED", "d": "4"}
    result = GraphDiff.compare(prev, curr)
    assert result.added == {"d": "4"}
    assert result.removed == {"c": "3"}
    assert result.modified == {"b": "CHANGED"}
    assert result.unchanged == 1
    assert result.summary == "+1 -1 ~1 =1"


def test_cpg_node_stable_id():
    node = CPGNode(id="123", node_type="METHOD", full_name="pkg.MyClass.run")
    assert node.stable_id == "pkg.MyClass.run"


def test_cpg_node_stable_id_fallback():
    node = CPGNode(id="456", node_type="LITERAL")
    assert node.stable_id == "456"


def test_cpg_edge_key():
    edge = CPGEdge(source_id="1", target_id="2", edge_type="AST")
    assert edge.key == "1->AST->2"


def test_manifest_signature():
    mgr = ManifestManager.__new__(ManifestManager)
    mgr._bucket = "test"
    mgr._prefix = "cpg-exports"
    mgr._s3 = None
    sig = mgr.compute_signature({"a": "1", "b": "2"})
    assert sig.startswith("sha256:")
    # Deterministic
    assert sig == mgr.compute_signature({"b": "2", "a": "1"})
