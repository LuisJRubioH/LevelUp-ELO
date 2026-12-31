"""
Spec 010 FR-001, SC-004 (task T005): the University migration changes no existing table.

Each engine is migrated twice from nothing, without and with the University step, and every table
that is not `univ_` must come out identical: columns, types, indexes and, on PostgreSQL, row-level
security and grants. It compares two builds instead of a recorded list, so a later Colegio
migration does not break it.
"""

import pytest

from tests.integration.univ_schema_helpers import (  # noqa: F401 (fixtures)
    UNIV_STEP,
    _bootstrap_env,
    database_pair,
    snapshot,
)


def test_spec010_the_university_step_changes_no_existing_table(database_pair, monkeypatch):
    without, with_step = database_pair

    with monkeypatch.context() as patch:
        patch.setattr(without.repository_class, UNIV_STEP, lambda self, cursor: None, raising=False)
        without.build()
    with_step.build()

    before, after = snapshot(without), snapshot(with_step)
    assert {t: v for t, v in after.items() if not t.startswith("univ_")} == before


if __name__ == "__main__":
    pytest.main([__file__])
