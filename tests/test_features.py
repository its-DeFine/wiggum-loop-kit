from wiggum_loop_kit.features import infer_features


def test_infer_features_detects_all() -> None:
    features = infer_features("Need auth, Stripe billing, Postgres, and background jobs")
    assert features.auth is True
    assert features.billing is True
    assert features.database is True
    assert features.jobs is True


def test_infer_features_defaults_false() -> None:
    features = infer_features("Simple status endpoint only")
    assert features.auth is False
    assert features.billing is False
    assert features.database is False
    assert features.jobs is False
