import Levenshtein
from functools import lru_cache


def is_valid_substring(input_word: str, candidate_word: str) -> bool:
    """
    checks if input_word is a valid substring or near-match within candidate_word.
    handles boundary checking properly to avoid index errors.

    args:
        input_word: the word to search for
        candidate_word: the word to search within

    returns:
        true if input_word is found (with up to 1 edit distance) in candidate_word
    """
    if not input_word or not candidate_word:
        return False

    len_input = len(input_word)
    len_candidate = len(candidate_word)

    # can't be a substring if input is longer
    if len_input > len_candidate:
        return False

    for i in range(len_candidate - len_input + 1):
        substring = candidate_word[i:i + len_input]
        distance = Levenshtein.distance(input_word, substring)

        # exact match
        if distance == 0:
            return True

        # one edit distance - check if it's a valid word boundary match
        if distance == 1:
            # check if first character differs and rest matches
            if len(input_word) > 1 and input_word[0] != substring[0] and input_word[1:] == substring[1:]:
                # check word boundaries - safely
                at_start = (i == 0)
                at_end = (i + len_input >= len_candidate)

                # check if preceded by space (if not at start)
                before_ok = at_start or (i > 0 and candidate_word[i-1].isspace())

                # check if followed by space (if not at end)
                after_ok = at_end or (i + len_input < len_candidate and candidate_word[i + len_input].isspace())

                if before_ok and after_ok:
                    return True

    return False


@lru_cache(maxsize=10000)
def calculate_custom_score(input_word: str, word: str) -> int:
    """
    calculate a custom score for word matching with position-aware penalties.

    PERFORMANCE: this function is memoized with LRU cache (10000 entries) to avoid
    redundant Levenshtein distance calculations for repeated word pairs.

    the scoring system:
    - base score: len(input_word) * 2
    - penalties for edit operations (replace, insert, delete)
    - higher penalties for errors at the beginning of words
    - very low score for words with distance > 1 that aren't valid substrings

    args:
        input_word: the word typed by the user
        word: the candidate word to score

    returns:
        integer score (higher is better, can be negative)
    """
    if not input_word:
        return 0

    distance = Levenshtein.distance(input_word, word)
    operations = Levenshtein.editops(input_word, word)
    punishment = 0
    max_score = len(input_word) * 2

    # heavy penalty for words that are too different and not valid substrings
    if distance > 1 and not is_valid_substring(input_word, word):
        return max_score * (-10)

    # calculate position-aware penalties for each edit operation
    for operation in operations:
        op_type = operation[0]
        index = operation[1]

        # earlier mistakes are penalized more heavily (max penalty at index 0)
        position_factor = max(1, 5 - index)

        if op_type == 'replace':
            punishment += -1 * position_factor
        elif op_type == 'insert':
            punishment += -2 * position_factor
        elif op_type == 'delete':
            punishment += -2 * position_factor

    score = max_score + punishment
    return score
