import textwrap

import pytest
from deepcsim import CodeAnalyzer
from conftest import (
    SIMPLE_ADD,
    RENAMED_ADD,
    COMPLEX_FUNC,
    MULTIPLE_FUNCTIONS,
    ASYNC_FUNC,
    SYNTAX_ERROR_SOURCE,
)


class TestFunctionDiscovery:
    """Verify that CodeAnalyzer finds the right functions in a module."""

    def test_single_function_found(self):
        ca = CodeAnalyzer(SIMPLE_ADD, "test.py")
        ca.analyze()
        assert "add" in ca.functions

    def test_multiple_functions_all_found(self):
        ca = CodeAnalyzer(MULTIPLE_FUNCTIONS, "test.py")
        ca.analyze()
        assert set(ca.functions.keys()) == {"alpha", "beta"}

    def test_async_function_found(self):
        ca = CodeAnalyzer(ASYNC_FUNC, "test.py")
        ca.analyze()
        assert "fetch" in ca.functions

    def test_module_with_no_functions(self):
        ca = CodeAnalyzer("x = 1\n", "module.py")
        ca.analyze()
        assert ca.functions == {}


class TestMetricExtraction:

    def test_num_args_correct(self):
        ca = CodeAnalyzer(SIMPLE_ADD, "test.py")
        ca.analyze()
        assert ca.functions["add"].num_args == 2

    def test_same_source_same_hash(self):
        ca1 = CodeAnalyzer(SIMPLE_ADD, "a.py")
        ca2 = CodeAnalyzer(SIMPLE_ADD, "b.py")
        ca1.analyze()
        ca2.analyze()
        assert ca1.functions["add"].ast_hash == ca2.functions["add"].ast_hash

    def test_renamed_variables_do_not_change_hash(self):
        # AST normalisation strips variable names, so renames must not alter the hash
        ca1 = CodeAnalyzer(SIMPLE_ADD, "a.py")
        ca2 = CodeAnalyzer(RENAMED_ADD, "b.py")
        ca1.analyze()
        ca2.analyze()
        assert ca1.functions["add"].ast_hash == ca2.functions["sum_values"].ast_hash

    def test_different_sources_different_hash(self):
        ca1 = CodeAnalyzer(SIMPLE_ADD, "a.py")
        ca2 = CodeAnalyzer(COMPLEX_FUNC, "b.py")
        ca1.analyze()
        ca2.analyze()
        assert ca1.functions["add"].ast_hash != ca2.functions["process"].ast_hash

    def test_cyclomatic_complexity_with_branch(self):
        src = textwrap.dedent("""\
            def f(x):
                if x > 0:
                    return x
                return -x
        """)
        ca = CodeAnalyzer(src, "f.py")
        ca.analyze()
        assert ca.functions["f"].cyclomatic_complexity >= 2


class TestErrorHandling:
    """Bad input should fail fast with a clear exception."""

    def test_syntax_error_raises_value_error(self):
        ca = CodeAnalyzer(SYNTAX_ERROR_SOURCE, "bad.py")
        with pytest.raises(ValueError, match="Syntax error"):
            ca.analyze()
