"""Smoke tests for pyfarm-microgreens."""

import pytest
from datetime import date

from pyfarm.crops import MemoryRegistry
from pyfarm.microgreens import (
    MicrogreenBehavior,
    MicrogreenCalculator,
    MicrogreenPhase,
    MicrogreenSetpoint,
    TrayRecord,
    TraySpec,
)
from pyfarm.propogation.models import PropogationSetpoint


def test_tray_spec_defaults():
    t = TraySpec()
    assert t.area_cm2 == pytest.approx(1800.0)


def test_tray_spec_validation():
    with pytest.raises(ValueError):
        TraySpec(size_cm=(0.0, 60.0))
    with pytest.raises(ValueError):
        TraySpec(substrate_depth_mm=0)


def test_microgreen_setpoint_validation():
    with pytest.raises(ValueError):
        MicrogreenSetpoint(seeding_density_g_per_tray=0)
    with pytest.raises(ValueError):
        MicrogreenSetpoint(blackout_days=-1)


def test_tray_record():
    r = TrayRecord(tray_id="tray-01", cultivar_id="radish-microgreen")
    assert r.tray_id == "tray-01"


def test_tray_record_id_required():
    with pytest.raises(ValueError):
        TrayRecord(tray_id="")


def test_seeding_density():
    tray = TraySpec(size_cm=(30.0, 60.0))
    density = MicrogreenCalculator.seeding_density(tray, 0.03)
    assert density == pytest.approx(54.0)


def test_harvest_day():
    phases = {"soak": 1, "germination": 2, "blackout": 3, "light": 5}
    assert MicrogreenCalculator.harvest_day(phases) == 11


def test_yield_estimate():
    tray = TraySpec()
    assert MicrogreenCalculator.yield_estimate(tray, 50.0) == pytest.approx(60.0)


@pytest.mark.asyncio
async def test_compute_setpoint():
    registry = MemoryRegistry()
    behavior = MicrogreenBehavior(registry)
    setpoint = await behavior.compute_setpoint("radish-microgreen", MicrogreenPhase.LIGHT)
    assert isinstance(setpoint, MicrogreenSetpoint)


@pytest.mark.asyncio
async def test_compute_blackout_setpoint():
    registry = MemoryRegistry()
    behavior = MicrogreenBehavior(registry)
    setpoint = await behavior.compute_setpoint("radish-microgreen", MicrogreenPhase.BLACKOUT)
    assert setpoint.light_schedule == "0/24"


@pytest.mark.asyncio
async def test_germination_setpoint():
    registry = MemoryRegistry()
    behavior = MicrogreenBehavior(registry)
    setpoint = await behavior.germination_setpoint("radish-microgreen")
    assert isinstance(setpoint, PropogationSetpoint)
    assert setpoint.humidity_rh == 90.0


@pytest.mark.asyncio
async def test_validate_tray_warnings():
    registry = MemoryRegistry()
    behavior = MicrogreenBehavior(registry)
    tray = TraySpec(size_cm=(10.0, 10.0), substrate_depth_mm=10.0)
    warnings = await behavior.validate_tray(tray, "radish-microgreen")
    assert len(warnings) >= 2


@pytest.mark.asyncio
async def test_missing_cultivar():
    registry = MemoryRegistry()
    behavior = MicrogreenBehavior(registry)
    with pytest.raises(ValueError):
        await behavior.compute_setpoint("nonexistent", MicrogreenPhase.LIGHT)
