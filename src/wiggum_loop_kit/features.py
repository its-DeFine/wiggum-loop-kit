"""Spec keyword inference for scaffold feature flags."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureFlags:
    auth: bool = False
    billing: bool = False
    database: bool = False
    jobs: bool = False


def _has_any(spec: str, terms: tuple[str, ...]) -> bool:
    return any(term in spec for term in terms)


def infer_features(spec: str) -> FeatureFlags:
    normalized = re.sub(r"\s+", " ", spec.lower()).strip()
    return FeatureFlags(
        auth=_has_any(
            normalized,
            ("auth", "authentication", "login", "jwt", "oauth", "user accounts"),
        ),
        billing=_has_any(
            normalized,
            ("billing", "payment", "payments", "stripe", "subscription", "invoice"),
        ),
        database=_has_any(
            normalized,
            ("database", "postgres", "postgresql", "sql", "mysql", "sqlite", "orm"),
        ),
        jobs=_has_any(
            normalized,
            ("background", "queue", "cron", "jobs", "worker", "task scheduler"),
        ),
    )
