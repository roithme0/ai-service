import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid

import validate
from git_selection import git, root_at


def fingerprint(root: Path) -> str:
    digest = hashlib.sha256()

    def add(data: bytes) -> None:
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)

    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"], capture_output=True
    )
    if head.returncode:
        symbolic = subprocess.run(
            ["git", "-C", str(root), "symbolic-ref", "-q", "HEAD"], capture_output=True
        )
        if (
            symbolic.returncode
            or subprocess.run(
                [
                    "git",
                    "-C",
                    str(root),
                    "show-ref",
                    "--verify",
                    "--quiet",
                    os.fsdecode(symbolic.stdout.strip()),
                ]
            ).returncode
            != 1
        ):
            raise ValueError(f"cannot resolve HEAD: {os.fsdecode(head.stderr)}")
        add(b"unborn:" + symbolic.stdout)
    else:
        add(head.stdout)
    add(git(root, "ls-files", "--stage", "-z"))
    add(git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all"))
    paths = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    for raw in sorted(set(paths.split(b"\0")) - {b""}):
        add(raw)
        path = root / os.fsdecode(raw)
        parts = path.relative_to(root).parts
        if any((root.joinpath(*parts[:i])).is_symlink() for i in range(1, len(parts))):
            add(b"symlink-parent")
        elif path.is_symlink():
            add(b"symlink")
            add(os.fsencode(os.readlink(path)))
        elif path.is_file():
            add(b"file")
            contents = hashlib.sha256()
            with path.open("rb") as file:
                for chunk in iter(lambda: file.read(65536), b""):
                    contents.update(chunk)
            add(contents.digest())
        else:
            add(b"missing-or-nonfile")
    return digest.hexdigest()


def write_state(path: Path, state: dict[str, object]) -> None:
    temporary: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            temporary = file.name
            json.dump(state, file)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            Path(temporary).unlink(missing_ok=True)


def claim(path: Path) -> dict:
    claimed = path.with_name(path.name + "." + uuid.uuid4().hex)
    os.rename(path, claimed)
    try:
        state = json.loads(claimed.read_text(encoding="utf-8"))
    finally:
        claimed.unlink(missing_ok=True)
    if not isinstance(state, dict):
        raise ValueError("invalid hook state")
    return state


def read_payload() -> dict:
    payload = json.load(sys.stdin)
    required = ("cwd", "session_id", "turn_id", "hook_event_name")
    if not isinstance(payload, dict) or not all(
        isinstance(payload.get(key), str) and payload[key] for key in required
    ):
        raise ValueError("invalid hook payload")
    event = payload["hook_event_name"]
    if event not in ("UserPromptSubmit", "Stop"):
        raise ValueError("unsupported hook event")
    if event == "Stop" and not isinstance(payload.get("stop_hook_active"), bool):
        raise ValueError("Stop requires boolean stop_hook_active")
    return payload


def state_paths(root: Path, payload: dict) -> tuple[Path, Path]:
    key = hashlib.sha256(
        json.dumps([payload["session_id"], payload["turn_id"]]).encode()
    ).hexdigest()
    metadata = os.fsdecode(
        git(root, "rev-parse", "--git-path", "validation/codex").removesuffix(b"\n")
    )
    directory = Path(metadata)
    if not directory.is_absolute():
        directory = root / directory
    directory.mkdir(parents=True, exist_ok=True)
    return directory / (key + ".baseline.json"), directory / (key + ".pending.json")


def stop_groups(
    root: Path,
    baseline_path: Path,
    pending_path: Path,
    active: bool,
    configured_groups: list[str] | None,
) -> tuple[list[str] | None, bool]:
    retry = False
    if active:
        try:
            state = claim(pending_path)
            retry = True
        except FileNotFoundError:
            state = claim(baseline_path)
    else:
        state = claim(baseline_path)

    if retry:
        groups = state.get("groups")
        if (
            set(state) != {"groups"}
            or not isinstance(groups, list)
            or not groups
            or not all(isinstance(group, str) and group for group in groups)
        ):
            raise ValueError("invalid pending retry state")
        return groups, True

    baseline = state.get("baseline")
    if (
        set(state) != {"baseline"}
        or not isinstance(baseline, str)
        or len(baseline) != 64
        or any(char not in "0123456789abcdef" for char in baseline)
    ):
        raise ValueError("invalid baseline state")
    if baseline == fingerprint(root):
        return None, False
    if not configured_groups:
        raise ValueError("Stop requires --groups")
    return configured_groups, False


def handle_stop(
    root: Path,
    baseline_path: Path,
    pending_path: Path,
    active: bool,
    configured_groups: list[str] | None,
) -> None:
    groups, retry = stop_groups(
        root, baseline_path, pending_path, active, configured_groups
    )
    if groups is None:
        print("{}")
        return
    commands = validate.select(validate.load(root), groups)
    success, diagnostic = validate.run(root, commands, "changed", capture=True)
    if success:
        print("{}")
    elif retry or active:
        print(
            json.dumps(
                {
                    "systemMessage": f"Validation incomplete: {diagnostic}. Report incomplete validation."
                }
            )
        )
    else:
        write_state(pending_path, {"groups": groups})
        print(
            json.dumps(
                {
                    "decision": "block",
                    "reason": f"Validation failed: {diagnostic}. Fix and retry; report incomplete validation if retry fails.",
                }
            )
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--groups", nargs="+")
    args = parser.parse_args()
    try:
        payload = read_payload()
        root = root_at(Path(payload["cwd"]))
        baseline_path, pending_path = state_paths(root, payload)
        if payload["hook_event_name"] == "UserPromptSubmit":
            write_state(baseline_path, {"baseline": fingerprint(root)})
            print("{}")
            return
        handle_stop(
            root, baseline_path, pending_path, payload["stop_hook_active"], args.groups
        )
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.SubprocessError,
    ) as exc:
        print(
            json.dumps(
                {
                    "systemMessage": f"Validation could not be evaluated: {exc}. Report incomplete validation."
                }
            )
        )


if __name__ == "__main__":
    main()
