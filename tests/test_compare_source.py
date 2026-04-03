import pytest
from deepcsim import compare_source
from conftest import (
    SIMPLE_ADD,
    RENAMED_ADD,
    COMPLETELY_DIFFERENT,
    MULTIPLE_FUNCTIONS,
    SYNTAX_ERROR_SOURCE,
)


class TestCompareSourceContract:
    """Tests that verify the shape and types of the return value."""

    def test_top_level_keys_present(self):
        report = compare_source(SIMPLE_ADD, RENAMED_ADD)
        assert "count" in report and "results" in report

    def test_result_item_required_keys(self):
        report = compare_source(SIMPLE_ADD, RENAMED_ADD)
        item = report["results"][0]
        required = {
            "file1", "file2",
            "file1_functions", "file2_functions",
            "comparisons", "avg_similarity",
            "high_similarity_count", "similarity", "reason",
        }
        assert required.issubset(item.keys())

    def test_comparison_item_has_function_name_keys(self):
        report = compare_source(SIMPLE_ADD, RENAMED_ADD)
        cmp = report["results"][0]["comparisons"][0]
        assert "func1_name" in cmp and "func2_name" in cmp

    def test_comparison_item_similarity_is_dict_with_composite(self):
        report = compare_source(SIMPLE_ADD, RENAMED_ADD)
        sim = report["results"][0]["comparisons"][0]["similarity"]
        assert isinstance(sim, dict) and "composite" in sim

    def test_comparisons_sorted_descending_by_composite(self):
        report = compare_source(MULTIPLE_FUNCTIONS, MULTIPLE_FUNCTIONS)
        scores = [c["similarity"]["composite"]
                  for c in report["results"][0]["comparisons"]]
        assert scores == sorted(scores, reverse=True)

    def test_function_counts_in_result(self):
        report = compare_source(MULTIPLE_FUNCTIONS, SIMPLE_ADD)
        item = report["results"][0]
        assert item["file1_functions"] == 2
        assert item["file2_functions"] == 1

    def test_custom_filenames_reflected_in_result(self):
        report = compare_source(SIMPLE_ADD, RENAMED_ADD,
                                filename1="a.py", filename2="b.py")
        assert report["results"][0]["file1"] == "a.py"
        assert report["results"][0]["file2"] == "b.py"


class TestCompareSourceSimilarity:
    """Tests that verify similarity values for known input pairs."""

    def test_identical_source_similarity_is_100(self):
        report = compare_source(SIMPLE_ADD, SIMPLE_ADD)
        assert report["results"][0]["similarity"] == 100.0

    def test_renamed_variables_still_detected_as_similar(self):
        report = compare_source(SIMPLE_ADD, RENAMED_ADD)
        assert report["count"] == 1

    def test_renamed_functions_have_positive_similarity_score(self):
        report = compare_source(SIMPLE_ADD, RENAMED_ADD)
        assert report["results"][0]["similarity"] > 0


class TestCompareSourceEdgeCases:
    """Empty inputs, threshold edge cases, and broken source code."""

    def test_no_functions_in_source1_returns_empty(self):
        assert compare_source("x = 1\n", SIMPLE_ADD) == {
            "count": 0, "results": []}

    def test_no_functions_in_source2_returns_empty(self):
        assert compare_source(SIMPLE_ADD, "y = 2\n") == {
            "count": 0, "results": []}

    def test_threshold_zero_always_returns_result(self):
        report = compare_source(
            SIMPLE_ADD, COMPLETELY_DIFFERENT, threshold=0.0)
        assert report["count"] == 1

    def test_syntax_error_in_source1_raises_value_error(self):
        with pytest.raises(ValueError):
            compare_source(SYNTAX_ERROR_SOURCE, SIMPLE_ADD)

    def test_syntax_error_in_source2_raises_value_error(self):
        with pytest.raises(ValueError):
            compare_source(SIMPLE_ADD, SYNTAX_ERROR_SOURCE)
