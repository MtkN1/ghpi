"""Verify the generated index and write ghpi's GitHub Pages landing page."""

import os
from pathlib import Path


def finish_site(output_dir: Path, *, release_tag: str | None = None) -> None:
    page = output_dir / "simple/ghpi/index.html"
    if not page.is_file():
        raise ValueError("No published ghpi distributions found")
    if release_tag:
        version = release_tag.removeprefix("v")
        html = page.read_text(encoding="utf-8")
        for suffix in ("-py3-none-any.whl", ".tar.gz"):
            filename = f"ghpi-{version}{suffix}"
            if f">{filename}</a>" not in html:
                raise ValueError(f"Missing distribution in the index: {filename}")

    (output_dir / "index.html").write_text(
        '<!doctype html><title>ghpi</title><a href="simple/">Simple index</a>\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    finish_site(Path("site"), release_tag=os.environ.get("RELEASE_TAG"))
