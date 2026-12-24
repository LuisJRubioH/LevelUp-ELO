"""Stored times as the API sends them, the same on both engines."""


def _utc_text(value) -> str | None:
    """Spec 006 FR-135: a stored time — naive UTC, as both engines keep `CURRENT_TIMESTAMP` — as
    ISO 8601 text with its zone («2026-12-23T22:23:14Z»), so a browser shows it in local time.
    None stays None."""
    if value in (None, ""):
        return None
    return str(value)[:19].replace(" ", "T") + "Z"
