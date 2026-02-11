from pathlib import Path

from wiggum_loop_kit.cli import main


def test_loop_config_allows_cli_overrides(tmp_path: Path) -> None:
    config_cwd = tmp_path / "config-cwd"
    override_cwd = tmp_path / "override-cwd"
    config_cwd.mkdir()
    override_cwd.mkdir()

    generate_cmd = (
        'python -c "from pathlib import Path; '
        'Path(\\"state.txt\\").write_text(\\"bad\\", encoding=\\"utf-8\\")"'
    )
    test_cmd = (
        'python -c "from pathlib import Path; import sys; '
        'sys.exit(0 if Path(\\"state.txt\\").read_text(encoding=\\"utf-8\\") == \\"ok\\" else 1)"'
    )
    fix_cmd = (
        'python -c "from pathlib import Path; '
        'Path(\\"state.txt\\").write_text(\\"ok\\", encoding=\\"utf-8\\")"'
    )

    config_path = tmp_path / "loop.toml"
    config_path.write_text(
        "\n".join(
            [
                "[loop]",
                f"generate = '{generate_cmd}'",
                f"test = '{test_cmd}'",
                f"fix = '{fix_cmd}'",
                "max_iterations = 1",
                "cwd = 'config-cwd'",
                "",
            ]
        ),
        encoding="utf-8",
    )

    exit_code = main(
        [
            "loop",
            "--config",
            str(config_path),
            "--cwd",
            str(override_cwd),
            "--max-iterations",
            "2",
        ]
    )

    assert exit_code == 0
    assert (override_cwd / "state.txt").read_text(encoding="utf-8") == "ok"
    assert not (config_cwd / "state.txt").exists()
