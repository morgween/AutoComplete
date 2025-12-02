"""Test to profile long sentence performance and identify bottlenecks."""

import sys
import os
import time
import cProfile
import pstats
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bin.Completer import SentenceCompleter


def create_large_completer():
    """create a completer with realistic data."""
    completer = SentenceCompleter()

    # add 2000 sentences with varied lengths
    sentences = [
        "hello world",
        "hello there friend",
        "machine learning algorithm",
        "artificial intelligence neural network",
        "python programming language development",
        "computer science data structure algorithm",
        "software engineering best practices testing",
        "deep learning neural network architecture optimization",
        "natural language processing text analysis sentiment",
        "database query optimization performance tuning indexing",
    ]

    for i in range(2000):
        sentence = sentences[i % len(sentences)]
        completer.add_sentence(f"{sentence} {i}", f"test_{i}.txt", i)

    return completer


def test_long_sentence_performance():
    """test and profile long sentence queries."""
    completer = create_large_completer()

    test_cases = [
        ("hello", "1 word"),
        ("hello world", "2 words"),
        ("machine learning algorithm", "3 words"),
        ("artificial intelligence neural network", "4 words"),
        ("python programming language development testing", "5 words"),
        ("computer science data structure algorithm optimization", "6 words"),
        ("deep learning neural network architecture optimization performance", "7 words"),
    ]

    print("\n" + "="*80)
    print("LONG SENTENCE PERFORMANCE TEST")
    print("="*80)

    for query, description in test_cases:
        # warm up cache
        completer.get_best_k_completions(query)

        # first call (uncached)
        completer._query_cache.clear()
        start = time.perf_counter()
        results = completer.get_best_k_completions(query)
        first_call = (time.perf_counter() - start) * 1000

        # second call (cached)
        start = time.perf_counter()
        results_cached = completer.get_best_k_completions(query)
        cached_call = (time.perf_counter() - start) * 1000

        print(f"\n{description}:")
        print(f"  Query: '{query}'")
        print(f"  First call:  {first_call:>8.4f} ms")
        print(f"  Cached call: {cached_call:>8.4f} ms")
        print(f"  Results: {len(results)}")

    print("\n" + "="*80)
    print("\nProfiling 7-word query...")
    print("="*80)

    # clear cache and profile
    completer._query_cache.clear()

    profiler = cProfile.Profile()
    profiler.enable()

    # run the slow query 10 times
    for _ in range(10):
        completer._query_cache.clear()
        completer.get_best_k_completions("deep learning neural network architecture optimization performance")

    profiler.disable()

    # print stats
    s = StringIO()
    stats = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
    stats.print_stats(20)

    print(s.getvalue())


if __name__ == "__main__":
    test_long_sentence_performance()
