"""Support for Peplink sensors."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import logging
from typing import Any, Callable
import datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
    BinarySensorDeviceClass,
)
from homeassistant.const import (
    PERCENTAGE,
    REVOLUTIONS_PER_MINUTE,
    UnitOfTemperature,
    UnitOfDataRate,
    UnitOfInformation,
    UnitOfTime,
    UnitOfLength,
    UnitOfSpeed,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo, EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)
from homeassistant.util import dt as dt_util
from homeassistant.config_entries import ConfigEntry

from . import PeplinkDataUpdateCoordinator
from .device_helpers import ensure_device, via_kwargs
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


@dataclass
class PeplinkSensorEntityDescription(SensorEntityDescription):
    """Class describing Peplink sensor entities."""

    value_fn: Callable[[dict], Any] | None = None
    icon: str | None = None


@dataclass
class PeplinkBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Class describing Peplink binary sensor entities."""

    value_fn: Callable[[dict], Any] | None = None
    icon: str | None = None


SENSOR_TYPES: tuple[PeplinkSensorEntityDescription, ...] = (
    # System sensors
    PeplinkSensorEntityDescription(
        key="system_temperature",
        translation_key=None,
        name="System Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda x: x.get("temperature"),
        icon="mdi:thermometer",
    ),
    PeplinkSensorEntityDescription(
        key="system_temperature_threshold",
        translation_key=None,
        name="System Temperature Threshold",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda x: x.get("threshold"),
        icon="mdi:thermometer-alert",
    ),
    # System-level bandwidth sensors
    PeplinkSensorEntityDescription(
        key="system_download_rate",
        translation_key=None,
        name="System Download",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: round(x.get("rx_rate") / 1_000_000, 2) if x.get("rx_rate") is not None else None,
        icon="mdi:download-network",
    ),
    PeplinkSensorEntityDescription(
        key="system_upload_rate",
        translation_key=None,
        name="System Upload",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: round(x.get("tx_rate") / 1_000_000, 2) if x.get("tx_rate") is not None else None,
        icon="mdi:upload-network",
    ),
    # Device info sensors
    PeplinkSensorEntityDescription(
        key="device_serial_number",
        translation_key=None,
        name="Serial Number",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda x: x.get("serial_number"),
        icon="mdi:barcode",
    ),
    PeplinkSensorEntityDescription(
        key="device_name",
        translation_key=None,
        name="Device Name",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda x: x.get("name"),
        icon="mdi:label",
    ),
    PeplinkSensorEntityDescription(
        key="device_firmware_version",
        translation_key=None,
        name="Firmware Version",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda x: x.get("firmware_version"),
        icon="mdi:package-variant-closed",
    ),
    # WAN traffic sensors - these will be created dynamically per WAN
    PeplinkSensorEntityDescription(
        key="wan_download_rate",
        translation_key=None,
        name="Download",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: round(x.get("rx_rate") / 1_000_000, 2) if x.get("rx_rate") is not None else None,
        icon="mdi:download-network",
    ),
    PeplinkSensorEntityDescription(
        key="wan_upload_rate",
        translation_key=None,
        name="Upload",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        device_class=SensorDeviceClass.DATA_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: round(x.get("tx_rate") / 1_000_000, 2) if x.get("tx_rate") is not None else None,
        icon="mdi:upload-network",
    ),
    PeplinkSensorEntityDescription(
        key="wan_type",
        translation_key=None,
        name="Type",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        value_fn=lambda x: _translate_wan_type(x.get("type")),
        icon="mdi:lan",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeplinkSensorEntityDescription(
        key="wan_name",
        translation_key=None,
        name="Name",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        value_fn=lambda x: x.get("name"),
        icon="mdi:tag",
    ),
    PeplinkSensorEntityDescription(
        key="wan_ip",
        translation_key=None,
        name="IP Address",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        value_fn=lambda x: x.get("ip"),
        icon="mdi:ip-network",
    ),
    PeplinkSensorEntityDescription(
        key="wan_up_since",
        translation_key=None,
        name="Up Since",
        native_unit_of_measurement=None,
        device_class=SensorDeviceClass.TIMESTAMP,
        state_class=None,
        # Timestamp calculation is handled in PeplinkWANSensor.native_value with caching
        # to prevent constant updates while still detecting reconnections
        value_fn=None,  # Not used for this sensor
        icon="mdi:clock-start",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    # WiFi specific sensors for WiFi WAN connections
    PeplinkSensorEntityDescription(
        key="wifi_signal_strength",
        translation_key=None,
        name="WiFi Signal Strength",
        native_unit_of_measurement="dBm",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: x.get("wifi", {}).get("signal", {}).get("strength"),
        icon="mdi:wifi-strength-4",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeplinkSensorEntityDescription(
        key="wifi_ssid",
        translation_key=None,
        name="WiFi SSID",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        value_fn=lambda x: x.get("wifi", {}).get("ssid"),
        icon="mdi:wifi",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeplinkSensorEntityDescription(
        key="wifi_bssid",
        translation_key=None,
        name="WiFi BSSID",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=None,
        value_fn=lambda x: x.get("wifi", {}).get("bssid"),
        icon="mdi:wifi-marker",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeplinkSensorEntityDescription(
        key="wifi_channel",
        translation_key=None,
        name="WiFi Channel",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: x.get("wifi", {}).get("channel"),
        icon="mdi:wifi-settings",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    # GPS Location sensors
    PeplinkSensorEntityDescription(
        key="heading",
        translation_key=None,
        name="Heading",
        native_unit_of_measurement="°",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: x.get('heading'),
        icon="mdi:compass",
    ),
    PeplinkSensorEntityDescription(
        key="speed",
        translation_key=None,
        name="Speed",
        native_unit_of_measurement=UnitOfSpeed.METERS_PER_SECOND,
        device_class=SensorDeviceClass.SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: x.get('speed'),
        icon="mdi:speedometer",
    ),
    PeplinkSensorEntityDescription(
        key="altitude",
        translation_key=None,
        name="Altitude",
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda x: x.get('altitude'),
        icon="mdi:arrow-up-bold",
    ),
    PeplinkSensorEntityDescription(
        key="gps_pdop",
        translation_key=None,
        name="GPS Accuracy (PDOP)",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda x: x.get('pdop'),
        icon="mdi:crosshairs-gps",
    ),
    PeplinkSensorEntityDescription(
        key="gps_fix_age",
        translation_key=None,
        name="GPS Fix Age",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda x: x.get('timeElapsed'),
        icon="mdi:timer-outline",
    ),
)


def _cellular_primary_signal(cellular: dict) -> dict:
    """Extract primary band signal dict from the cellular sub-object."""
    try:
        return cellular.get("rat", [{}])[0].get("band", [{}])[0].get("signal", {})
    except (IndexError, TypeError):
        return {}


def _cellular_primary_band_name(cellular: dict) -> str | None:
    """Extract primary band display name from the cellular sub-object."""
    try:
        return cellular.get("rat", [{}])[0].get("band", [{}])[0].get("name")
    except (IndexError, TypeError):
        return None


def _cellular_active_sim_slot(cellular: dict) -> str | None:
    """Return the active SIM slot key ('1', '2', ...) or None."""
    sim = cellular.get("sim", {})
    for key, val in sim.items():
        if key != "order" and isinstance(val, dict) and val.get("active"):
            return key
    return None


def _cellular_active_apn(cellular: dict) -> str | None:
    """Return the APN configured on the active SIM slot."""
    slot = _cellular_active_sim_slot(cellular)
    if slot:
        return cellular.get("sim", {}).get(slot, {}).get("apn")
    return None


CELLULAR_SENSOR_TYPES: tuple[PeplinkSensorEntityDescription, ...] = (
    PeplinkSensorEntityDescription(
        key="cellular_network",
        name="Network Type",
        icon="mdi:signal-5g",
        value_fn=lambda c: c.get("network"),
    ),
    PeplinkSensorEntityDescription(
        key="cellular_technology",
        name="Data Technology",
        icon="mdi:transmission-tower",
        value_fn=lambda c: c.get("dataTechnology"),
    ),
    PeplinkSensorEntityDescription(
        key="cellular_carrier",
        name="Carrier",
        icon="mdi:sim",
        value_fn=lambda c: c.get("carrier", {}).get("name"),
    ),
    PeplinkSensorEntityDescription(
        key="cellular_signal_level",
        name="Signal Level",
        icon="mdi:signal",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda c: c.get("signalLevel"),
    ),
    PeplinkSensorEntityDescription(
        key="cellular_sinr",
        name="SINR",
        icon="mdi:sine-wave",
        native_unit_of_measurement="dB",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda c: _cellular_primary_signal(c).get("sinr"),
    ),
    PeplinkSensorEntityDescription(
        key="cellular_rsrp",
        name="RSRP",
        native_unit_of_measurement="dBm",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda c: _cellular_primary_signal(c).get("rsrp"),
    ),
    PeplinkSensorEntityDescription(
        key="cellular_rsrq",
        name="RSRQ",
        icon="mdi:signal-cellular-outline",
        native_unit_of_measurement="dB",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda c: _cellular_primary_signal(c).get("rsrq"),
    ),
    PeplinkSensorEntityDescription(
        key="cellular_primary_band",
        name="Primary Band",
        icon="mdi:radio-tower",
        value_fn=_cellular_primary_band_name,
    ),
    PeplinkSensorEntityDescription(
        key="cellular_active_sim",
        name="Active SIM Slot",
        icon="mdi:sim",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_cellular_active_sim_slot,
    ),
    PeplinkSensorEntityDescription(
        key="cellular_apn",
        name="APN",
        icon="mdi:web",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_cellular_active_apn,
    ),
    PeplinkSensorEntityDescription(
        key="cellular_modem_model",
        name="Modem Model",
        icon="mdi:chip",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda c: c.get("model"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Peplink sensors."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]["coordinator"]

    entities = []

    # Add system sensors
    thermal_sensors = coordinator.data.get("thermal_sensors", {})
    if thermal_sensors and thermal_sensors.get("sensors"):
        sensor = thermal_sensors["sensors"][0]  # Only one sensor
        for description in SENSOR_TYPES:
            if description.key in ["system_temperature", "system_temperature_threshold"]:
                entities.append(
                    PeplinkSensor(
                        coordinator=coordinator,
                        description=description,
                        sensor_data=sensor,
                    )
                )

    # Add system-level bandwidth sensors
    if coordinator.data.get("traffic_stats", {}).get("stats"):
        raw_traffic_data = coordinator.data["traffic_stats"]["stats"]
        # Create system download/upload sensors
        for description in SENSOR_TYPES:
            if description.key in ["system_download_rate", "system_upload_rate"]:
                # Prepare system-level traffic data
                system_traffic_data = {
                    "rx_rate": 0,
                    "tx_rate": 0,
                }
                # Sum up all WAN interfaces data
                for wan in raw_traffic_data:
                    system_traffic_data["rx_rate"] += wan.get("rx_rate", 0)
                    system_traffic_data["tx_rate"] += wan.get("tx_rate", 0)
                
                entities.append(
                    PeplinkSensor(
                        coordinator=coordinator,
                        description=description,
                        sensor_data=system_traffic_data,
                    )
                )

    # Add device info sensors
    device_info = coordinator.data.get("device_info", {}).get("device_info", {})
    if device_info:
        for description in SENSOR_TYPES:
            if description.key.startswith("device_"):
                entities.append(
                    PeplinkSensor(
                        coordinator=coordinator,
                        description=description,
                        sensor_data=device_info,
                    )
                )

    # Add fan sensors
    if coordinator.data.get("fan_speeds", {}).get("fans"):
        fans = coordinator.data["fan_speeds"]["fans"]
        for fan_num, fan in enumerate(fans, 1):
            # Dynamically create a fan speed sensor for each fan
            fan_speed_description = PeplinkSensorEntityDescription(
                key=f"fan_{fan_num}_speed",
                translation_key=None,
                name=f"Fan {fan_num} Speed",
                native_unit_of_measurement=REVOLUTIONS_PER_MINUTE,
                device_class=None,
                state_class=SensorStateClass.MEASUREMENT,
                entity_category=EntityCategory.DIAGNOSTIC,
                icon="mdi:fan",
                value_fn=lambda x: x.get("speed"),
            )
            entities.append(
                PeplinkSensor(
                    coordinator=coordinator,
                    description=fan_speed_description,
                    sensor_data=fan,
                )
            )

    # Add WAN sensors — drive off wan_status.connection so entities exist for all
    # known WANs at setup time, not just those currently active in traffic stats.
    # This ensures sensors appear immediately when a WAN interface comes online
    # without requiring an integration reload.
    wan_connections = coordinator.data.get("wan_status", {}).get("connection", [])

    # Build a lookup of current traffic stats keyed by wan_id
    traffic_by_id: dict[str, dict] = {
        str(s["wan_id"]): s
        for s in coordinator.data.get("traffic_stats", {}).get("stats", [])
    }

    for wan_connection in wan_connections:
        wan_id = str(wan_connection.get("id", ""))
        if not wan_id:
            continue

        device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_wan{wan_id}")},
            manufacturer="Peplink",
            model="WAN Connection",
            name=f"{coordinator.device_name or 'Peplink'} WAN{wan_id}",
            **via_kwargs(coordinator.hass, coordinator.config_entry.entry_id),
        )

        # Traffic rate sensors — initial_data is empty when WAN is not yet active;
        # native_value looks up live data from traffic_stats on each poll.
        wan_traffic = traffic_by_id.get(wan_id, {})
        for description in SENSOR_TYPES:
            if description.key in ["wan_download_rate", "wan_upload_rate"]:
                sensor_description = PeplinkSensorEntityDescription(
                    key=description.key.replace("wan_", ""),
                    translation_key=description.translation_key,
                    name=description.name,
                    native_unit_of_measurement=description.native_unit_of_measurement,
                    device_class=description.device_class,
                    state_class=description.state_class,
                    icon=description.icon,
                    value_fn=description.value_fn,
                )
                entities.append(
                    PeplinkWANSensor(
                        coordinator=coordinator,
                        description=sensor_description,
                        sensor_data=wan_traffic,
                        device_info=device_info,
                        wan_id=wan_id,
                    )
                )

        # Connection message sensor
        message_description = PeplinkSensorEntityDescription(
            key="message",
            translation_key=None,
            name="Message",
            native_unit_of_measurement=None,
            device_class=None,
            state_class=None,
            value_fn=lambda x: x.get("message"),
            icon="mdi:network",
        )
        entities.append(
            PeplinkWANSensor(
                coordinator=coordinator,
                description=message_description,
                sensor_data=wan_connection,
                device_info=device_info,
                wan_id=wan_id,
            )
        )

        # All other wan_* sensors (type, name, ip, etc.)
        for description in SENSOR_TYPES:
            if description.key.startswith("wan_") and description.key not in [
                "wan_download_rate", "wan_upload_rate", "wan_message", "wan_uptime", "wan_up_since"
            ]:
                sensor_description = PeplinkSensorEntityDescription(
                    key=description.key.replace("wan_", ""),
                    translation_key=description.translation_key,
                    name=description.name,
                    native_unit_of_measurement=description.native_unit_of_measurement,
                    device_class=description.device_class,
                    state_class=description.state_class,
                    icon=description.icon,
                    value_fn=description.value_fn,
                )
                entities.append(
                    PeplinkWANSensor(
                        coordinator=coordinator,
                        description=sensor_description,
                        sensor_data=wan_connection,
                        device_info=device_info,
                        wan_id=wan_id,
                    )
                )

        # Up Since sensor — uptime field is present for all WANs (0 when offline)
        if "uptime" in wan_connection:
            uptime_description = next(
                (d for d in SENSOR_TYPES if d.key == "wan_up_since"), None
            )
            if uptime_description:
                sensor_description = PeplinkSensorEntityDescription(
                    key=uptime_description.key.replace("wan_", ""),
                    translation_key=uptime_description.translation_key,
                    name=uptime_description.name,
                    native_unit_of_measurement=uptime_description.native_unit_of_measurement,
                    device_class=uptime_description.device_class,
                    state_class=uptime_description.state_class,
                    icon=uptime_description.icon,
                    value_fn=uptime_description.value_fn,
                )
                entities.append(
                    PeplinkWANSensor(
                        coordinator=coordinator,
                        description=sensor_description,
                        sensor_data=wan_connection,
                        device_info=device_info,
                        wan_id=wan_id,
                    )
                )

    # Add SpeedFusion Connect / PepVPN peer sensors
    pepvpn_status = coordinator.data.get("pepvpn_status", {})
    pepvpn_peers = pepvpn_status.get("peers", [])

    device_name_prefix = coordinator.device_name or f"Peplink {coordinator.host}"

    # Build parent device per unique profile_id.
    # profileId >= 60000 is a virtual SFC profile; lower IDs are real PepVPN profiles.
    # SFC profiles use a stable "_sfc" identifier so the device persists even when no
    # tunnels are active and the quota sensors always have a home.
    _pepvpn_parent_devices: dict[str, DeviceInfo] = {}
    _pepvpn_parent_device_ids: dict[str, str] = {}
    for peer in pepvpn_peers:
        pid = peer.get("profile_id", "")
        if pid and pid not in _pepvpn_parent_devices:
            try:
                is_sfc = int(pid) >= 60000
            except ValueError:
                is_sfc = False
            parent_id = (
                f"{coordinator.config_entry.entry_id}_sfc"
                if is_sfc
                else f"{coordinator.config_entry.entry_id}_pepvpn_profile_{pid}"
            )
            _pepvpn_parent_device_ids[pid] = parent_id
            ensure_device(
                hass,
                coordinator.config_entry.entry_id,
                parent_id,
                coordinator.config_entry.entry_id,
                manufacturer="Peplink",
                model="SpeedFusion Connect" if is_sfc else "SpeedFusion VPN Profile",
                name=f"{device_name_prefix} SpeedFusion Connect" if is_sfc else f"{device_name_prefix} VPN Profile {pid}",
            )
            _pepvpn_parent_devices[pid] = DeviceInfo(
                identifiers={(DOMAIN, parent_id)},
                manufacturer="Peplink",
                model="SpeedFusion Connect" if is_sfc else "SpeedFusion VPN Profile",
                name=f"{device_name_prefix} SpeedFusion Connect" if is_sfc else f"{device_name_prefix} VPN Profile {pid}",
                **via_kwargs(coordinator.hass, coordinator.config_entry.entry_id),
            )

    for peer in pepvpn_peers:
        peer_id = peer["peer_id"]
        profile_id = peer["profile_id"]
        peer_name = peer.get("name") or peer.get("serial_number") or f"Peer {peer_id}"
        parent_device = _pepvpn_parent_devices.get(profile_id)

        peer_device = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_pepvpn_peer_{peer_id}")},
            manufacturer="Peplink",
            model="SpeedFusion Connect Peer",
            name=f"{device_name_prefix} {peer_name}",
            **via_kwargs(hass, _pepvpn_parent_device_ids[profile_id] if parent_device else coordinator.config_entry.entry_id),
        )

        for key, name, icon in [
            ("status", "Status", "mdi:vpn"),
            ("type", "Type", "mdi:information-outline"),
            ("wan_smoothing", "WAN Smoothing", "mdi:sine-wave"),
        ]:
            entities.append(
                PeplinkPepVPNPeerSensor(
                    coordinator=coordinator,
                    description=PeplinkSensorEntityDescription(
                        key=f"pepvpn_peer_{peer_id}_{key}",
                        name=name,
                        icon=icon,
                        value_fn=lambda p, k=key: p.get(k),
                    ),
                    peer_id=peer_id,
                    device_info=peer_device,
                )
            )

        for field, name, icon in [
            ("bandwidth_limit_upload", "Bandwidth Limit Upload", "mdi:upload"),
            ("bandwidth_limit_download", "Bandwidth Limit Download", "mdi:download"),
        ]:
            entities.append(
                PeplinkPepVPNPeerSensor(
                    coordinator=coordinator,
                    description=PeplinkSensorEntityDescription(
                        key=f"pepvpn_peer_{peer_id}_{field}",
                        name=name,
                        native_unit_of_measurement=UnitOfDataRate.KILOBITS_PER_SECOND,
                        device_class=SensorDeviceClass.DATA_RATE,
                        state_class=SensorStateClass.MEASUREMENT,
                        icon=icon,
                        value_fn=lambda p, f=field: p.get(f),
                    ),
                    peer_id=peer_id,
                    device_info=peer_device,
                )
            )

        # Tunnel sensors per WAN link
        tunnel_info = pepvpn_status.get("tunnels", {}).get(peer_id, {})
        for wan_link in tunnel_info.get("wan_links", []):
            conn_id = wan_link["conn_id"]
            wan_label = wan_link.get("name", f"WAN {conn_id}")

            for field, name, unit, icon, state_cls, dev_cls in [
                ("state", "State", None, "mdi:transit-connection-variant", None, None),
                ("rtt", "RTT", "ms", "mdi:timer-outline", SensorStateClass.MEASUREMENT, None),
                ("rx_rate", "Download", UnitOfDataRate.KILOBITS_PER_SECOND, "mdi:arrow-down", SensorStateClass.MEASUREMENT, SensorDeviceClass.DATA_RATE),
                ("tx_rate", "Upload", UnitOfDataRate.KILOBITS_PER_SECOND, "mdi:arrow-up", SensorStateClass.MEASUREMENT, SensorDeviceClass.DATA_RATE),
                ("loss", "Loss", None, "mdi:alert-circle-outline", SensorStateClass.MEASUREMENT, None),
            ]:
                entities.append(
                    PeplinkPepVPNTunnelSensor(
                        coordinator=coordinator,
                        description=PeplinkSensorEntityDescription(
                            key=f"pepvpn_peer_{peer_id}_wan_{conn_id}_{field}",
                            name=f"{wan_label} {name}",
                            native_unit_of_measurement=unit,
                            state_class=state_cls,
                            device_class=dev_cls,
                            icon=icon,
                            value_fn=lambda wl, f=field: wl.get(f),
                        ),
                        peer_id=peer_id,
                        conn_id=conn_id,
                        device_info=peer_device,
                    )
                )

    # Add GPS location sensors
    location_info = coordinator.data.get("location_info", {})
    has_gps = location_info.get("gps", False)
    _LOGGER.debug("GPS capability check: %s (has_gps=%s)", location_info, has_gps)
    
    if has_gps:
        location_data = location_info.get("location", {})
        if location_data:
            for description in SENSOR_TYPES:
                if description.key in ["heading", "speed", "altitude", "gps_pdop", "gps_fix_age"]:
                    entities.append(
                        PeplinkSensor(
                            coordinator=coordinator,
                            description=description,
                            sensor_data=location_data,
                        )
                    )
            _LOGGER.debug("Added GPS sensors for heading, speed, altitude, pdop, and fix age")
        else:
            _LOGGER.debug("Router has GPS capability but no valid location data")
    else:
        _LOGGER.debug("Router does not have GPS capability - skipping GPS sensors")

    # Add cellular WAN sensors for any WAN connection with a cellular sub-object
    for wan_connection in wan_connections:
        wan_id = str(wan_connection.get("id", ""))
        if not wan_id:
            continue
        cellular = wan_connection.get("cellular")
        if not cellular:
            continue

        wan_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_wan{wan_id}")},
            manufacturer="Peplink",
            model="WAN Connection",
            name=f"{coordinator.device_name or 'Peplink'} WAN{wan_id}",
            **via_kwargs(coordinator.hass, coordinator.config_entry.entry_id),
        )
        for description in CELLULAR_SENSOR_TYPES:
            entities.append(
                CellularWANSensor(
                    coordinator=coordinator,
                    description=description,
                    wan_id=wan_id,
                    device_info=wan_device_info,
                )
            )
        entities.append(CellularSecondaryBandsSensor(coordinator, wan_id, wan_device_info))
        _LOGGER.debug("Added cellular sensors for WAN %s", wan_id)

    # Add health check reliability sensors
    wan_health_check = coordinator.data.get("wan_health_check", {})
    for wan_id, hc_data in wan_health_check.items():
        wan_name = hc_data.get("name", f"WAN {wan_id}")
        device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_wan{wan_id}")},
            manufacturer="Peplink",
            model="WAN Connection",
            name=f"{coordinator.device_name or 'Peplink'} WAN{wan_id}",
            **via_kwargs(coordinator.hass, coordinator.config_entry.entry_id),
        )
        entities.append(WanHealthCheckReliabilitySensor(coordinator, wan_id, wan_name, device_info))

    # Add per-SSID (VAP) sensors
    device_name_prefix = coordinator.device_name or f"Peplink {coordinator.host}"
    vap_summary = coordinator.data.get("vap_summary", {})
    for vap_id, vap_data in vap_summary.items():
        ssid = vap_data.get("ssid", f"VAP {vap_id}")
        vap_device = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_vap{vap_id}")},
            manufacturer="Peplink",
            model="Wi-Fi SSID",
            name=f"{device_name_prefix} {ssid}",
            **via_kwargs(coordinator.hass, coordinator.config_entry.entry_id),
        )
        entities.extend([
            VapClientCountSensor(coordinator, vap_id, vap_device),
            VapApCountSensor(coordinator, vap_id, vap_device),
            VapDownloadRateSensor(coordinator, vap_id, vap_device),
            VapUploadRateSensor(coordinator, vap_id, vap_device),
            VapSecuritySensor(coordinator, vap_id, vap_device),
        ])

    # Add per-band AP radio sensors (local AP only → main router device)
    router_device = DeviceInfo(identifiers={(DOMAIN, coordinator.config_entry.entry_id)})
    ap_radio = coordinator.data.get("ap_radio", {})
    for ap_id, ap_data in ap_radio.items():
        if not ap_data.get("is_local_ap"):
            continue
        for band in ap_data.get("channel_info", {}).keys():
            entities.extend([
                ApRadioChUtilSensor(coordinator, ap_id, band, router_device),
                ApRadioChannelSensor(coordinator, ap_id, band, router_device),
                ApRadioClientsSensor(coordinator, ap_id, band, router_device),
                ApRadioNearbyApSensor(coordinator, ap_id, band, router_device),
                ApRadioNearbyDeviceSensor(coordinator, ap_id, band, router_device),
                ApRadioTxPowerSensor(coordinator, ap_id, band, router_device),
            ])

    # Add average RSSI sensors per band (derived from wifi_clients data)
    wifi_clients = coordinator.data.get("wifi_clients", {})
    present_bands: set[str] = set()
    for client in wifi_clients.values():
        band = _freq_to_band(client.get("freq", 0))
        if band:
            present_bands.add(band)
    for band in present_bands:
        entities.append(BandAvgRssiSensor(coordinator, band, router_device))

    # Add SFC data allowance sensors (only when device has an active SFC profile).
    # Always use the stable _sfc sub-device so the sensors persist when no tunnels are active.
    sfc_quota = coordinator.data.get("sfc_quota", {})
    if sfc_quota.get("has_profile") and sfc_quota.get("quota_mb") is not None:
        sfc_device = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_sfc")},
            manufacturer="Peplink",
            model="SpeedFusion Connect",
            name=f"{device_name_prefix} SpeedFusion Connect",
            **via_kwargs(coordinator.hass, coordinator.config_entry.entry_id),
        )
        entities.extend([
            SfcDataAllowanceSensor(coordinator, sfc_device),
            SfcExpiryDateSensor(coordinator, sfc_device),
        ])

    # Add all entities
    async_add_entities(entities)


class PeplinkSensor(CoordinatorEntity, SensorEntity):
    """Implementation of a Peplink sensor."""

    entity_description: PeplinkSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PeplinkDataUpdateCoordinator,
        description: PeplinkSensorEntityDescription,
        sensor_data: dict[str, Any],
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)

        self.entity_description = description
        self._sensor_data_key = None
        self._sensor_data_id = None
        
        # Store identifiers to find data in coordinator updates
        if description.key.startswith("system_temperature"):
            self._sensor_data_key = "thermal_sensors"
            self._sensor_data_id = "System"  # System temperature sensor name
        elif description.key.startswith("fan_"):
            self._sensor_data_key = "fan_speeds"
            # Extract fan number from key (e.g., fan_1_speed -> 1)
            try:
                self._sensor_data_id = description.key.split("_")[1]
            except (IndexError, ValueError):
                self._sensor_data_id = None
        elif description.key.startswith("device_"):
            self._sensor_data_key = "device_info"
        elif description.key in ["heading", "speed", "altitude", "gps_pdop", "gps_fix_age"]:
            self._sensor_data_key = "location_info"
            
        # Keep a reference to the initial data as fallback
        self._initial_sensor_data = sensor_data
        
        # Use IP address as the prefix for consistent entity IDs
        self._attr_unique_id = f"{coordinator.host}_{description.key}"
        
        # Use the device name from API if available, otherwise fallback to IP
        device_name = coordinator.device_name or f"Peplink {coordinator.host}"
        
        # Create model string with available info
        model_string = coordinator.model or "Router"
        if coordinator.product_code and coordinator.hardware_revision:
            model_string = f"{model_string} ({coordinator.product_code} HW {coordinator.hardware_revision})"
        elif coordinator.product_code:
            model_string = f"{model_string} ({coordinator.product_code})"
        elif coordinator.hardware_revision:
            model_string = f"{model_string} (HW {coordinator.hardware_revision})"
        
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.config_entry.entry_id)},
            manufacturer="Peplink",
            model=model_string,
            name=device_name,
            sw_version=coordinator.firmware,
        )
        # Set custom icon if provided
        if description.icon:
            self._attr_icon = description.icon

    @property
    def native_value(self) -> StateType:
        """Return the state of the sensor."""
        value = None
        
        if self.coordinator.data:
            # Handle location data differently
            if self.entity_description.key in ["heading", "speed", "altitude", "gps_pdop", "gps_fix_age"]:
                location_data = self.coordinator.data.get("location_info", {}).get("location", {})
                if location_data and self.entity_description.value_fn:
                    value = self.entity_description.value_fn(location_data)
            # Handle system-level bandwidth sensors
            elif self.entity_description.key.startswith("system_") and self.entity_description.key in ["system_download_rate", "system_upload_rate"]:
                raw_traffic_data = self.coordinator.data.get("traffic_stats", {}).get("stats", [])
                if raw_traffic_data and self.entity_description.value_fn:
                    # Prepare system-level traffic data
                    system_traffic_data = {
                        "rx_rate": 0,
                        "tx_rate": 0,
                    }
                    # Sum up all WAN interfaces data
                    for wan in raw_traffic_data:
                        system_traffic_data["rx_rate"] += wan.get("rx_rate", 0)
                        system_traffic_data["tx_rate"] += wan.get("tx_rate", 0)

                    value = self.entity_description.value_fn(system_traffic_data)
            # Check if we need to extract from a specific data category
            elif self._sensor_data_key:
                # Handle thermal sensors
                if self._sensor_data_key == "thermal_sensors":
                    sensors = self.coordinator.data.get("thermal_sensors", {}).get("sensors", [])
                    for sensor in sensors:
                        if sensor.get("name") == self._sensor_data_id:
                            if self.entity_description.value_fn:
                                value = self.entity_description.value_fn(sensor)
                            break
                # Handle fan speeds
                elif self._sensor_data_key == "fan_speeds":
                    fans = self.coordinator.data.get("fan_speeds", {}).get("fans", [])
                    for i, fan in enumerate(fans, 1):
                        if str(i) == str(self._sensor_data_id):
                            if self.entity_description.value_fn:
                                value = self.entity_description.value_fn(fan)
                            break
                # Handle device info
                elif self._sensor_data_key == "device_info":
                    device_info = self.coordinator.data.get("device_info", {})
                    if device_info and self.entity_description.value_fn:
                        value = self.entity_description.value_fn(device_info)
            # Handle sensors with no specific data category
            elif self.entity_description.value_fn:
                value = self.entity_description.value_fn(self._initial_sensor_data)
        
        # Fallback to initial data if no value found
        if value is None and self.entity_description.value_fn:
            value = self.entity_description.value_fn(self._initial_sensor_data)
            
        return value


class PeplinkWANSensor(CoordinatorEntity, SensorEntity):
    """Implementation of a Peplink WAN sensor."""

    entity_description: PeplinkSensorEntityDescription
    _attr_has_entity_name = True
    _attr_force_update = False  # Don't force state updates when value hasn't changed

    def __init__(
        self,
        coordinator: PeplinkDataUpdateCoordinator,
        description: PeplinkSensorEntityDescription,
        sensor_data: dict[str, Any],
        device_info: DeviceInfo,
        wan_id: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)

        self.entity_description = description
        self._wan_id = wan_id
        # Keep reference to initial data
        self._initial_sensor_data = sensor_data
        
        # Use device name as the prefix for consistent entity IDs
        # Add version suffix for wan_up_since to force recreation with caching support
        base_unique_id = f"{coordinator.device_name or coordinator.host}_wan{wan_id}_{description.key}"
        if description.key == "up_since":
            self._attr_unique_id = f"{base_unique_id}_v2"
        else:
            self._attr_unique_id = base_unique_id
        
        # Use the device name from API if available, otherwise fallback to IP
        device_name = coordinator.device_name or f"Peplink {coordinator.host}"
        
        self._attr_device_info = device_info
        
        # Add extra attributes for IP sensor
        self._extra_attrs = {}
        if description.key == "ip" and sensor_data:
            self._extra_attrs = {
                "gateway": sensor_data.get("gateway"),
                "dns": sensor_data.get("dns", []),
                "mask": sensor_data.get("mask"),
            }
        
        # Cache for wan_up_since to prevent constant updates
        self._cached_up_since = None
        self._cached_up_since_iso = None  # Store ISO string for comparison
        self._cached_rounded_uptime = None
            
        # Set custom icon if provided
        if description.icon:
            self._attr_icon = description.icon

    @property
    def native_value(self):
        """Return the state of the sensor."""
        # Special handling for wan_up_since to prevent constant updates
        # This must come BEFORE the value_fn check since wan_up_since has value_fn=None
        if self.entity_description.key == "up_since":
            # Get current uptime
            current_uptime = None
            if self.coordinator.data:
                try:
                    wan_status = self.coordinator.data.get("wan_status", {})
                    connections = wan_status.get("connection", [])
                    for connection in connections:
                        if str(connection.get("id", "")) == self._wan_id:
                            current_uptime = connection.get("uptime")
                            break
                except Exception as e:
                    _LOGGER.error(
                        "WAN %s up_since: Exception getting uptime: %s",
                        self._wan_id,
                        e,
                        exc_info=True
                    )
            
            # Fallback to initial data if not found
            if current_uptime is None:
                current_uptime = self._initial_sensor_data.get("uptime")
            
            # If we have uptime, calculate rounded value
            if current_uptime is not None:
                # Round to nearest 30 minutes (1800 seconds)
                rounded_uptime = (current_uptime // 1800) * 1800
                
                # Only recalculate timestamp if rounded uptime changed
                if rounded_uptime != self._cached_rounded_uptime:
                    # Calculate timestamp ONCE and cache it
                    new_timestamp = dt_util.utcnow().replace(microsecond=0) - datetime.timedelta(
                        seconds=rounded_uptime
                    )
                    new_timestamp_iso = new_timestamp.isoformat()
                    
                    _LOGGER.debug(
                        "WAN %s up_since: Rounded uptime changed from %s to %s, new timestamp %s",
                        self._wan_id,
                        self._cached_rounded_uptime,
                        rounded_uptime,
                        new_timestamp_iso
                    )
                    
                    self._cached_rounded_uptime = rounded_uptime
                    self._cached_up_since = new_timestamp
                    self._cached_up_since_iso = new_timestamp_iso
                else:
                    _LOGGER.debug(
                        "WAN %s up_since: Rounded uptime unchanged (%s), returning cached timestamp %s (id=%s)",
                        self._wan_id,
                        rounded_uptime,
                        self._cached_up_since_iso,
                        id(self._cached_up_since)
                    )
                
                return self._cached_up_since
            
            return None

        # For all other sensors, check if value_fn exists
        if self.entity_description.value_fn is None:
            return None

        # Check if we're dealing with traffic rate sensors
        is_traffic_sensor = self.entity_description.key in ["download_rate", "upload_rate"]
        
        if self.coordinator.data:
            try:
                if is_traffic_sensor:
                    # For traffic sensors, get data from traffic_stats
                    stats = self.coordinator.data.get("traffic_stats", {}).get("stats", [])
                    for stat in stats:
                        if str(stat.get("wan_id", "")) == self._wan_id:
                            return self.entity_description.value_fn(stat)
                else:
                    # For other WAN sensors, get data from wan_status
                    wan_status = self.coordinator.data.get("wan_status", {})
                    connections = wan_status.get("connection", [])  # Use the correct key based on setup_entry
                    
                    for connection in connections:
                        if str(connection.get("id", "")) == self._wan_id:
                            # Update extra attributes if needed
                            if self.entity_description.key == "ip":
                                self._extra_attrs = {
                                    "gateway": connection.get("gateway"),
                                    "dns": connection.get("dns", []),
                                    "mask": connection.get("mask"),
                                }
                            
                            return self.entity_description.value_fn(connection)
            except Exception:
                # If anything goes wrong, fall back to initial data
                pass
        
        # Fall back to initial sensor data
        return self.entity_description.value_fn(self._initial_sensor_data)
        
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return entity specific state attributes."""
        return self._extra_attrs


class CellularSecondaryBandsSensor(CoordinatorEntity, SensorEntity):
    """Sensor reporting secondary CA band count; band details in extra_state_attributes."""

    _attr_has_entity_name = True
    _attr_name = "Secondary CA Bands"
    _attr_icon = "mdi:layers-plus"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: PeplinkDataUpdateCoordinator, wan_id: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator)
        self._wan_id = wan_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_wan{wan_id}_cellular_secondary_bands"
        self._attr_device_info = device_info

    def _cellular_data(self) -> dict:
        for conn in self.coordinator.data.get("wan_status", {}).get("connection", []):
            if str(conn.get("id", "")) == self._wan_id:
                return conn.get("cellular", {})
        return {}

    def _secondary_bands(self) -> list[dict]:
        cellular = self._cellular_data()
        try:
            return cellular.get("rat", [{}])[0].get("band", [])[1:]
        except (IndexError, TypeError):
            return []

    @property
    def native_value(self) -> int:
        return len(self._secondary_bands())

    @property
    def extra_state_attributes(self) -> dict:
        attrs: dict = {}
        for i, band in enumerate(self._secondary_bands(), 1):
            p = f"band_{i}"
            attrs[f"{p}_name"] = band.get("name")
            attrs[f"{p}_channel_width"] = band.get("channelWidth")
            attrs[f"{p}_channel"] = band.get("channel")
            attrs[f"{p}_pci"] = band.get("pci")
        return attrs

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and bool(self._cellular_data())


class CellularWANSensor(CoordinatorEntity, SensorEntity):
    """Sensor for cellular-specific WAN data (signal quality, carrier, technology)."""

    entity_description: PeplinkSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PeplinkDataUpdateCoordinator,
        description: PeplinkSensorEntityDescription,
        wan_id: str,
        device_info: DeviceInfo,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._wan_id = wan_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_wan{wan_id}_{description.key}"
        self._attr_device_info = device_info
        if description.icon:
            self._attr_icon = description.icon

    def _cellular_data(self) -> dict:
        for conn in self.coordinator.data.get("wan_status", {}).get("connection", []):
            if str(conn.get("id", "")) == self._wan_id:
                return conn.get("cellular", {})
        return {}

    @property
    def native_value(self) -> StateType:
        cellular = self._cellular_data()
        if cellular and self.entity_description.value_fn:
            return self.entity_description.value_fn(cellular)
        return None

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and bool(self._cellular_data())


class PeplinkPepVPNProfileSensor(CoordinatorEntity, SensorEntity):
    """Sensor for a PepVPN profile."""

    entity_description: PeplinkSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PeplinkDataUpdateCoordinator,
        description: PeplinkSensorEntityDescription,
        profile_id: str,
        device_info: DeviceInfo,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._profile_id = profile_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{description.key}"
        self._attr_device_info = device_info
        if description.icon:
            self._attr_icon = description.icon

    def _current_profile(self) -> dict | None:
        for profile in self.coordinator.data.get("pepvpn_status", {}).get("profiles", []):
            if profile["id"] == self._profile_id:
                return profile
        return None

    @property
    def native_value(self):
        profile = self._current_profile()
        if profile and self.entity_description.value_fn:
            return self.entity_description.value_fn(profile)
        return None


class PeplinkPepVPNPeerSensor(CoordinatorEntity, SensorEntity):
    """Sensor for a PepVPN peer."""

    entity_description: PeplinkSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PeplinkDataUpdateCoordinator,
        description: PeplinkSensorEntityDescription,
        peer_id: str,
        device_info: DeviceInfo,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._peer_id = peer_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{description.key}"
        self._attr_device_info = device_info
        if description.icon:
            self._attr_icon = description.icon

    def _current_peer(self) -> dict | None:
        for peer in self.coordinator.data.get("pepvpn_status", {}).get("peers", []):
            if peer["peer_id"] == self._peer_id:
                return peer
        return None

    @property
    def native_value(self):
        peer = self._current_peer()
        if peer and self.entity_description.value_fn:
            return self.entity_description.value_fn(peer)
        return None


class PeplinkPepVPNTunnelSensor(CoordinatorEntity, SensorEntity):
    """Sensor for a PepVPN tunnel WAN link stat."""

    entity_description: PeplinkSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PeplinkDataUpdateCoordinator,
        description: PeplinkSensorEntityDescription,
        peer_id: str,
        conn_id: str,
        device_info: DeviceInfo,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._peer_id = peer_id
        self._conn_id = conn_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{description.key}"
        self._attr_device_info = device_info
        if description.icon:
            self._attr_icon = description.icon

    def _current_wan_link(self) -> dict | None:
        tunnel = self.coordinator.data.get("pepvpn_status", {}).get("tunnels", {}).get(self._peer_id, {})
        for wan_link in tunnel.get("wan_links", []):
            if wan_link["conn_id"] == self._conn_id:
                return wan_link
        return None

    @property
    def native_value(self):
        wan_link = self._current_wan_link()
        if wan_link and self.entity_description.value_fn:
            return self.entity_description.value_fn(wan_link)
        return None


def _translate_wan_type(wan_type: str) -> str:
    """Translate WAN type to more user-friendly format."""
    if not wan_type:
        return None
        
    type_map = {
        "modem": "Modem",
        "wireless": "Wireless",
        "gobi": "Cellular",
        "cellular": "Cellular",
        "ipsec": "IPSec VPN",
        "adsl": "ADSL",
        "wifi": "WiFi",
        "ethernet": "Ethernet"
    }
    
    return type_map.get(wan_type.lower(), wan_type)


class WanHealthCheckReliabilitySensor(CoordinatorEntity, SensorEntity):
    """Sensor showing percentage of recent WAN health check probes that passed."""

    _attr_has_entity_name = True
    _attr_name = "Health Check Reliability"
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:percent"

    def __init__(self, coordinator, wan_id: str, wan_name: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator)
        self._wan_id = wan_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_wan{wan_id}_hc_reliability"
        self._attr_device_info = device_info

    def _hc_data(self) -> dict:
        return self.coordinator.data.get("wan_health_check", {}).get(self._wan_id, {})

    @property
    def native_value(self) -> float | None:
        h = self._hc_data().get("h", [])
        if not h:
            return None
        return round(sum(h) / len(h) * 100, 1)

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and bool(self._hc_data())


class _VapSensorBase(CoordinatorEntity, SensorEntity):
    """Shared base for all per-SSID (VAP) sensors."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, vap_id: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator)
        self._vap_id = vap_id
        self._attr_device_info = device_info

    def _vap_data(self) -> dict:
        return self.coordinator.data.get("vap_summary", {}).get(self._vap_id, {})

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and bool(self._vap_data())


class VapClientCountSensor(_VapSensorBase):
    """Number of clients connected to this SSID."""

    _attr_name = "Connected Clients"
    _attr_icon = "mdi:account-multiple"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = None

    def __init__(self, coordinator, vap_id: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, vap_id, device_info)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_vap{vap_id}_clients"

    @property
    def native_value(self) -> int | None:
        wifi_clients = self.coordinator.data.get("wifi_clients", {})
        if wifi_clients:
            return sum(
                1 for c in wifi_clients.values()
                if str(c.get("vap_id")) == self._vap_id and c.get("is_assoc", False)
            )
        return self._vap_data().get("station")


class VapApCountSensor(_VapSensorBase):
    """Number of APs broadcasting this SSID."""

    _attr_name = "AP Count"
    _attr_icon = "mdi:access-point"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, vap_id: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, vap_id, device_info)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_vap{vap_id}_ap_count"

    @property
    def native_value(self) -> int | None:
        return self._vap_data().get("ap")


class VapDownloadRateSensor(_VapSensorBase):
    """Current download rate for this SSID in kbps."""

    _attr_name = "Download Rate"
    _attr_icon = "mdi:download"
    _attr_device_class = SensorDeviceClass.DATA_RATE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfDataRate.KILOBITS_PER_SECOND

    def __init__(self, coordinator, vap_id: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, vap_id, device_info)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_vap{vap_id}_download_rate"

    @property
    def native_value(self) -> float | None:
        rx = self._vap_data().get("rx_byte")
        if rx is None:
            return None
        return round(rx / 60 * 8 / 1000, 2)


class VapUploadRateSensor(_VapSensorBase):
    """Current upload rate for this SSID in kbps."""

    _attr_name = "Upload Rate"
    _attr_icon = "mdi:upload"
    _attr_device_class = SensorDeviceClass.DATA_RATE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfDataRate.KILOBITS_PER_SECOND

    def __init__(self, coordinator, vap_id: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, vap_id, device_info)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_vap{vap_id}_upload_rate"

    @property
    def native_value(self) -> float | None:
        tx = self._vap_data().get("tx_byte")
        if tx is None:
            return None
        return round(tx / 60 * 8 / 1000, 2)


class VapSecuritySensor(_VapSensorBase):
    """Security policy configured on this SSID."""

    _attr_name = "Security Policy"
    _attr_icon = "mdi:shield-lock"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, vap_id: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, vap_id, device_info)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_vap{vap_id}_security"

    @property
    def native_value(self) -> str | None:
        return self._vap_data().get("security")


def _band_slug(band: str) -> str:
    """Convert a band label like '2.4 GHz' to a uid-safe slug like '2_4ghz'."""
    return band.lower().replace(" ", "").replace(".", "_")


_FREQ_LABEL_MAP = {
    "2.4ghz": "2.4 GHz",
    "5ghz": "5 GHz",
    "6ghz": "6 GHz",
}


def _freq_to_band(freq) -> str | None:
    """Map a freq field (string label or numeric MHz) to a band label."""
    if isinstance(freq, str):
        return _FREQ_LABEL_MAP.get(freq.lower().replace(" ", ""))
    try:
        f = int(freq)
    except (TypeError, ValueError):
        return None
    if 2400 <= f < 2500:
        return "2.4 GHz"
    if 5000 <= f < 5950:
        return "5 GHz"
    if f >= 5950:
        return "6 GHz"
    return None


class _ApRadioSensorBase(CoordinatorEntity, SensorEntity):
    """Shared base for per-band AP radio sensors."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator, ap_id: str, band: str, device_info: DeviceInfo
    ) -> None:
        super().__init__(coordinator)
        self._ap_id = ap_id
        self._band = band
        self._attr_device_info = device_info

    def _band_data(self) -> dict:
        return (
            self.coordinator.data.get("ap_radio", {})
            .get(self._ap_id, {})
            .get("channel_info", {})
            .get(self._band, {})
        )

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and bool(self._band_data())


class ApRadioChUtilSensor(_ApRadioSensorBase):
    """Channel utilization percentage for one radio band."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_icon = "mdi:wifi-strength-2"

    def __init__(self, coordinator, ap_id: str, band: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, ap_id, band, device_info)
        self._attr_name = f"{band} Channel Utilization"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_ap{ap_id}_{_band_slug(band)}_ch_util"

    @property
    def native_value(self) -> float | None:
        return self._band_data().get("ch_util")


class ApRadioChannelSensor(_ApRadioSensorBase):
    """Active Wi-Fi channel for one radio band."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:sine-wave"

    def __init__(self, coordinator, ap_id: str, band: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, ap_id, band, device_info)
        self._attr_name = f"{band} Channel"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_ap{ap_id}_{_band_slug(band)}_channel"

    @property
    def native_value(self) -> int | None:
        return self._band_data().get("channel")


class ApRadioClientsSensor(_ApRadioSensorBase):
    """Total clients connected on one radio band across all SSIDs."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:account-multiple"

    def __init__(self, coordinator, ap_id: str, band: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, ap_id, band, device_info)
        self._attr_name = f"{band} Clients"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_ap{ap_id}_{_band_slug(band)}_clients"

    @property
    def native_value(self) -> int | None:
        return self._band_data().get("clients")


class ApRadioNearbyApSensor(_ApRadioSensorBase):
    """Number of competing APs visible on this band."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:access-point-network"

    def __init__(self, coordinator, ap_id: str, band: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, ap_id, band, device_info)
        self._attr_name = f"{band} Nearby APs"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_ap{ap_id}_{_band_slug(band)}_nearby_ap"

    @property
    def native_value(self) -> int | None:
        return self._band_data().get("nearby_ap")


class ApRadioNearbyDeviceSensor(_ApRadioSensorBase):
    """Number of total devices visible on this band."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:devices"

    def __init__(self, coordinator, ap_id: str, band: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, ap_id, band, device_info)
        self._attr_name = f"{band} Nearby Devices"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_ap{ap_id}_{_band_slug(band)}_nearby_device"

    @property
    def native_value(self) -> int | None:
        return self._band_data().get("nearby_device")


class ApRadioTxPowerSensor(_ApRadioSensorBase):
    """Transmit power for one radio band in dBm."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "dBm"
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, ap_id: str, band: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator, ap_id, band, device_info)
        self._attr_name = f"{band} Transmit Power"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_ap{ap_id}_{_band_slug(band)}_tx_power"

    @property
    def native_value(self) -> int | None:
        return self._band_data().get("power")


class BandAvgRssiSensor(CoordinatorEntity, SensorEntity):
    """Average RSSI of all connected Wi-Fi clients on a given band."""

    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "dBm"
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_icon = "mdi:wifi-strength-2"

    def __init__(self, coordinator, band: str, device_info: DeviceInfo) -> None:
        super().__init__(coordinator)
        self._band = band
        self._attr_name = f"{band} Average Client RSSI"
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{_band_slug(band)}_avg_rssi"
        self._attr_device_info = device_info

    @property
    def native_value(self) -> float | None:
        clients = self.coordinator.data.get("wifi_clients", {})
        rssi_values = [
            c["rssi"]
            for c in clients.values()
            if c.get("is_assoc") and _freq_to_band(c.get("freq", 0)) == self._band
            and c.get("rssi") is not None
        ]
        if not rssi_values:
            return None
        return round(sum(rssi_values) / len(rssi_values), 1)

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success


class SfcDataAllowanceSensor(CoordinatorEntity, SensorEntity):
    """Remaining SpeedFusion Connect data allowance in GB."""

    _attr_has_entity_name = True
    _attr_name = "SFC Data Allowance"
    _attr_native_unit_of_measurement = UnitOfInformation.GIGABYTES
    _attr_device_class = SensorDeviceClass.DATA_SIZE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:cloud-upload"
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator, device_info: DeviceInfo) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_sfc_data_allowance"
        self._attr_device_info = device_info

    def _sfc(self) -> dict:
        return self.coordinator.data.get("sfc_quota", {})

    @property
    def native_value(self) -> float | None:
        mb = self._sfc().get("quota_mb")
        if mb is None:
            return None
        return round(mb / 1024, 2)

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self._sfc().get("quota_mb") is not None


class SfcExpiryDateSensor(CoordinatorEntity, SensorEntity):
    """SpeedFusion Connect subscription expiry date."""

    _attr_has_entity_name = True
    _attr_name = "SFC Expiry Date"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, coordinator, device_info: DeviceInfo) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_sfc_expiry_date"
        self._attr_device_info = device_info

    def _sfc(self) -> dict:
        return self.coordinator.data.get("sfc_quota", {})

    @property
    def native_value(self) -> datetime.datetime | None:
        expiry = self._sfc().get("expiry")
        if expiry is None:
            return None
        return datetime.datetime.fromtimestamp(expiry, tz=datetime.timezone.utc)

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self._sfc().get("expiry") is not None
