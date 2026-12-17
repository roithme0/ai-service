"""Git worktree discovery and file selection shared by validation entry points."""

import os
from pathlib import Path
import subprocess


def git(root: Path, *args: str) -> bytes:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
    except OSError as exc:
        raise ValueError(f"cannot start Git: {exc}") from exc
    if result.returncode:
        diagnostic = result.stderr.decode(errors="replace").strip()
        raise ValueError(
            f"git {' '.join(args)} failed: {diagnostic or f'exit {result.returncode}'}"
        )
    return result.stdout


def root_at(path: Path) -> Path:
    return Path(
        os.fsdecode(git(path, "rev-parse", "--show-toplevel").removesuffix(b"\n"))
    ).resolve()


def files(root: Path, scope: str) -> list[str]:
    if git(root, "ls-files", "-u", "-z"):
        raise ValueError("unresolved index conflicts")
    if scope == "tracked":
        raw = git(root, "ls-files", "-z")
    else:
        raw = (
            git(root, "diff", "--name-only", "--diff-filter=ACMR", "-z")
            + git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
            + git(root, "ls-files", "--others", "--exclude-standard", "-z")
        )
    index = git(root, "ls-files", "--stage", "-z")
    gitlinks = {
        os.fsdecode(record.split(b"\t", 1)[1])
        for record in index.split(b"\0")
        if record.startswith(b"160000 ")
    }
    result = []
    for item in set(raw.split(b"\0")) - {b""}:
        path = os.fsdecode(item)
        parts = Path(path).parts
        if path in gitlinks or any(
            root.joinpath(*parts[:i]).is_symlink() for i in range(1, len(parts) + 1)
        ):
            continue
        if (root / path).is_file():
            result.append(path.replace(os.sep, "/"))
    return sorted(result)
