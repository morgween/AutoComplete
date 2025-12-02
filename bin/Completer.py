from collections import defaultdict
from bin.utils.Scorer import calculate_custom_score
from bin.utils.Enum import AutoCompleteData
from bin.ds.Tree import Tree
from bin.utils.Logger import setup_logger, log_performance
from typing import List, Dict, Any
import time

logger = setup_logger(__name__)


class SentenceCompleter:
    """
    main autocomplete engine that provides sentence completions.

    uses a tree (trie) for word indexing and a dictionary for sentence storage.
    implements intersection + union search strategy for multi-word queries.

    attributes:
        tree: tree data structure for word indexing
        sentences: dictionary mapping indices to sentence metadata
        index: counter for assigning unique indices to sentences
    """

    def __init__(self) -> None:
        """initialize an empty sentence completer."""
        logger.info("Initializing SentenceCompleter")
        self.tree: Tree = Tree()
        self.sentences: Dict[int, Dict[str, Any]] = defaultdict(dict)
        self.index: int = 0
        self._query_cache: Dict[str, List[AutoCompleteData]] = {}
        self._cache_size: int = 1000  # Maximum cache entries
        logger.debug(
            f"SentenceCompleter initialized with cache size: {self._cache_size}")

    def add_sentence(self, sentence: str, filename: str, offset: int) -> None:
        """
        add a sentence to the autocomplete index.

        args:
            sentence: the sentence text to index
            filename: source filename for this sentence
            offset: line offset within the source file
        """
        self.sentences[self.index] = {
            'sentence': sentence,
            'offset': offset,
            'filename': filename
        }
        self.tree.insert(sentence, self.index)
        self.index += 1

        if self.index % 5000 == 0:
            logger.info(f"Indexed {self.index} sentences")
        logger.debug(
            f"Added sentence #{self.index}: '{sentence[:50]}...' from {filename}:{offset}")

    def get_best_k_completions(self, prefix: str) -> List[AutoCompleteData]:
        """
        get the best 5 sentence completions for a given prefix.

        PERFORMANCE OPTIMIZATIONS:
        - LRU cache for repeated queries (up to 1000 entries)
        - early termination if no matching words found
        - intersection + union strategy for multi-word queries

        uses intersection + union strategy:
        1. first prioritizes sentences containing ALL input words (intersection)
        2. then adds sentences containing ANY input word (union) for broader results
        3. verifies words appear in correct order
        4. scores each match and returns top 5

        args:
            prefix: the partial sentence typed by the user

        returns:
            list of up to 5 AutoCompleteData objects, sorted by score descending
        """
        start_time = time.time()
        logger.debug(f"Query started: '{prefix}'")

        # check cache first (PERFORMANCE OPTIMIZATION)
        cache_key = prefix.lower()
        if cache_key in self._query_cache:
            duration = time.time() - start_time
            logger.debug(
                f"Cache hit for query '{prefix}' ({duration*1000:.2f}ms)")
            return self._query_cache[cache_key]

        input_words = prefix.lower().split()
        if not input_words:
            logger.debug("Empty query, returning no results")
            return []

        logger.debug(f"Processing {len(input_words)} words: {input_words}")

        all_candidate_indices: List[set] = []

        # search tree for each word
        for word in input_words:
            search_results = self.tree.search(word)
            if not search_results:
                # cache negative results too
                logger.debug(
                    f"No results found for word '{word}', caching negative result")
                self._query_cache[cache_key] = []
                self._manage_cache_size()
                duration = time.time() - start_time
                log_performance(
                    logger, f"Query '{prefix}'", duration, "no matches")
                return []

            # extract all sentence indices that contain this word
            word_indices: set = set()
            for _, candidate_list in search_results:
                word_indices.update(candidate_list)
            all_candidate_indices.append(word_indices)
            logger.debug(
                f"Word '{word}' found in {len(word_indices)} sentences")

        # intersection: sentences containing ALL words (highest priority)
        intersection_indices = set.intersection(
            *all_candidate_indices) if all_candidate_indices else set()
        logger.debug(
            f"Intersection: {len(intersection_indices)} sentences contain all words")

        # PERFORMANCE OPTIMIZATION: process intersection first completely
        scored_sentences: List[AutoCompleteData] = []
        seen_indices: set = set()

        # process intersection candidates first
        for index in intersection_indices:
            sentence_data = self.sentences[index]
            words_in_sentence = sentence_data['sentence'].lower().split()

            # verify words appear in correct order (with early termination)
            if self._words_in_order(words_in_sentence, input_words):
                # calculate total score for all matched words
                total_score = sum(
                    calculate_custom_score(input_word, w)
                    for input_word, w in zip(input_words, words_in_sentence)
                )

                new_data_entry = AutoCompleteData(
                    completed_sentence=sentence_data['sentence'],
                    source_text=sentence_data['filename'],
                    offset=sentence_data['offset'],
                    score=total_score
                )
                scored_sentences.append(new_data_entry)
                seen_indices.add(index)

        # PERFORMANCE OPTIMIZATION: only process union if we need more results
        if len(scored_sentences) < 5:
            # union: sentences containing ANY word (for additional results)
            union_indices = set.union(
                *all_candidate_indices) if all_candidate_indices else set()
            logger.debug(
                f"Union: {len(union_indices)} total sentences contain any word")

            # CRITICAL OPTIMIZATION: limit union candidates to prevent excessive processing
            # only process top N candidates from union (excluding intersection)
            max_union_candidates = 100  # limit to 100 candidates for long queries
            union_only = [
                idx for idx in union_indices if idx not in intersection_indices]

            # limit candidates processed
            union_only = union_only[:max_union_candidates]
            logger.debug(
                f"Processing {len(union_only)} union-only candidates (limited from {len(union_indices) - len(intersection_indices)})")

            for index in union_only:
                # EARLY TERMINATION: stop if we already have enough good results
                if len(scored_sentences) >= 20:  # build pool of 20, return top 5
                    break

                if index in seen_indices:
                    continue

                sentence_data = self.sentences[index]
                words_in_sentence = sentence_data['sentence'].lower().split()

                # verify words appear in correct order (with early termination)
                if self._words_in_order(words_in_sentence, input_words):
                    # calculate total score for all matched words
                    total_score = sum(
                        calculate_custom_score(input_word, w)
                        for input_word, w in zip(input_words, words_in_sentence)
                    )

                    new_data_entry = AutoCompleteData(
                        completed_sentence=sentence_data['sentence'],
                        source_text=sentence_data['filename'],
                        offset=sentence_data['offset'],
                        score=total_score
                    )
                    scored_sentences.append(new_data_entry)
                    seen_indices.add(index)

        # sort by score (higher score is better) and get top 5
        scored_sentences.sort(key=lambda x: x.score, reverse=True)
        result = scored_sentences[:5]

        # cache the result (PERFORMANCE OPTIMIZATION)
        self._query_cache[cache_key] = result
        self._manage_cache_size()

        duration = time.time() - start_time
        log_performance(logger, f"Query '{prefix}'", duration,
                        f"{len(result)} results from {len(scored_sentences)} candidates")
        logger.info(
            f"Query '{prefix}' returned {len(result)} results in {duration*1000:.2f}ms")

        return result

    def _manage_cache_size(self) -> None:
        """
        manage cache size using simple LRU eviction.

        if cache exceeds size limit, remove oldest entries.
        """
        if len(self._query_cache) > self._cache_size:
            # remove oldest 20% of cache entries
            remove_count = self._cache_size // 5
            keys_to_remove = list(self._query_cache.keys())[:remove_count]
            for key in keys_to_remove:
                del self._query_cache[key]
            logger.debug(
                f"Cache eviction: removed {remove_count} entries, now at {len(self._query_cache)}/{self._cache_size}")


    def _words_in_order(self, words_in_sentence: List[str], input_words: List[str]) -> bool:
        """
        check if input words appear in the correct order within sentence words.

        args:
            words_in_sentence: list of words in the candidate sentence
            input_words: list of words from user input

        returns:
            true if all input words appear in order (with possible gaps) in the sentence
        """
        input_len = len(input_words)
        sentence_len = len(words_in_sentence)

        # early rejection: can't match if sentence is shorter
        if sentence_len < input_len:
            return False

        word_idx = 0

        for word in words_in_sentence:
            # check if this word matches the current input word (with fuzzy matching)
            if calculate_custom_score(input_words[word_idx], word) > 0:
                word_idx += 1

                # EARLY TERMINATION: stop as soon as all words found
                if word_idx == input_len:
                    return True
        return False 

