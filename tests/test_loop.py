from pathlib import Path

from wiggum_loop_kit.loop import run_loop


def test_run_loop_succeeds_after_fix(tmp_path: Path) -> None:
    workdir = tmp_path
    generate_command = (
        'python -c "from pathlib import Path; '
        "Path('state.txt').write_text('bad', encoding='utf-8')\""
    )
    test_command = (
        'python -c "from pathlib import Path; import sys; '
        "sys.exit(0 if Path('state.txt').read_text(encoding='utf-8') == 'ok' else 1)\""
    )
    fix_command = (
        'python -c "from pathlib import Path; '
        "Path('state.txt').write_text('ok', encoding='utf-8')\""
    )

    result = run_loop(
        generate_command=generate_command,
        test_command=test_command,
        fix_command=fix_command,
        max_iterations=3,
        cwd=workdir,
    )

    assert result.ok is True
    assert result.completed_iterations == 2


def test_run_loop_fails_when_generate_fails(tmp_path: Path) -> None:
    result = run_loop(
        generate_command='python -c "import sys; sys.exit(2)"',
        test_command='python -c "import sys; sys.exit(0)"',
        fix_command='python -c "import sys; sys.exit(0)"',
        max_iterations=2,
        cwd=tmp_path,
    )

    assert result.ok is False
    assert result.failure_stage == "generate"
