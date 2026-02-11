"""Deterministic generate/test/fix retry loop."""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CommandResult:
    command: str
    returncode: int
    stdout: str
    stderr: str


@dataclass(frozen=True)
class LoopResult:
    ok: bool
    completed_iterations: int
    failure_stage: str | None
    attempts: list[tuple[str, int, CommandResult]]


def run_command(command: str, cwd: Path, extra_env: dict[str, str] | None = None) -> CommandResult:
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)

    completed = subprocess.run(
        command,
        shell=True,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
    )
    return CommandResult(
        command=command,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def _trim(value: str, limit: int = 4000) -> str:
    if len(value) <= limit:
        return value
    return value[:limit]


def run_loop(
    *,
    generate_command: str,
    test_command: str,
    fix_command: str,
    max_iterations: int,
    cwd: Path,
) -> LoopResult:
    if max_iterations < 1:
        raise ValueError("max_iterations must be >= 1")

    attempts: list[tuple[str, int, CommandResult]] = []

    generate_result = run_command(generate_command, cwd)
    attempts.append(("generate", 0, generate_result))
    if generate_result.returncode != 0:
        return LoopResult(
            ok=False,
            completed_iterations=0,
            failure_stage="generate",
            attempts=attempts,
        )

    for iteration in range(1, max_iterations + 1):
        test_result = run_command(test_command, cwd)
        attempts.append(("test", iteration, test_result))
        if test_result.returncode == 0:
            return LoopResult(
                ok=True,
                completed_iterations=iteration,
                failure_stage=None,
                attempts=attempts,
            )

        fix_env = {
            "WIGGUM_ITERATION": str(iteration),
            "WIGGUM_LAST_TEST_STDOUT": _trim(test_result.stdout),
            "WIGGUM_LAST_TEST_STDERR": _trim(test_result.stderr),
        }
        fix_result = run_command(fix_command, cwd, extra_env=fix_env)
        attempts.append(("fix", iteration, fix_result))
        if fix_result.returncode != 0:
            return LoopResult(
                ok=False,
                completed_iterations=iteration,
                failure_stage="fix",
                attempts=attempts,
            )

    return LoopResult(
        ok=False,
        completed_iterations=max_iterations,
        failure_stage="test",
        attempts=attempts,
    )


def format_loop_report(result: LoopResult) -> str:
    lines = [
        f"ok={result.ok}",
        f"completed_iterations={result.completed_iterations}",
        f"failure_stage={result.failure_stage or 'none'}",
        "",
    ]
    for stage, iteration, cmd_result in result.attempts:
        lines.append(f"[{stage}] iteration={iteration} exit={cmd_result.returncode}")
        if cmd_result.stdout.strip():
            lines.append("stdout:")
            lines.append(cmd_result.stdout.rstrip())
        if cmd_result.stderr.strip():
            lines.append("stderr:")
            lines.append(cmd_result.stderr.rstrip())
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
