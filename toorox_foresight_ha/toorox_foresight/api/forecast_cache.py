"""Shared forecast cache/refresh logic for API routes. @zara"""

from __future__ import annotations

import asyncio

from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

from fastapi import HTTPException

from .runtime_context import refresh_panel_groups_from_sfml
from .state import AppState

if TYPE_CHECKING:
    from ..kern.motor import ForecastResult


def kern_ready(state: AppState) -> bool:
    """True once both lead models have learned at least one night on this plant's own data."""
    from ..kern.status import AdapterStatus

    if state.lora_loader is None:
        return False
    try:
        return state.lora_loader.inspect("default").status == AdapterStatus.ACTIVE
    except Exception:
        return False


async def get_or_refresh_forecast(state: AppState) -> "ForecastResult":
    """Return a fresh-enough forecast, refreshing via engine if TTL expired. @zara"""
    if state.engine is None:
        raise HTTPException(status_code=503, detail="Engine not ready")
    if not kern_ready(state):
        # Cold start: the core has not learned this plant yet. SFML then keeps its own forecast.
        raise HTTPException(status_code=503, detail="TFS cold start: not enough own history learned yet")

    try:
        panel_groups = await refresh_panel_groups_from_sfml(state)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Panel-group refresh failed: {exc}") from exc

    ttl = timedelta(seconds=state.settings.timing.forecast_cache_ttl_seconds)

    def fresh() -> bool:
        return (
            state.last_result is not None
            and state.last_result_at is not None
            and datetime.now(timezone.utc) - state.last_result_at < ttl
        )

    if fresh():
        return state.last_result

    # One computation at a time: parallel requests wait and reuse the result (memory and CPU).
    lock = state.extras.setdefault("forecast_lock", asyncio.Lock())
    async with lock:
        if fresh():
            return state.last_result
        result = await state.engine.run_forecast(panel_groups)
        state.last_result = result
        state.last_result_at = result.generated_at
        return result
