from dataclasses import dataclass


@dataclass
class AutoCompleteData:
    """
    data class representing a single autocomplete suggestion.

    attributes:
        completed_sentence: the full suggested sentence
        source_text: source filename where this sentence was found
        offset: line number in the source file
        score: match quality score (higher is better)
    """
    completed_sentence: str
    source_text: str
    offset: int
    score: int

    def __str__(self) -> str:
        """return formatted string representation of the autocomplete suggestion."""
        return f'{self.completed_sentence} ({self.source_text} {self.offset}) scored : {self.score}'
