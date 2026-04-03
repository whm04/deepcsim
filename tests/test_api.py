import io
from fastapi.testclient import TestClient

from deepcsim.api.server import app
from conftest import SIMPLE_ADD, RENAMED_ADD, write_file

client = TestClient(app)


def py_file(content: str, name: str = "file.py"):
    return (name, io.BytesIO(content.encode()), "text/x-python")


class TestAnalyzeEndpoint:

    def test_valid_upload_returns_200_with_comparisons(self):
        r = client.post(
            "/api/analyze",
            files={"file1": py_file(SIMPLE_ADD, "a.py"),
                   "file2": py_file(RENAMED_ADD, "b.py")},
        )
        assert r.status_code == 200
        assert "comparisons" in r.json()

    def test_identical_files_avg_similarity_is_100(self):
        r = client.post(
            "/api/analyze",
            files={"file1": py_file(SIMPLE_ADD, "a.py"),
                   "file2": py_file(SIMPLE_ADD, "b.py")},
        )
        assert r.json()["avg_similarity"] == 100.0


class TestScanProjectEndpoint:

    def test_nonexistent_directory_returns_400(self):
        r = client.post(
            "/scan-project",
            json={"directory": "/nonexistent/xyz", "threshold": 80.0},
        )
        assert r.status_code == 400

    def test_identical_files_detected(self, tmp_dir):
        write_file(tmp_dir, "a.py", SIMPLE_ADD)
        write_file(tmp_dir, "b.py", SIMPLE_ADD)
        r = client.post(
            "/scan-project",
            json={"directory": tmp_dir, "threshold": 80.0},
        )
        assert r.json()["count"] == 1


class TestFilesEndpoint:

    def test_root_listing_returns_200(self):
        assert client.get("/api/files/").status_code == 200
