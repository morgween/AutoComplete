"""
performance and benchmark tests for the autocomplete system.

these tests measure:
- application startup time (cold vs cached)
- suggestion generation speed for various inputs
- search performance with different dataset sizes
- memory usage patterns

run with: pytest tests/performance_test.py -v --benchmark-only
"""

import pytest
import sys
import os
import pickle

# add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bin.Completer import SentenceCompleter
from bin.utils.DP import DataParser
from bin.ds.Tree import Tree


class TestDataGenerator:
    """helper class to generate test datasets of various sizes."""

    @staticmethod
    def generate_sentences(count, avg_words=5):
        """generate realistic test sentences."""
        words_pool = [
            "hello", "world", "python", "programming", "computer", "science",
            "algorithm", "data", "structure", "machine", "learning", "artificial",
            "intelligence", "neural", "network", "deep", "software", "engineering",
            "development", "testing", "performance", "optimization", "speed",
            "memory", "cache", "database", "query", "search", "index", "tree"
        ]

        sentences = []
        for i in range(count):
            # vary sentence length
            num_words = max(2, avg_words + (i % 5) - 2)
            sentence_words = [words_pool[(i * 7 + j) % len(words_pool)]
                             for j in range(num_words)]
            sentences.append((" ".join(sentence_words), f"test_{i}.txt", i))

        return sentences

    @staticmethod
    def create_test_completer(num_sentences=1000):
        """create a completer with test data."""
        completer = SentenceCompleter()
        sentences = TestDataGenerator.generate_sentences(num_sentences)

        for sentence, filename, offset in sentences:
            completer.add_sentence(sentence, filename, offset)

        return completer


class TestStartupPerformance:
    """test application startup performance."""

    def test_cold_start_small_dataset(self, benchmark, tmp_path):
        """benchmark cold start with small dataset (100 sentences)."""
        # create test data directory
        data_dir = tmp_path / "data"
        data_dir.mkdir()

        # create test file
        test_file = data_dir / "test.txt"
        sentences = TestDataGenerator.generate_sentences(100)
        with open(test_file, 'w') as f:
            for sentence, _, _ in sentences:
                f.write(sentence + "\n")

        def setup_completer():
            parser = DataParser(folder_path=str(data_dir))
            completer = SentenceCompleter()
            for sentence, filename, offset in parser.get_lines():
                completer.add_sentence(sentence, filename, offset)
            return completer

        result = benchmark(setup_completer)
        assert result is not None
        assert result.index > 0

    def test_cold_start_medium_dataset(self, benchmark, tmp_path):
        """benchmark cold start with medium dataset (1000 sentences)."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()

        test_file = data_dir / "test.txt"
        sentences = TestDataGenerator.generate_sentences(1000)
        with open(test_file, 'w') as f:
            for sentence, _, _ in sentences:
                f.write(sentence + "\n")

        def setup_completer():
            parser = DataParser(folder_path=str(data_dir))
            completer = SentenceCompleter()
            for sentence, filename, offset in parser.get_lines():
                completer.add_sentence(sentence, filename, offset)
            return completer

        result = benchmark(setup_completer)
        assert result is not None

    def test_cached_start(self, benchmark, tmp_path):
        """benchmark cached start (pickle load)."""
        # pre-create and cache completer
        completer = TestDataGenerator.create_test_completer(1000)
        cache_file = tmp_path / "cache.pkl"

        cache_data = {'completer': completer, 'data_path': '/test'}
        with open(cache_file, 'wb') as f:
            pickle.dump(cache_data, f)

        def load_from_cache():
            with open(cache_file, 'rb') as f:
                data = pickle.load(f)
            return data['completer']

        result = benchmark(load_from_cache)
        assert result is not None
        assert result.index == 1000


class TestSuggestionPerformance:
    """test suggestion generation performance."""

    @pytest.fixture(scope="class")
    def small_completer(self):
        """small dataset completer (100 sentences)."""
        return TestDataGenerator.create_test_completer(100)

    @pytest.fixture(scope="class")
    def medium_completer(self):
        """medium dataset completer (1000 sentences)."""
        return TestDataGenerator.create_test_completer(1000)

    @pytest.fixture(scope="class")
    def large_completer(self):
        """large dataset completer (5000 sentences)."""
        return TestDataGenerator.create_test_completer(5000)

    # short word tests
    def test_short_word_small_dataset(self, benchmark, small_completer):
        """benchmark: short word on small dataset."""
        result = benchmark(small_completer.get_best_k_completions, "hello")
        assert isinstance(result, list)

    def test_short_word_medium_dataset(self, benchmark, medium_completer):
        """benchmark: short word on medium dataset."""
        result = benchmark(medium_completer.get_best_k_completions, "hello")
        assert isinstance(result, list)

    def test_short_word_large_dataset(self, benchmark, large_completer):
        """benchmark: short word on large dataset."""
        result = benchmark(large_completer.get_best_k_completions, "hello")
        assert isinstance(result, list)

    # long phrase tests
    def test_long_phrase_small_dataset(self, benchmark, small_completer):
        """benchmark: long phrase on small dataset."""
        result = benchmark(
            small_completer.get_best_k_completions,
            "hello world python programming"
        )
        assert isinstance(result, list)

    def test_long_phrase_medium_dataset(self, benchmark, medium_completer):
        """benchmark: long phrase on medium dataset."""
        result = benchmark(
            medium_completer.get_best_k_completions,
            "hello world python programming"
        )
        assert isinstance(result, list)

    def test_long_phrase_large_dataset(self, benchmark, large_completer):
        """benchmark: long phrase on large dataset."""
        result = benchmark(
            large_completer.get_best_k_completions,
            "hello world python programming"
        )
        assert isinstance(result, list)

    # two-word phrase tests
    def test_two_word_phrase_small_dataset(self, benchmark, small_completer):
        """benchmark: two-word phrase on small dataset."""
        result = benchmark(small_completer.get_best_k_completions, "machine learning")
        assert isinstance(result, list)

    def test_two_word_phrase_medium_dataset(self, benchmark, medium_completer):
        """benchmark: two-word phrase on medium dataset."""
        result = benchmark(medium_completer.get_best_k_completions, "machine learning")
        assert isinstance(result, list)

    def test_two_word_phrase_large_dataset(self, benchmark, large_completer):
        """benchmark: two-word phrase on large dataset."""
        result = benchmark(large_completer.get_best_k_completions, "machine learning")
        assert isinstance(result, list)

    # no match scenarios
    def test_no_match_small_dataset(self, benchmark, small_completer):
        """benchmark: no match on small dataset."""
        result = benchmark(small_completer.get_best_k_completions, "xyz")
        assert result == []

    def test_no_match_large_dataset(self, benchmark, large_completer):
        """benchmark: no match on large dataset."""
        result = benchmark(large_completer.get_best_k_completions, "xyz")
        assert result == []


class TestTreePerformance:
    """test tree data structure performance."""

    @pytest.fixture(scope="class")
    def small_tree(self):
        """small tree with 100 words."""
        tree = Tree()
        sentences = TestDataGenerator.generate_sentences(100)
        for i, (sentence, _, _) in enumerate(sentences):
            tree.insert(sentence, i)
        return tree

    @pytest.fixture(scope="class")
    def large_tree(self):
        """large tree with 5000 words."""
        tree = Tree()
        sentences = TestDataGenerator.generate_sentences(5000)
        for i, (sentence, _, _) in enumerate(sentences):
            tree.insert(sentence, i)
        return tree

    def test_tree_insertion_small(self, benchmark):
        """benchmark: tree insertion (100 sentences)."""
        sentences = TestDataGenerator.generate_sentences(100)

        def insert_all():
            tree = Tree()
            for i, (sentence, _, _) in enumerate(sentences):
                tree.insert(sentence, i)
            return tree

        result = benchmark(insert_all)
        assert result is not None

    def test_tree_insertion_large(self, benchmark):
        """benchmark: tree insertion (1000 sentences)."""
        sentences = TestDataGenerator.generate_sentences(1000)

        def insert_all():
            tree = Tree()
            for i, (sentence, _, _) in enumerate(sentences):
                tree.insert(sentence, i)
            return tree

        result = benchmark(insert_all)
        assert result is not None

    def test_tree_search_small(self, benchmark, small_tree):
        """benchmark: tree search on small tree."""
        result = benchmark(small_tree.search, "hello")
        assert isinstance(result, list)

    def test_tree_search_large(self, benchmark, large_tree):
        """benchmark: tree search on large tree."""
        result = benchmark(large_tree.search, "hello")
        assert isinstance(result, list)


class TestScoringPerformance:
    """test scoring algorithm performance."""

    def test_exact_match_scoring(self, benchmark):
        """benchmark: exact match scoring."""
        from bin.utils.Scorer import calculate_custom_score

        result = benchmark(calculate_custom_score, "hello", "hello")
        assert result > 0

    def test_fuzzy_match_scoring(self, benchmark):
        """benchmark: fuzzy match scoring."""
        from bin.utils.Scorer import calculate_custom_score

        result = benchmark(calculate_custom_score, "hello", "helo")
        assert isinstance(result, (int, float))

    def test_substring_validation(self, benchmark):
        """benchmark: substring validation."""
        from bin.utils.Scorer import is_valid_substring

        result = benchmark(is_valid_substring, "hello", "hello world")
        assert isinstance(result, bool)


class TestMemoryUsage:
    """test memory usage patterns (manual inspection)."""

    def test_completer_memory_small(self):
        """memory test: small dataset."""
        import sys
        completer = TestDataGenerator.create_test_completer(100)
        size = sys.getsizeof(completer)
        print(f"\nSmall completer (100 sentences): ~{size} bytes")
        assert completer.index == 100

    def test_completer_memory_large(self):
        """memory test: large dataset."""
        import sys
        completer = TestDataGenerator.create_test_completer(5000)
        size = sys.getsizeof(completer)
        print(f"\nLarge completer (5000 sentences): ~{size} bytes")
        assert completer.index == 5000


if __name__ == "__main__":
    print("Run with: pytest tests/performance_test.py -v --benchmark-only")
