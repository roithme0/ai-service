import argparse
import fnmatch
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
from typing import NotRequired, TypedDict, cast

from git_selection import files, root_at


class Command(TypedDict):
    name: str
    executable: str
    args: list[str]
    cwd: str
    include: NotRequired[list[str]]


Phases = dict[str, list[Command]]


PHASES = ("format", "lint", "contract", "backend", "frontend", "e2e")


def load(root: Path) -> Phases:
    with (root / "validation.toml").open("rb") as file:
        data = tomllib.load(file)
    if set(data) != {"phases"} or not isinstance(data["phases"], dict):
        raise ValueError("config must contain only a phases table")
    phases = data["phases"]
    if set(phases) - set(PHASES):
        raise ValueError("config contains no phases or unsupported phases")
    for phase, entries in phases.items():
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"{phase}: expected nonempty command array")
        names = set()
        for entry in entries:
            required = {"name", "executable", "args", "cwd"}
            if (
                not isinstance(entry, dict)
                or not required <= set(entry)
                or set(entry) - required - {"include"}
            ):
                raise ValueError(f"{phase}: invalid command keys")
            name = entry["name"]
            if (
                not isinstance(name, str)
                or not name
                or name in names
                or any(char.isspace() or char == ":" for char in name)
            ):
                raise ValueError(f"{phase}: invalid or duplicate name")
            names.add(name)
            executable, args, cwd = entry["executable"], entry["args"], entry["cwd"]
            if not isinstance(executable, str) or not executable or "\0" in executable:
                raise ValueError(f"{phase}:{name}: invalid executable")
            if not isinstance(args, list) or not all(
                isinstance(arg, str) and "\0" not in arg for arg in args
            ):
                raise ValueError(f"{phase}:{name}: invalid args")
            if not isinstance(cwd, str) or not cwd or "\0" in cwd or Path(cwd).anchor:
                raise ValueError(f"{phase}:{name}: invalid cwd")
            directory = (root / cwd).resolve()
            if not directory.is_relative_to(root.resolve()) or not directory.is_dir():
                raise ValueError(f"{phase}:{name}: invalid cwd")
            if "include" in entry:
                include = entry["include"]
                if (
                    phase not in ("format", "lint")
                    or not isinstance(include, list)
                    or not include
                    or not all(
                        isinstance(pattern, str) and pattern for pattern in include
                    )
                ):
                    raise ValueError(f"{phase}:{name}: invalid include")
    return cast(Phases, phases)


def select(phases: Phases, selectors: list[str]) -> list[tuple[str, Command]]:
    chosen = set()
    for selector in selectors:
        phase, sep, name = selector.partition(":")
        if phase not in phases or (
            sep and not any(e["name"] == name for e in phases[phase])
        ):
            raise ValueError(f"unknown selector: {selector}")
        chosen.update(
            (phase, e["name"]) for e in phases[phase] if not sep or e["name"] == name
        )
    return [
        (phase, e)
        for phase in PHASES
        for e in phases.get(phase, [])
        if (phase, e["name"]) in chosen
    ]


def matches(path: str, pattern: str) -> bool:
    parts, patterns = path.split("/"), pattern.split("/")
    previous = [True] + [False] * len(parts)
    for segment in patterns:
        current = [False] * (len(parts) + 1)
        if segment == "**":
            current[0] = previous[0]
            for i in range(1, len(current)):
                current[i] = previous[i] or current[i - 1]
        else:
            expression = segment.replace("[", "[[]")
            for i, part in enumerate(parts, 1):
                current[i] = previous[i - 1] and fnmatch.fnmatchcase(part, expression)
        previous = current
    return previous[-1]


def run(
    root: Path,
    commands: list[tuple[str, Command]],
    scope: str | None,
    capture: bool = False,
) -> tuple[bool, str]:
    if any("include" in e for _, e in commands) and not scope:
        raise ValueError("file-scoped commands require --files changed or tracked")
    paths = (
        files(root, scope) if scope and any("include" in e for _, e in commands) else []
    )
    for phase, entry in commands:
        cwd = (root / entry["cwd"]).resolve()
        selected = [
            p for p in paths if any(matches(p, pat) for pat in entry.get("include", []))
        ]
        if "include" in entry and not selected:
            continue
        executable = entry["executable"]
        if os.sep in executable or (os.altsep and os.altsep in executable):
            executable = str(cwd / executable)
        if os.name == "nt" and Path(executable).suffix.lower() in (".bat", ".cmd"):
            return (
                False,
                f"{phase}:{entry['name']} requires an interpreter or wrapper for batch files",
            )
        argv = [executable, *entry["args"]]
        for path in selected:
            relative = os.path.relpath(root / path, cwd)
            argv.append(
                "." + os.sep + relative if relative.startswith("-") else relative
            )
        try:
            if capture:
                with tempfile.TemporaryFile() as output:
                    result = subprocess.run(
                        argv, cwd=cwd, stdout=output, stderr=subprocess.STDOUT
                    )
                    output.seek(0, os.SEEK_END)
                    output.seek(max(0, output.tell() - 4000))
                    diagnostic = output.read().decode(errors="replace")[-2000:]
            else:
                result = subprocess.run(argv, cwd=cwd)
                diagnostic = ""
            if result.returncode:
                message = f"{phase}:{entry['name']} failed (exit {result.returncode})"
                return False, f"{message}: {diagnostic}" if diagnostic else message
        except OSError as exc:
            return False, f"{phase}:{entry['name']} failed: {exc}"
    return True, ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--groups", nargs="+")
    parser.add_argument("--files", choices=("changed", "tracked"))
    args = parser.parse_args()
    if args.list and (args.groups or args.files) or not args.list and not args.groups:
        parser.error("choose --list or --groups")
    try:
        root = root_at(Path.cwd())
        phases = load(root)
        if args.list:
            for phase in PHASES:
                for entry in phases.get(phase, []):
                    print(f"{phase}:{entry['name']}")
            return 0
        success, diagnostic = run(root, select(phases, args.groups), args.files)
        if diagnostic:
            print(diagnostic, file=sys.stderr)
        return 0 if success else 1
    except (
        OSError,
        ValueError,
        subprocess.SubprocessError,
        tomllib.TOMLDecodeError,
    ) as exc:
        print(f"validation: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
