"""Tests for DataParser"""
from bin.utils.DP import DataParser
import pytest
import sys
import os
import tempfile
import shutil

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestDataParser:
    """test DataParser class"""

    def setup_method(self):
        """create temporary directory for test files"""
        self.test_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """clean up temporary directory"""
        shutil.rmtree(self.test_dir)

    def create_test_file(self, filename, content):
        """helper to create test files"""
        filepath = os.path.join(self.test_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return filepath

    def test_initialization_with_folder(self):
        # create test file
        self.create_test_file("test.txt", "Hello World\n")

        parser = DataParser(folder_path=self.test_dir)

        assert parser.lines is not None
        assert isinstance(parser.lines, list)

    def test_initialization_with_files_list(self):
        # create test files
        file1 = self.create_test_file("test1.txt", "Hello World\n")
        file2 = self.create_test_file("test2.txt", "Goodbye World\n")

        parser = DataParser(files_paths=[file1, file2])

        assert len(parser.lines) >= 2

    def test_initialization_no_params_raises_error(self):
        with pytest.raises(ValueError):
            DataParser()

    def test_load_single_file(self):
        self.create_test_file("test.txt", "Hello World\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        assert len(lines) > 0

    def test_load_multiple_files(self):
        self.create_test_file("test1.txt", "Hello World\n")
        self.create_test_file("test2.txt", "Goodbye World\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        assert len(lines) >= 2

    def test_only_loads_txt_files(self):
        self.create_test_file("test.txt", "Hello World\n")
        self.create_test_file("test.md", "Should be ignored\n")
        self.create_test_file("test.py", "Should be ignored\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        # should only load .txt files
        assert all(filename.endswith('.txt') for _, filename, _ in lines)

    def test_lowercase_conversion(self):
        self.create_test_file("test.txt", "HELLO WORLD\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        assert len(lines) > 0
        sentence, _, _ = lines[0]
        assert sentence == "hello world"

    def test_punctuation_removal(self):
        self.create_test_file("test.txt", "Hello, World!\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        assert len(lines) > 0
        sentence, _, _ = lines[0]
        # punctuation should be removed
        assert "," not in sentence
        assert "!" not in sentence
        assert sentence == "hello world"

    def test_whitespace_normalization(self):
        self.create_test_file("test.txt", "Hello    World   \n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        sentence, _, _ = lines[0]
        # multiple spaces should be normalized to single space
        assert sentence == "hello world"

    def test_empty_lines_skipped(self):
        self.create_test_file("test.txt", "Hello World\n\n\nGoodbye World\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        # empty lines should be skipped
        assert all(sentence.strip() for sentence, _, _ in lines)

    def test_offset_tracking(self):
        self.create_test_file("test.txt", "Line 1\nLine 2\nLine 3\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        # check offsets are sequential
        offsets = [offset for _, _, offset in lines]
        assert offsets == [0, 1, 2]

    def test_filename_tracking(self):
        file1 = self.create_test_file("test1.txt", "Hello\n")
        file2 = self.create_test_file("test2.txt", "Goodbye\n")

        parser = DataParser(files_paths=[file1, file2])
        lines = parser.get_lines()

        filenames = [filename for _, filename, _ in lines]
        assert "test1.txt" in filenames
        assert "test2.txt" in filenames

    def test_get_lines_returns_list_of_tuples(self):
        self.create_test_file("test.txt", "Hello World\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        assert isinstance(lines, list)
        assert all(isinstance(line, tuple) for line in lines)
        assert all(len(line) == 3 for line in lines)

    def test_empty_folder(self):
        # empty folder should result in empty lines
        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        assert lines == []

    def test_nested_directories(self):
        # create nested structure
        nested_dir = os.path.join(self.test_dir, "subdir")
        os.makedirs(nested_dir)

        with open(os.path.join(nested_dir, "test.txt"), 'w') as f:
            f.write("Nested file\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        # should find files in subdirectories
        assert len(lines) > 0

    def test_unicode_content(self):
        # test with unicode characters
        self.create_test_file("test.txt", "Hello 世界 🌍\n")

        parser = DataParser(folder_path=self.test_dir)
        lines = parser.get_lines()

        assert len(lines) > 0
        sentence, _, _ = lines[0]
        # should handle unicode (though may be modified by cleaning)
        assert isinstance(sentence, str)
