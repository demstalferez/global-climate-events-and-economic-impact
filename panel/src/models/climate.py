"""
Climate Data Models
==================

Data models and schemas for climate event data processing.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from enum import Enum


class EventType(Enum):
    """Climate event types."""
    DROUGHT = "Drought"
    FLOOD = "Flood"
    STORM = "Storm"
    WILDFIRE = "Wildfire"
    EXTREME_TEMPERATURE = "Extreme temperature"
    LANDSLIDE = "Landslide"
    EARTHQUAKE = "Earthquake"
    VOLCANIC_ACTIVITY = "Volcanic activity"


class RiskLevel(Enum):
    """Risk level classifications."""
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    EXTREME = "Extreme"


@dataclass
class ClimateEvent:
    """Individual climate event record."""
    event_id: str
    country: str
    event_type: str
    start_date: datetime
    end_date: Optional[datetime] = None
    deaths: int = 0
    affected_population: int = 0
    economic_damage: float = 0.0
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    severity: Optional[str] = None
    region: Optional[str] = None
    subregion: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'event_id': self.event_id,
            'country': self.country,
            'event_type': self.event_type,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'deaths': self.deaths,
            'affected_population': self.affected_population,
            'economic_damage': self.economic_damage,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'severity': self.severity,
            'region': self.region,
            'subregion': self.subregion,
        }


@dataclass
class CountryStatistics:
    """Country-level climate statistics."""
    country: str
    region: Optional[str] = None
    total_events: int = 0
    total_deaths: int = 0
    total_affected: int = 0
    total_damage: float = 0.0
    risk_score: float = 0.0
    risk_level: str = "Low"
    dominant_event_type: Optional[str] = None
    event_frequency: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'country': self.country,
            'region': self.region,
            'total_events': self.total_events,
            'total_deaths': self.total_deaths,
            'total_affected': self.total_affected,
            'total_damage': self.total_damage,
            'risk_score': self.risk_score,
            'risk_level': self.risk_level,
            'dominant_event_type': self.dominant_event_type,
            'event_frequency': self.event_frequency,
        }


@dataclass
class GlobalAnalytics:
    """Global analytics summary."""
    total_events: int = 0
    total_countries: int = 0
    total_deaths: int = 0
    total_affected: int = 0
    total_damage: float = 0.0
    date_range: tuple = field(default_factory=tuple)
    top_countries_by_events: List[Dict[str, Any]] = field(default_factory=list)
    top_countries_by_damage: List[Dict[str, Any]] = field(default_factory=list)
    event_type_distribution: Dict[str, int] = field(default_factory=dict)
    regional_summary: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'total_events': self.total_events,
            'total_countries': self.total_countries,
            'total_deaths': self.total_deaths,
            'total_affected': self.total_affected,
            'total_damage': self.total_damage,
            'date_range': self.date_range,
            'top_countries_by_events': self.top_countries_by_events,
            'top_countries_by_damage': self.top_countries_by_damage,
            'event_type_distribution': self.event_type_distribution,
            'regional_summary': self.regional_summary,
        }


@dataclass
class FilterCriteria:
    """Data filtering criteria."""
    countries: Optional[List[str]] = None
    event_types: Optional[List[str]] = None
    date_start: Optional[datetime] = None
    date_end: Optional[datetime] = None
    min_deaths: Optional[int] = None
    max_deaths: Optional[int] = None
    min_damage: Optional[float] = None
    max_damage: Optional[float] = None
    regions: Optional[List[str]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'countries': self.countries,
            'event_types': self.event_types,
            'date_start': self.date_start.isoformat() if self.date_start else None,
            'date_end': self.date_end.isoformat() if self.date_end else None,
            'min_deaths': self.min_deaths,
            'max_deaths': self.max_deaths,
            'min_damage': self.min_damage,
            'max_damage': self.max_damage,
            'regions': self.regions,
        }