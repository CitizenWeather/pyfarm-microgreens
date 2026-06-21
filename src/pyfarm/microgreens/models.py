"""Data models for microgreens."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class MicrogreenPhase(str, Enum):
    SOAK = "soak"
    GERMINATION = "germination"
    BLACKOUT = "blackout"
    LIGHT = "light"
    HARVEST = "harvest"


@dataclass
class TraySpec:
    size_cm: tuple[float, float] = (30.0, 60.0)
    cells: Optional[int] = None
    substrate_depth_mm: float = 25.0

    def __post_init__(self):
        if any(d <= 0 for d in self.size_cm):
            raise ValueError("tray dimensions must be positive")
        if self.substrate_depth_mm <= 0:
            raise ValueError("substrate_depth_mm must be positive")

    @property
    def area_cm2(self) -> float:
        return self.size_cm[0] * self.size_cm[1]


@dataclass
class MicrogreenSetpoint:
    seeding_density_g_per_tray: float = 50.0
    blackout_days: int = 3
    light_schedule: str = "16/8"
    harvest_stage: str = "cotyledon"

    def __post_init__(self):
        if self.seeding_density_g_per_tray <= 0:
            raise ValueError("seeding_density_g_per_tray must be positive")
        if self.blackout_days < 0:
            raise ValueError("blackout_days must be non-negative")


@dataclass
class TrayRecord:
    tray_id: str = ""
    cultivar_id: str = ""
    sow_date: date = field(default_factory=date.today)
    phase: MicrogreenPhase = MicrogreenPhase.GERMINATION
    notes: str = ""

    def __post_init__(self):
        if not self.tray_id:
            raise ValueError("tray_id is required")
