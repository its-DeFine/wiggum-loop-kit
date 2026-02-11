from pathlib import Path

from wiggum_loop_kit.scaffold import create_project


def test_create_project_with_auth_and_billing(tmp_path: Path) -> None:
    result = create_project(
        name="Demo API",
        spec="Need auth login with billing via stripe",
        out_dir=tmp_path,
    )

    assert result.project_dir.exists()
    assert (result.project_dir / "app" / "main.py").exists()
    assert (result.project_dir / "app" / "routes" / "auth.py").exists()
    assert (result.project_dir / "app" / "routes" / "billing.py").exists()
    assert (result.project_dir / "tests" / "test_auth.py").exists()
    assert (result.project_dir / "tests" / "test_billing.py").exists()


def test_create_project_refuses_non_empty_dir(tmp_path: Path) -> None:
    target = tmp_path / "demo-api"
    target.mkdir()
    (target / "existing.txt").write_text("x", encoding="utf-8")

    try:
        create_project(name="Demo API", spec="health only", out_dir=tmp_path)
    except FileExistsError:
        pass
    else:
        raise AssertionError("Expected FileExistsError")
