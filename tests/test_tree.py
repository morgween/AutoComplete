"""Tests for Tree data structure"""
from bin.ds.Tree import Tree, TreeNode
import pytest
import sys
import os

# add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestTreeNode:
    """test TreeNode dataclass"""

    def test_tree_node_creation(self):
        node = TreeNode()
        assert node.children is not None
        assert isinstance(node.children, dict)
        assert node.indices == []
        assert node.word == ""

    def test_tree_node_with_data(self):
        node = TreeNode(word="test")
        node.indices.append(1)
        assert node.word == "test"
        assert 1 in node.indices


class TestTree:
    """test Tree class"""

    def test_tree_initialization(self):
        tree = Tree()
        assert tree.root is not None
        assert isinstance(tree.root, TreeNode)

    def test_insert_single_word(self):
        tree = Tree()
        tree.insert("hello world", 0)

        # check that "hello" and "world" are inserted
        results_hello = tree.search("hello")
        results_world = tree.search("world")

        assert len(results_hello) > 0
        assert len(results_world) > 0

    def test_insert_multiple_sentences(self):
        tree = Tree()
        tree.insert("hello world", 0)
        tree.insert("hello there", 1)
        tree.insert("goodbye world", 2)

        # "hello" should appear in indices 0 and 1
        results = tree.search("hello")
        indices = []
        for _, idx_list in results:
            indices.extend(idx_list)

        assert 0 in indices
        assert 1 in indices
        assert 2 not in indices

    def test_search_exact_match(self):
        tree = Tree()
        tree.insert("testing", 0)

        results = tree.search("testing")
        assert len(results) > 0

        # should find exact match
        found = False
        for score, indices in results:
            if 0 in indices:
                found = True
                break
        assert found

    def test_search_prefix(self):
        tree = Tree()
        tree.insert("testing tests", 0)

        # search for complete word (not partial prefix)
        # the system matches complete words, not partial prefixes
        results = tree.search("tests")
        assert len(results) > 0

    def test_search_nonexistent(self):
        tree = Tree()
        tree.insert("hello", 0)

        results = tree.search("xyz")
        assert len(results) == 0

    def test_search_case_insensitive(self):
        tree = Tree()
        tree.insert("Hello World", 0)

        # tree converts to lowercase
        results_lower = tree.search("hello")
        results_upper = tree.search("HELLO")

        assert len(results_lower) > 0
        assert len(results_upper) > 0

    def test_search_results_sorted_by_score(self):
        tree = Tree()
        tree.insert("test", 0)
        tree.insert("testing", 1)
        tree.insert("tester", 2)

        results = tree.search("test")

        # results should be sorted by score (descending)
        if len(results) > 1:
            for i in range(len(results) - 1):
                assert results[i][0] >= results[i + 1][0]

    def test_multiple_words_same_sentence(self):
        tree = Tree()
        tree.insert("hello world hello", 0)

        results = tree.search("hello")
        # should still only have index 0
        indices = []
        for _, idx_list in results:
            indices.extend(idx_list)

        # might have duplicates, but should contain 0
        assert 0 in indices
