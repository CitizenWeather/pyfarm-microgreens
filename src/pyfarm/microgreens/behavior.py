"""Microgreens behavior."""

from __future__ import annotations

from pyfarm.crops.registry import CultivarRegistry
from pyfarm.microgreens.calculator import MicrogreenCalculator
from pyfarm.microgreens.models import (
    MicrogreenPhase,
    MicrogreenSetpoint,
    TraySpec,
)
from pyfarm.propogation.models import PropogationSetpoint

_PHASE_SETPOINTS: dict[str, MicrogreenSetpoint] = {
    "default": MicrogreenSetpoint(
        seeding_density_g_per_tray=50.0,
        blackout_days=3,
        light_schedule="16/8",
        harvest_stage="cotyledon",
    ),
    "microgreen": MicrogreenSetpoint(
        seeding_density_g_per_tray=60.0,
        blackout_days=4,
        light_schedule="16/8",
        harvest_stage="cotyledon",
    ),
}


class MicrogreenBehavior:

    def __init__(self, registry: CultivarRegistry):
        self.registry = registry
        self.calculator = MicrogreenCalculator()

    async def compute_setpoint(
        self, cultivar_id: str, phase: MicrogreenPhase
    ) -> MicrogreenSetpoint:
        """Compute microgreen setpoint for given phase."""
        cultivar = await self.registry.get_cultivar(cultivar_id)
        if not cultivar:
            raise ValueError(f"Cultivar {cultivar_id} not found")

        key = cultivar.crop_type.value
        base = _PHASE_SETPOINTS.get(key, _PHASE_SETPOINTS["default"])

        if phase == MicrogreenPhase.BLACKOUT:
            return MicrogreenSetpoint(
                seeding_density_g_per_tray=base.seeding_density_g_per_tray,
                blackout_days=base.blackout_days,
                light_schedule="0/24",
                harvest_stage=base.harvest_stage,
            )
        return base

    async def germination_setpoint(self, cultivar_id: str) -> PropogationSetpoint:
        """Return propagation setpoint for the germination phase."""
        cultivar = await self.registry.get_cultivar(cultivar_id)
        if not cultivar:
            raise ValueError(f"Cultivar {cultivar_id} not found")
        return PropogationSetpoint(
            temp_c=(cultivar.optimal_temperature.min + cultivar.optimal_temperature.max) / 2,
            humidity_rh=90.0,
            light_schedule="0/24",
            misting_interval_min=20,
        )

    async def validate_tray(self, tray: TraySpec, cultivar_id: str) -> list[str]:
        """Return validation warnings for a tray spec."""
        cultivar = await self.registry.get_cultivar(cultivar_id)
        if not cultivar:
            raise ValueError(f"Cultivar {cultivar_id} not found")

        warnings: list[str] = []
        if tray.area_cm2 < 400:
            warnings.append("Small tray area (<400 cm²) — lower yield expected")
        if tray.substrate_depth_mm < 15:
            warnings.append("Shallow substrate (<15mm) — may limit root zone")
        return warnings
