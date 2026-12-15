from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__

PLACEHOLDER_VALUES = {
    "changeme",
    "replace_me",
    "your_api_key",
    "your_key_here",
    "todo",
    "xxx",
}
SECRET_PREFIXES = ("sk-", "ghp_", "github_pat_", "AKIA", "xoxb-")


def parse_env_file(path: Path) -> tuple[dict[str, str], list[str], list[int]]:
    """Parse a dotenv file into (entries, duplicate_keys, malformed_line_numbers)."""
    entries: dict[str, str] = {}
    duplicates: list[str] = []
    malformed: list[int] = []

    for line_no, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        if line.startswith("export "):
            line = line[len("export ") :].strip()

        if "=" not in line:
            malformed.append(line_no)
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()

        if not key:
            malformed.append(line_no)
            continue

        if len(value) >= 2 and (
            (value.startswith('"') and value.endswith('"'))
            or (value.startswith("'") and value.endswith("'"))
        ):
            value = value[1:-1]
        elif " #" in value:
            value = value.split(" #", 1)[0].strip()

        if key in entries and key not in duplicates:
            duplicates.append(key)

        entries[key] = value

    return entries, duplicates, malformed


def validate_env(
    env_path: Path,
    example_path: Path,
    *,
    strict: bool = False,
    allow_empty: bool = False,
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) comparing env_path against example_path."""
    errors: list[str] = []
    warnings: list[str] = []

    example_vars, ex_dups, ex_bad = parse_env_file(example_path)
    env_vars, env_dups, env_bad = parse_env_file(env_path)

    for line_no in ex_bad:
        warnings.append(f"{example_path}: malformed line {line_no}")
    for line_no in env_bad:
        errors.append(f"{env_path}: malformed line {line_no}")

    for dup in ex_dups:
        warnings.append(f"{example_path}: duplicate key '{dup}'")
    for dup in env_dups:
        errors.append(f"{env_path}: duplicate key '{dup}'")

    for key, ex_val in example_vars.items():
        if len(ex_val) >= 16 and ex_val.startswith(SECRET_PREFIXES):
            warnings.append(f"Possible real secret in {example_path} for '{key}'")

        if key not in env_vars:
            errors.append(f"Missing required variable: '{key}'")
        else:
            env_val = env_vars[key]
            if not allow_empty and env_val == "":
                errors.append(f"Variable '{key}' is empty in {env_path}")
            elif env_val.strip().lower() in PLACEHOLDER_VALUES:
                warnings.append(f"Variable '{key}' in {env_path} still uses a placeholder value")

    for key in env_vars:
        if key not in example_vars:
            msg = f"Undocumented variable '{key}' not found in {example_path}"
            if strict:
                errors.append(msg)
            else:
                warnings.append(msg)

    return errors, warnings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="envcheck",
        description="Validate a .env file against a .env.example template.",
    )
    parser.add_argument("--env", default=".env", type=Path, help="Path to .env file (default: .env)")
    parser.add_argument(
        "--example",
        default=".env.example",
        type=Path,
        help="Path to template file (default: .env.example)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail if .env contains keys missing from .env.example",
    )
    parser.add_argument(
        "--allow-empty",
        action="store_true",
        help="Allow empty values for defined keys",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output validation results as JSON (useful for CI/CD)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.example.is_file() or not args.env.is_file():
        missing = args.example if not args.example.is_file() else args.env
        msg = f"File not found: {missing}"
        if args.json:
            print(json.dumps({"ok": False, "errors": [msg], "warnings": []}, indent=2))
        else:
            print(f"Error: {msg}", file=sys.stderr)
        return 2

    errors, warnings = validate_env(
        args.env,
        args.example,
        strict=args.strict,
        allow_empty=args.allow_empty,
    )

    if args.json:
        payload = {
            "ok": len(errors) == 0,
            "env": str(args.env),
            "example": str(args.example),
            "errors": errors,
            "warnings": warnings,
        }
        print(json.dumps(payload, indent=2))
        return 1 if errors else 0

    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)

    if errors:
        print(f"\nValidation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(f"OK: {args.env} matches {args.example}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
