import os
import logging
from string import punctuation
from typing import List, Tuple, Optional


class DataParser:
    """
    parses data from folder with files or from a list of files.
    handles errors gracefully and provides detailed logging.
    """

    def __init__(self, folder_path: Optional[str] = None, files_paths: Optional[List[str]] = None):
        """
        initialize DataParser with either a folder path or list of file paths.

        args:
            folder_path: path to folder containing .txt files
            files_paths: list of paths to specific files

        raises:
            ValueError: if neither folder_path nor files_paths is provided
            FileNotFoundError: if folder_path doesn't exist
        """
        sentences = []

        if folder_path is not None:
            # validate folder exists
            if not os.path.exists(folder_path):
                raise FileNotFoundError(f"Folder path does not exist: {folder_path}")
            if not os.path.isdir(folder_path):
                raise ValueError(f"Path is not a directory: {folder_path}")

            sentences += self.load_files_from_folder(folder_path)
        else:
            if files_paths is None:
                raise ValueError(
                    'You must provide a folder path or a list of file paths')

            # validate all files exist
            for file_path in files_paths:
                if not os.path.exists(file_path):
                    logging.warning(f"File does not exist, skipping: {file_path}")
                    continue
                sentences += self.__load_file(file_path)

        self.lines = self.__lowercase_and_remove_punctuation(sentences)

        if not self.lines:
            logging.warning("No valid sentences were loaded. Check your data files.")

    def load_files_from_folder(self, folder_path: str) -> List[Tuple[str, str, int]]:
        """
        load all .txt files from folder and subdirectories.

        args:
            folder_path: path to folder to search

        returns:
            list of tuples (sentence, filename, offset)
        """
        sentences = []
        file_count = 0

        try:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    if file.endswith('.txt'):
                        file_path = os.path.join(root, file)
                        try:
                            file_sentences = self.__load_file(file_path)
                            sentences += file_sentences
                            file_count += 1
                            logging.info(f"Loaded {len(file_sentences)} sentences from {file}")
                        except Exception as e:
                            logging.warning(f"Failed to load file {file_path}: {e}")
                            continue
        except Exception as e:
            logging.error(f"Error walking directory {folder_path}: {e}")
            raise

        logging.info(f"Loaded {file_count} files with {len(sentences)} total sentences")
        return sentences

    def get_lines(self) -> List[Tuple[str, str, int]]:
        """
        get parsed data.

        returns:
            list of tuples (cleaned_sentence, filename, offset)
        """
        return self.lines

    def __load_file(self, file_path: str) -> List[Tuple[str, str, int]]:
        """
        load a single file and extract sentences.

        args:
            file_path: path to file to load

        returns:
            list of tuples (sentence, filename, offset)

        raises:
            IOError: if file cannot be read
            unicodeDecodeError: if file encoding is not UTF-8
        """
        lines = []
        offset = 0

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                for line in file:
                    line = line.strip()
                    if line:
                        lines.append((
                            line,
                            os.path.basename(file_path),
                            offset
                        ))
                    offset += 1
        except UnicodeDecodeError as e:
            logging.error(f"Encoding error in {file_path}: {e}")
            # try with a different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    logging.info(f"Retrying {file_path} with latin-1 encoding")
                    offset = 0
                    for line in file:
                        line = line.strip()
                        if line:
                            lines.append((
                                line,
                                os.path.basename(file_path),
                                offset
                            ))
                        offset += 1
            except Exception as e2:
                logging.error(f"Failed to read {file_path} with fallback encoding: {e2}")
                raise IOError(f"Cannot read file {file_path}") from e2
        except IOError as e:
            logging.error(f"IO error reading {file_path}: {e}")
            raise
        except Exception as e:
            logging.error(f"Unexpected error reading {file_path}: {e}")
            raise

        return lines

    def __lowercase_and_remove_punctuation(self, sentences: List[Tuple[str, str, int]]) -> List[Tuple[str, str, int]]:
        """
        normalize sentences by lowercasing, removing punctuation, and normalizing whitespace.

        args:
            sentences: list of tuples (sentence, filename, offset)

        returns:
            list of tuples (cleaned_sentence, filename, offset)
        """
        cleaned_sentences = []
        translator = str.maketrans('', '', punctuation)

        for sentence, filename, offset in sentences:
            try:
                lowercase_sentence = sentence.lower()
                cleaned_sentence = lowercase_sentence.translate(translator)
                # normalize multiple spaces to single space
                cleaned_sentence = ' '.join(cleaned_sentence.split())

                if cleaned_sentence:  # only add non-empty sentences
                    cleaned_sentences.append((
                        cleaned_sentence,
                        filename,
                        offset
                    ))
            except Exception as e:
                logging.warning(f"Error cleaning sentence from {filename}:{offset}: {e}")
                continue

        return cleaned_sentences
