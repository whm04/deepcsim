import os
import pytest
from deepcsim import scan_directory
from conftest import (
    SIMPLE_ADD,
    RENAMED_ADD,
    COMPLEX_FUNC,
    COMPLETELY_DIFFERENT,
    write_file,
)


class TestScanDirectoryErrors:
    """Input validation on the path argument."""

    def test_raises_for_nonexistent_directory(self):
        with pytest.raises(ValueError, match="does not exist"):
            scan_directory("/nonexistent/path/xyz_abc_123")


class TestScanDirectoryDetection:
    """Similarity detection and threshold filtering."""

    def test_identical_files_reason_label(self, tmp_dir):
        write_file(tmp_dir, "a.py", SIMPLE_ADD)
        write_file(tmp_dir, "b.py", SIMPLE_ADD)
        result = scan_directory(tmp_dir, threshold=100.0)
        assert result["count"] == 1
        assert result["results"][0]["reason"] == "Identical AST structure"

    def test_similar_files_above_threshold_included(self, tmp_dir):
        write_file(tmp_dir, "a.py", SIMPLE_ADD)
        write_file(tmp_dir, "b.py", RENAMED_ADD)
        assert scan_directory(tmp_dir, threshold=50.0)["count"] >= 1

    def test_dissimilar_files_excluded_at_high_threshold(self, tmp_dir):
        write_file(tmp_dir, "a.py", SIMPLE_ADD)
        write_file(tmp_dir, "b.py", COMPLEX_FUNC)
        assert scan_directory(tmp_dir, threshold=99.9)["count"] == 0

    def test_default_threshold_is_80(self, tmp_dir):
        write_file(tmp_dir, "a.py", SIMPLE_ADD)
        write_file(tmp_dir, "b.py", COMPLETELY_DIFFERENT)
        assert scan_directory(tmp_dir)["count"] == 0


class TestScanDirectoryResultSchema:
    """Output structure and value-range guarantees."""

    def test_result_item_has_all_required_keys(self, tmp_dir):
        write_file(tmp_dir, "a.py", SIMPLE_ADD)
        write_file(tmp_dir, "b.py", SIMPLE_ADD)
        item = scan_directory(tmp_dir, threshold=80.0)["results"][0]
        required = {"file1", "file2", "file1_functions", "file2_functions",
                    "comparisons", "avg_similarity", "high_similarity_count",
                    "similarity", "reason"}
        assert required.issubset(item.keys())


class TestScanDirectoryTraversal:
    """Ignored directories must never appear in results."""

    def test_venv_directory_ignored(self, tmp_dir):
        venv = os.path.join(tmp_dir, ".venv")
        os.makedirs(venv)
        write_file(venv, "hidden.py", SIMPLE_ADD)
        write_file(tmp_dir, "real.py", RENAMED_ADD)
        result = scan_directory(tmp_dir, threshold=0.0)
        paths = "".join(r["file1"] + r["file2"] for r in result["results"])
        assert ".venv" not in paths

    def test_pycache_directory_ignored(self, tmp_dir):
        cache = os.path.join(tmp_dir, "__pycache__")
        os.makedirs(cache)
        write_file(cache, "cached.py", SIMPLE_ADD)
        write_file(tmp_dir, "main.py", RENAMED_ADD)
        result = scan_directory(tmp_dir, threshold=0.0)
        paths = "".join(r["file1"] + r["file2"] for r in result["results"])
        assert "__pycache__" not in paths
