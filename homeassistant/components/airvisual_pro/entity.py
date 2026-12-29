"""The AirVisual Pro integration."""

from typing import override

from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import AirVisualProCoordinator


class AirVisualProEntity(CoordinatorEntity[AirVisualProCoordinator]):
    """Define a generic AirVisual Pro entity."""

    def __init__(
        self, coordinator: AirVisualProCoordinator, description: EntityDescription
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)

        self._attr_unique_id = f"{coordinator.data['serial_number']}_{description.key}"
        self.entity_description = description

    @property
    @override
    def device_info(self) -> DeviceInfo:
        """Return device registry information for this entity."""
        status = self.coordinator.data["status"]
        device_info = DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.data["serial_number"])},
            manufacturer="AirVisual",
            model=str(status["model"]),
            name=self.coordinator.data["settings"]["node_name"],
            hw_version=status["system_version"],
            sw_version=status["app_version"],
        )
        # The original AirVisual Node does not report a MAC address.
        if mac_address := status.get("mac_address"):
            device_info["connections"] = {(CONNECTION_NETWORK_MAC, mac_address)}
        return device_info
