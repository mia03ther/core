"""Test AirVisual Pro setup."""

from copy import deepcopy
from typing import Any
from unittest.mock import AsyncMock, Mock, patch

from pytest_homeassistant.common import MockConfigEntry
from syrupy.assertion import SnapshotAssertion

from homeassistant.components.airvisual_pro.const import DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er


async def test_device_registry(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    pro: Mock,
    device_registry: dr.DeviceRegistry,
    snapshot: SnapshotAssertion,
) -> None:
    """Test the device registry entry, including the network MAC connection."""
    with patch("homeassistant.components.airvisual_pro.NodeSamba", return_value=pro):
        assert await hass.config_entries.async_setup(config_entry.entry_id)
        await hass.async_block_till_done()

    device_entry = device_registry.async_get_device_by_identifier(
        (DOMAIN, "XXXXXXX"), config_entry.entry_id
    )
    assert device_entry == snapshot


async def test_original_node_without_mac_address_or_pm_measurements(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    pro: Mock,
    data: dict[str, Any],
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
) -> None:
    """Test setup of an original Node lacking a MAC and PM0.1/PM1.0 data."""
    node_data = deepcopy(data)
    node_data["status"]["model"] = "10"
    del node_data["status"]["mac_address"]
    del node_data["measurements"]["pm0_1"]
    del node_data["measurements"]["pm1_0"]
    pro.async_get_latest_measurements = AsyncMock(return_value=node_data)

    with patch("homeassistant.components.airvisual_pro.NodeSamba", return_value=pro):
        assert await hass.config_entries.async_setup(config_entry.entry_id)
        await hass.async_block_till_done()

    device_entry = device_registry.async_get_device_by_identifier(
        (DOMAIN, "XXXXXXX"), config_entry.entry_id
    )
    assert device_entry is not None
    assert device_entry.connections == set()
    assert device_entry.model == "10"

    unique_ids = {
        entry.unique_id
        for entry in er.async_entries_for_config_entry(
            entity_registry, config_entry.entry_id
        )
    }
    assert "XXXXXXX_particulate_matter_0_1" not in unique_ids
    assert "XXXXXXX_particulate_matter_1_0" not in unique_ids
    assert "XXXXXXX_particulate_matter_2_5" in unique_ids
