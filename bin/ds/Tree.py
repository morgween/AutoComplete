from bin.utils.Scorer import calculate_custom_score
from bin.utils.Logger import setup_logger
from dataclasses import dataclass, field
from typing import List, Tuple, Dict

# set up module logger
logger = setup_logger(__name__)


@dataclass
class TreeNode:
    """
    node in the character-level tree (trie) for word indexing.

    attributes:
        children: dictionary mapping characters to child TreeNodes
        indices: list of sentence indices that contain this word
        word: complete word if this node represents a word ending
    """
    children: Dict[str, 'TreeNode'] = field(default_factory=dict)
    indices: List[int] = field(default_factory=list)
    word: str = ""


class Tree:
    """
    character-level tree (trie) data structure for efficient word indexing and search.

    the tree stores sentences by indexing each word character by character.
    each node represents a character, and paths from root to nodes with word
    endings represent complete words. 
    nodes store indices of sentences containing those words, enabling fast lookups.

    attributes:
        root: the root TreeNode of the tree
    """

    def __init__(self) -> None:
        """initialize an empty tree with a root node."""
        self.root = TreeNode()
        self._word_count = 0
        logger.debug("Tree initialized")

    def insert(self, sentence: str, index: int) -> None:
        """
        insert a sentence into the tree by indexing all its words.

        args:
            sentence: the sentence to index
            index: unique identifier for this sentence
        """
        words = sentence.lower().split()
        for word in words:
            current = self.root
            for char in word:
                if char not in current.children:
                    current.children[char] = TreeNode()
                current = current.children[char]
            current.indices.append(index)
            current.word = word
            self._word_count += 1

        if self._word_count % 10000 == 0:
            logger.debug(f"Tree contains {self._word_count} word entries")

    def search(self, word: str) -> List[Tuple[int, List[int]]]:
        """
        search for a word in the tree and return scored matches.

        args:
            word: the word to search for (case-insensitive)

        returns:
            list of tuples (score, sentence_indices) sorted by score descending.
            higher scores indicate better matches.
        """
        word = word.lower()
        logger.debug(f"Tree search for word: '{word}'")
        results = self._search_recursive(self.root, word, "")
        # sort by score (higher scores first)
        results.sort(key=lambda x: x[0], reverse=True)
        logger.debug(f"Tree search found {len(results)} matching words for '{word}'")
        return results

    def _search_recursive(self, node: TreeNode, word: str, current_word: str, min_score: int = -20) -> List[Tuple[int, List[int]]]:
        """
        recursively search for a word in the tree starting from a given node.

        optimizations:
        - early termination when current_word exceeds target length
        - minimum score threshold to prune very low-scoring results
        - only score at word boundaries (when node.word is set)

        args:
            node: current node in the traversal
            word: target word to search for
            current_word: word built up so far in the traversal
            min_score: minimum score threshold for results (default: -20)

        returns:
            list of tuples containing (score, sentence_indices) for matching words
        """
        results: List[Tuple[int, List[int]]] = []

        # early termination: stop if we've gone too far
        if len(current_word) > len(word):
            return results

        # if this node represents a complete word, score it
        if node.word:
            score = calculate_custom_score(word, current_word)

            # only include results above minimum score threshold
            if score > min_score:
                results.append((score, node.indices))

        # continue searching if we haven't built the complete word yet
        if len(current_word) < len(word):
            next_char = word[len(current_word)]
            if next_char in node.children:
                results.extend(self._search_recursive(
                    node.children[next_char], word, current_word + next_char, min_score))

        return results
