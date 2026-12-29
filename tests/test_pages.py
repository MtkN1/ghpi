from pathlib import Path

import httpx2
import pytest

from scripts.action import run
from scripts.pages import finish_site
from tests.fakes import FakeGitHub, asset

WHEEL = "ghpi-1.0-py3-none-any.whl"
SDIST = "ghpi-1.0.tar.gz"


def releases(*filenames: str) -> FakeGitHub:
    release = {"draft": False, "assets": [asset(name) for name in filenames]}
    url = "https://api.github.com/repos/owner/repo/releases?per_page=100"
    return FakeGitHub({url: httpx2.Response(200, json=[release])})


def build_index(workspace: Path, github: FakeGitHub, output: str = "site/simple"):
    env = {
        "GITHUB_WORKSPACE": str(workspace),
        "GHPI_REPOSITORY": "owner/repo",
        "GHPI_OUTPUT_DIR": output,
        "GHPI_TOKEN": "test",
    }
    with httpx2.Client(transport=github) as client:
        run(env, client=client)


def test_action_custom_directory(tmp_path: Path):
    github = releases("other-1.0.tar.gz")
    build_index(tmp_path, github, "test site/packages")
    assert github.requests[0].headers["Authorization"] == "Bearer test"
    page = tmp_path / "test site/packages/other/index.html"
    assert "other-1.0.tar.gz" in page.read_text()
    assert not (tmp_path / "index.html").exists()


@pytest.mark.parametrize("output", ["", ".", "../outside", "link/subdir"])
def test_reject_unsafe_output(tmp_path: Path, output: str):
    (tmp_path / "link").symlink_to(tmp_path.parent, target_is_directory=True)
    with pytest.raises(ValueError, match="inside the workspace"):
        build_index(tmp_path, releases(), output)


def test_build_site_for_release(tmp_path: Path):
    github = releases(WHEEL, SDIST)
    build_index(tmp_path, github)
    finish_site(tmp_path / "site", release_tag="v1.0")

    assert github.requests[0].headers["Authorization"] == "Bearer test"
    assert 'href="simple/"' in (tmp_path / "site/index.html").read_text()
    assert 'href="ghpi/"' in (tmp_path / "site/simple/index.html").read_text()


def test_manual_rebuild_without_a_tag(tmp_path: Path):
    build_index(tmp_path, releases(WHEEL))
    finish_site(tmp_path / "site", release_tag="")
    assert WHEEL in (tmp_path / "site/simple/ghpi/index.html").read_text()


@pytest.mark.parametrize(("present", "missing"), [(WHEEL, SDIST), (SDIST, WHEEL)])
def test_reject_incomplete_release(tmp_path: Path, present: str, missing: str):
    github = releases(present, "ghpi-0.9.tar.gz")
    build_index(tmp_path, github)
    with pytest.raises(ValueError) as exc:
        finish_site(tmp_path / "site", release_tag="v1.0")
    assert missing in str(exc.value)


def test_reject_empty_index(tmp_path: Path):
    build_index(tmp_path, releases())
    with pytest.raises(ValueError, match="No published ghpi distributions"):
        finish_site(tmp_path / "site")
