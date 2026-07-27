"""Utility helpers for the weather app."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional


def format_timestamp(timestamp: Optional[int], tz_offset: int = 0) -> str:
    """Return a readable local time string from a Unix timestamp."""
    if timestamp is None:
        return "N/A"
    try:
        utc_dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        if tz_offset:
            local_dt = utc_dt.astimezone(timezone(timedelta(seconds=tz_offset)))
        else:
            local_dt = utc_dt.astimezone()
    except (OverflowError, OSError, ValueError):
        return "N/A"
    return local_dt.strftime("%H:%M:%S")


def format_datetime(value: Optional[datetime] = None) -> str:
    """Return a friendly date/time string."""
    if value is None:
        value = datetime.now()
    return value.strftime("%Y-%m-%d %H:%M:%S")


def to_celsius(kelvin: float) -> float:
    """Convert Kelvin to Celsius."""
    return round(kelvin - 273.15, 1)


def to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return round((celsius * 9 / 5) + 32, 1)
