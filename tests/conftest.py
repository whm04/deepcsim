import os
import sys
import shutil
import tempfile
import textwrap

import pytest


sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../src")))


SIMPLE_ADD = textwrap.dedent("""\
    def add(a, b):
        return a + b
""")

RENAMED_ADD = textwrap.dedent("""\
    def sum_values(x, y):
        return x + y
""")

COMPLEX_FUNC = textwrap.dedent("""\
    def process(data, limit):
        result = []
        for item in data:
            if item > limit:
                result.append(item)
            elif item == limit:
                result.append(item * 2)
        return result
""")

COMPLETELY_DIFFERENT = textwrap.dedent("""\
    def greet(name):
        print(f"Hello, {name}!")
""")

MULTIPLE_FUNCTIONS = textwrap.dedent("""\
    def alpha(x):
        return x + 1

    def beta(x, y):
        return x * y
""")

ASYNC_FUNC = textwrap.dedent("""\
    async def fetch(url):
        pass
""")

SYNTAX_ERROR_SOURCE = "def broken(:\n  pass"


@pytest.fixture
def tmp_dir():
    """Isolated temporary directory, cleaned up after each test."""
    d = tempfile.mkdtemp()
    yield d
    shutil.rmtree(d, ignore_errors=True)


def write_file(directory: str, filename: str, content: str) -> str:
    path = os.path.join(directory, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path
