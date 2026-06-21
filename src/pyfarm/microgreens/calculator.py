"""Microgreen calculations."""

from __future__ import annotations

from pyfarm.microgreens.models import TraySpec


class MicrogreenCalculator:

    @staticmethod
    def seeding_density(tray: TraySpec, cultivar_density_g_cm2: float) -> float:
        """Total seed weight for tray in grams."""
        return round(tray.area_cm2 * cultivar_density_g_cm2, 2)

    @staticmethod
    def harvest_day(phase_durations: dict[str, int]) -> int:
        """Total days from sow to harvest."""
        return sum(phase_durations.values())

    @staticmethod
    def yield_estimate(tray: TraySpec, seeding_density: float) -> float:
        """Estimated yield in grams (approximately 1.2x seed weight)."""
        return round(seeding_density * 1.2, 2)
