"""Wind data model for dashboard."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class WindData:
    """Container for wind speed data."""
    current_speed: float  # mph
    max_1d: float  # mph
    max_1d_time: str  # HH:MM format
    max_1w: float  # mph
    max_1w_datetime: str  # MM/DD YYYY HH:MM format
    max_1m: float  # mph
    max_1m_datetime: str  # MM/DD YYYY HH:MM format
    max_alltime: float  # mph
    max_alltime_datetime: str  # MM/DD/YYYY HH:MM format


def get_wind_data() -> WindData:
    """Get wind data (currently returns dummy data).
    
    This can be replaced with live data from a sensor later.
    """
    return WindData(
        current_speed=5.0,
        max_1d=9.0,
        max_1d_time="06:32",
        max_1w=15.0,
        max_1w_datetime="12/22 14:15",
        max_1m=25.0,
        max_1m_datetime="12/15 11:45",
        max_alltime=32.0,
        max_alltime_datetime="12/01/2026 19:37"
    )
