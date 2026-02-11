"""CLI entrypoint for Wiggum Loop Kit."""

from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path

from .features import infer_features
from .loop import format_loop_report, run_loop
from .scaffold import create_project


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wiggum-loop",
        description="Scaffold weekend apps and run generate/test/fix loops.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_cmd = subparsers.add_parser(
        "plan",
        help="Preview inferred feature flags from a plain-English spec.",
    )
    plan_cmd.add_argument("--spec", required=True, help="Product specification text.")

    create_cmd = subparsers.add_parser("create", help="Scaffold a new FastAPI starter app.")
    create_cmd.add_argument("--name", required=True, help="Human-friendly app name.")
    create_cmd.add_argument("--spec", required=True, help="Product specification text.")
    create_cmd.add_argument(
        "--out-dir",
        default=".",
        help="Output directory where the project folder will be created.",
    )

    init_loop_cmd = subparsers.add_parser(
        "init-loop",
        help="Create a sample TOML loop config file.",
    )
    init_loop_cmd.add_argument(
        "--path",
        default=".wiggum-loop.toml",
        help="Destination config path.",
    )

    loop_cmd = subparsers.add_parser("loop", help="Run generate/test/fix loop.")
    loop_cmd.add_argument("--generate", help="Command to run once before loop iterations.")
    loop_cmd.add_argument("--test", help="Command to validate output each iteration.")
    loop_cmd.add_argument("--fix", help="Command to run when test fails.")
    loop_cmd.add_argument(
        "--max-iterations",
        type=int,
        help="Maximum number of iterations.",
    )
    loop_cmd.add_argument("--cwd", help="Working directory for loop commands.")
    loop_cmd.add_argument("--config", help="Path to TOML config file with [loop] settings.")

    return parser


def _run_plan(spec: str) -> int:
    features = infer_features(spec)
    print("Inferred features")
    print(f"- auth: {features.auth}")
    print(f"- billing: {features.billing}")
    print(f"- database: {features.database}")
    print(f"- jobs: {features.jobs}")
    return 0


def _run_create(name: str, spec: str, out_dir: str) -> int:
    result = create_project(name=name, spec=spec, out_dir=Path(out_dir).resolve())
    print(f"Created: {result.project_dir}")
    print("Features")
    print(f"- auth: {result.features.auth}")
    print(f"- billing: {result.features.billing}")
    print(f"- database: {result.features.database}")
    print(f"- jobs: {result.features.jobs}")
    return 0


def _write_default_loop_config(path: Path) -> None:
    content = """[loop]
generate = "python -m pip install -e .[dev]"
test = "pytest -q"
fix = "ruff check . --fix && ruff format ."
max_iterations = 4
cwd = "."
"""
    path.write_text(content, encoding="utf-8")


def _load_loop_args_from_config(path: Path) -> dict[str, str | int]:
    with path.open("rb") as handle:
        data = tomllib.load(handle)

    loop_data = data.get("loop")
    if not isinstance(loop_data, dict):
        raise ValueError("Config must include a [loop] table")

    required = ("generate", "test", "fix")
    missing = [key for key in required if key not in loop_data]
    if missing:
        raise ValueError(f"Missing keys in [loop]: {', '.join(missing)}")

    return {
        "generate": str(loop_data["generate"]),
        "test": str(loop_data["test"]),
        "fix": str(loop_data["fix"]),
        "max_iterations": int(loop_data.get("max_iterations", 3)),
        "cwd": str(loop_data.get("cwd", ".")),
    }


def _run_loop(args: argparse.Namespace) -> int:
    config_values: dict[str, str | int] = {}
    if args.config:
        config_values = _load_loop_args_from_config(Path(args.config))

    generate = args.generate or str(config_values.get("generate", ""))
    test = args.test or str(config_values.get("test", ""))
    fix = args.fix or str(config_values.get("fix", ""))

    if args.max_iterations is not None:
        max_iterations = args.max_iterations
    else:
        max_iterations = int(config_values.get("max_iterations", 3))

    cwd = args.cwd or str(config_values.get("cwd", "."))

    if not generate or not test or not fix:
        raise ValueError("loop requires --generate, --test, and --fix (or provide --config)")

    result = run_loop(
        generate_command=generate,
        test_command=test,
        fix_command=fix,
        max_iterations=max_iterations,
        cwd=Path(cwd).resolve(),
    )
    print(format_loop_report(result))
    return 0 if result.ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "plan":
            return _run_plan(args.spec)

        if args.command == "create":
            return _run_create(args.name, args.spec, args.out_dir)

        if args.command == "init-loop":
            path = Path(args.path).resolve()
            if path.exists():
                raise FileExistsError(f"Refusing to overwrite existing file: {path}")
            _write_default_loop_config(path)
            print(f"Created loop config: {path}")
            return 0

        if args.command == "loop":
            return _run_loop(args)

        parser.error(f"Unsupported command: {args.command}")
        return 2
    except Exception as exc:  # pragma: no cover - top-level CLI error handling
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
