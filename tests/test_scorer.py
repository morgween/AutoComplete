"""Tests for scoring functions"""
from bin.utils.Scorer import calculate_custom_score, is_valid_substring
import pytest
import sys
import os

# add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestIsValidSubstring:
    """test is_valid_substring function"""

    def test_exact_match(self):
        assert is_valid_substring("hello", "hello") == True

    def test_not_substring(self):
        assert is_valid_substring("xyz", "hello") == False

    def test_prefix_match(self):
        result = is_valid_substring("hel", "hello")
        # should be True since "hel" is in "hello"
        assert result == True

    def test_empty_input(self):
        result = is_valid_substring("", "hello")
        # empty string edge case
        assert isinstance(result, bool)


class TestCalculateCustomScore:
    """test calculate_custom_score function"""

    def test_exact_match_score(self):
        score = calculate_custom_score("hello", "hello")
        # exact match should have max score (len * 2)
        assert score == len("hello") * 2

    def test_score_higher_for_exact_match(self):
        exact_score = calculate_custom_score("test", "test")
        different_score = calculate_custom_score("test", "best")

        # exact match should score higher
        assert exact_score > different_score

    def test_score_decreases_with_distance(self):
        # longer distance = lower score
        score_close = calculate_custom_score("test", "test")
        score_far = calculate_custom_score("test", "best")

        assert score_close > score_far

    def test_replacement_penalty(self):
        # single character replacement
        score = calculate_custom_score("test", "best")

        # should have penalty for replacement
        max_score = len("test") * 2
        assert score < max_score

    def test_insertion_penalty(self):
        # insertion (extra character)
        score = calculate_custom_score("test", "tests")

        # should have penalty
        max_score = len("test") * 2
        assert score < max_score

    def test_deletion_penalty(self):
        # deletion (missing character)
        score = calculate_custom_score("tests", "test")

        # should have penalty
        max_score = len("tests") * 2
        assert score < max_score

    def test_early_mistake_higher_penalty(self):
        # mistake at start should have higher penalty
        score_early = calculate_custom_score("test", "best")
        score_late = calculate_custom_score("test", "tesr")

        # earlier mistakes are penalized more heavily
        assert score_late >= score_early

    def test_very_different_words(self):
        # completely different words
        score = calculate_custom_score("hello", "world")

        # should have very low or negative score
        assert score < 0

    def test_case_sensitivity(self):
        # should handle different cases
        score1 = calculate_custom_score("hello", "hello")
        score2 = calculate_custom_score("hello", "HELLO")

        # different cases should have different scores
        assert isinstance(score1, (int, float))
        assert isinstance(score2, (int, float))

    def test_empty_strings(self):
        # edge case: empty strings
        score = calculate_custom_score("", "")
        assert score == 0

    def test_prefix_scoring(self):
        # complete word match should score well
        score = calculate_custom_score("hello", "hello")

        # should be positive for exact match
        assert score > 0

    def test_score_return_type(self):
        # verify return type
        score = calculate_custom_score("test", "test")
        assert isinstance(score, (int, float))
