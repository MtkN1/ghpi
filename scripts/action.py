"""Build the index in the caller's workspace using the action's copy of ghpi."""

import os
from collections.abc import Mapping
from pathlib import Path

import httpx2

import ghpi


def run(env: Mapping[str, str], *, client: httpx2.Client | None = None) -> None:
    workspace = Path(env["GITHUB_WORKSPACE"]).resolve()
    output = workspace / env["GHPI_OUTPUT_DIR"]
    if workspace not in output.resolve().parents:
        raise ValueError("output-dir must be a directory inside the workspace")
    ghpi.build(
        env["GHPI_REPOSITORY"],
        output_dir=output,
        token=env["GHPI_TOKEN"],
        client=client,
    )


if __name__ == "__main__":
    run(os.environ)
