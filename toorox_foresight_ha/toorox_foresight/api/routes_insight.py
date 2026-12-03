"""Read-only insight route for diagnostics pages (STATS ForeSight). @zara

GET /api/insight returns the state of the attention core: model, schedule, memory, last forecast,
training runs, hours not learned by reason, band calibration and the daily band of the morning
forecast against SFML's clean actuals. It never trains or forecasts.
"""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Request

from .. import __codename__, __version__
from ..kern import einblick, merkmale
from ..kern.netz import CFG, KernNetz
from .forecast_cache import kern_ready

router = APIRouter()

RUN_LIMIT = 10
LEAD_FIELDS = ("status", "tage", "naechte", "reste_neu", "cpu_s", "s")


@lru_cache(maxsize=1)
def _parameter_count() -> int:
    return sum(p.numel() for p in KernNetz(merkmale.n_features(), CFG).parameters())


def _next_learning(finetune_time: str, tz: ZoneInfo, now: datetime) -> str | None:
    try:
        hh, mm = (int(part) for part in finetune_time.split(":", 1))
    except ValueError:
        return None
    local = now.astimezone(tz)
    nxt = local.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if nxt <= local:
        nxt += timedelta(days=1)
    return nxt.isoformat()


def _run_entry(row) -> dict:
    entry = {"gestartet": row["started_at"], "beendet": row["finished_at"], "status": row["status"],
             "tage": row["samples"], "art": "nacht", "vorlaeufe": {}}
    try:
        summary = json.loads(row["notes"] or "{}")
    except ValueError:  # summary cut at the storage limit
        summary = {}
    for lead, info in (summary.get("vorlaeufe") or {}).items():
        if isinstance(info, dict):
            entry["vorlaeufe"][str(lead)] = {k: info.get(k) for k in LEAD_FIELDS if k in info}
            if info.get("status") == "anfang":
                entry["art"] = "erststart"
    entry["basis"] = summary.get("basis")
    return entry


@router.get("/api/insight")
async def insight(request: Request) -> dict:
    """State of the attention core for diagnostics. @zara"""
    state = request.app.state.tfs
    settings = state.settings
    tz = ZoneInfo(settings.timezone_str)
    now = datetime.now(UTC)
    today = now.astimezone(tz).date()

    runs: list[dict] = []
    if state.state_db is not None:
        rows = await state.state_db.fetchall(
            """SELECT started_at, finished_at, status, samples, notes FROM tfs_training_history
               ORDER BY started_at DESC LIMIT ?""", (RUN_LIMIT,))
        runs = [_run_entry(row) for row in rows]

    def collect() -> dict:
        out: dict = {}
        for key, func in (
            ("ausschluss", lambda: einblick.ausschluss(settings.sfml.db_path, today)),
            ("band_tage", lambda: einblick.band_verlauf(settings.state_db_path, settings.sfml.db_path, tz, today)),
            ("band", lambda: einblick.reste(settings.kern_dir, today)),
            ("heute", lambda: einblick.tagesstand(settings.state_db_path, tz, today)),
        ):
            try:
                out[key] = func()
            except Exception as exc:  # one missing source must not hide the others
                out[key] = None
                out.setdefault("fehler", {})[key] = type(exc).__name__
        return out

    facts = await asyncio.to_thread(collect)
    engine = state.engine
    timing = settings.timing
    return {
        "version": __version__,
        "codename": __codename__,
        "status": "ok" if kern_ready(state) else "cold_start",
        "modell": {
            "schichten": CFG["layers"],
            "koepfe": CFG["heads"],
            "breite": CFG["d_model"],
            "parameter": _parameter_count(),
            "merkmale": merkmale.n_features(),
            "merkmale_version": merkmale.MERKMALE_VERSION,
        },
        "basismodell": {
            "aktiv": engine is not None and engine.base_hash != "no-base",
            "kennung": None if engine is None or engine.base_hash == "no-base" else engine.base_hash[:8],
        },
        "zeitplan": {
            "prognosezeiten": list(timing.forecast_times),
            "lernzeit": timing.finetune_time if timing.auto_finetune else None,
            "naechstes_lernen": _next_learning(timing.finetune_time, tz, now) if timing.auto_finetune else None,
            "zeitzone": settings.timezone_str,
        },
        "speicher": einblick.speicher(),
        "letzte_prognose": {
            "zeit": state.last_result_at.isoformat() if state.last_result_at else None,
            "dauer_s": getattr(engine, "last_duration_s", None),
        },
        "lernlaeufe": runs,
        **facts,
    }
