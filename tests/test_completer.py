"""Tests for SentenceCompleter"""
import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bin.Completer import SentenceCompleter
from bin.utils.Enum import AutoCompleteData


class TestSentenceCompleter:
    """test SentenceCompleter class"""

    def setup_method(self):
        """set up test fixtures"""
        self.completer = SentenceCompleter()

    def test_initialization(self):
        assert self.completer.tree is not None
        assert self.completer.sentences is not None
        assert self.completer.index == 0

    def test_add_single_sentence(self):
        self.completer.add_sentence("hello world", "test.txt", 0)

        assert self.completer.index == 1
        assert 0 in self.completer.sentences
        assert self.completer.sentences[0]['sentence'] == "hello world"
        assert self.completer.sentences[0]['filename'] == "test.txt"
        assert self.completer.sentences[0]['offset'] == 0

    def test_add_multiple_sentences(self):
        self.completer.add_sentence("hello world", "test.txt", 0)
        self.completer.add_sentence("goodbye world", "test.txt", 1)
        self.completer.add_sentence("hello there", "test2.txt", 0)

        assert self.completer.index == 3
        assert len(self.completer.sentences) == 3

    def test_get_completions_empty_input(self):
        self.completer.add_sentence("hello world", "test.txt", 0)

        results = self.completer.get_best_k_completions("")
        assert results == []

    def test_get_completions_no_match(self):
        self.completer.add_sentence("hello world", "test.txt", 0)

        results = self.completer.get_best_k_completions("xyz")
        assert results == []

    def test_get_completions_single_word(self):
        self.completer.add_sentence("hello world", "test.txt", 0)
        self.completer.add_sentence("hello there", "test.txt", 1)

        # Use complete word, not partial prefix
        results = self.completer.get_best_k_completions("hello")

        assert len(results) > 0
        assert all(isinstance(r, AutoCompleteData) for r in results)

    def test_get_completions_multiple_words(self):
        self.completer.add_sentence("hello beautiful world", "test.txt", 0)
        self.completer.add_sentence("hello there world", "test.txt", 1)
        self.completer.add_sentence("goodbye world", "test.txt", 2)

        results = self.completer.get_best_k_completions("hello world")

        # should return sentences with both "hello" and "world"
        assert len(results) > 0
        for result in results:
            sentence_lower = result.completed_sentence.lower()
            assert "hello" in sentence_lower
            assert "world" in sentence_lower

    def test_get_completions_max_5_results(self):
        # add more than 5 sentences
        for i in range(10):
            self.completer.add_sentence(f"hello world {i}", "test.txt", i)

        results = self.completer.get_best_k_completions("hello")

        # should return at most 5 results
        assert len(results) <= 5

    def test_get_completions_sorted_by_score(self):
        self.completer.add_sentence("hello world", "test.txt", 0)
        self.completer.add_sentence("hello beautiful world", "test.txt", 1)
        self.completer.add_sentence("helo world", "test.txt", 2)

        results = self.completer.get_best_k_completions("hello")

        # results should be sorted by score (descending)
        if len(results) > 1:
            for i in range(len(results) - 1):
                assert results[i].score >= results[i + 1].score

    def test_words_in_order(self):
        # test private method
        words_in_sentence = ["hello", "beautiful", "world"]
        input_words = ["hello", "world"]

        result = self.completer._words_in_order(words_in_sentence, input_words)
        assert result == True

    def test_words_not_in_order(self):
        words_in_sentence = ["world", "hello"]
        input_words = ["hello", "world"]

        result = self.completer._words_in_order(words_in_sentence, input_words)
        assert result == False

    def test_words_in_order_with_gaps(self):
        words_in_sentence = ["hello", "my", "beautiful", "world"]
        input_words = ["hello", "world"]

        result = self.completer._words_in_order(words_in_sentence, input_words)
        assert result == True

    def test_case_insensitive_search(self):
        self.completer.add_sentence("Hello World", "test.txt", 0)

        results_lower = self.completer.get_best_k_completions("hello")
        results_upper = self.completer.get_best_k_completions("HELLO")

        assert len(results_lower) > 0
        assert len(results_upper) > 0

    def test_autocomplete_data_structure(self):
        self.completer.add_sentence("hello world", "test.txt", 5)

        results = self.completer.get_best_k_completions("hello")

        assert len(results) > 0
        result = results[0]

        assert hasattr(result, 'completed_sentence')
        assert hasattr(result, 'source_text')
        assert hasattr(result, 'offset')
        assert hasattr(result, 'score')

        assert result.completed_sentence == "hello world"
        assert result.source_text == "test.txt"
        assert result.offset == 5

    def test_intersection_then_union_logic(self):
        # add sentences with different word combinations
        self.completer.add_sentence("hello beautiful world", "test.txt", 0)  # has both
        self.completer.add_sentence("hello there friend", "test.txt", 1)     # has only hello
        self.completer.add_sentence("goodbye world", "test.txt", 2)          # has only world

        results = self.completer.get_best_k_completions("hello world")

        # should prioritize sentences with BOTH words (intersection)
        # but also include sentences with only one word (union)
        assert len(results) > 0

        # first result should ideally have both words (highest score)
        if len(results) > 0:
            top_result = results[0].completed_sentence.lower()
            # the intersection result should be ranked higher
            assert "hello" in top_result and "world" in top_result
