# THIS IS A FORK
This is a fork of the original [ha-peplink-local](https://github.com/weirded/ha-peplink-local) integration developed by [@weirded](https://github.com/weirded)

# Home Assistant Peplink Local Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![GitHub Release][releases-shield]][releases]
[![License][license-shield]](LICENSE)

This custom integration allows you to monitor and track your Peplink router from Home Assistant. It uses the local Peplink API to provide sensors for WAN connections and device tracking capabilities.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sjoerger&repository=ha-peplink-local&category=integration)

## Features

- **Local Communication**: Communicates directly with your Peplink router over your local network
- **WAN Status Sensors**: 
  - Connection Status (connectivity sensor)
  - Download Rate (data rate sensor)
  - Upload Rate (data rate sensor)
  - WAN Type (text sensor)
  - WAN Name (text sensor)
  - WAN IP Address (text sensor)
  - WAN Up Since (timestamp sensor)
- **Router Sensors**:
  - Fan Speed Sensors (speed sensors, dynamically created for each fan)
  - System Temperature (temperature sensor)
  - System Temperature Threshold (temperature sensor) 
  - Serial Number (diagnostic sensor)
  - Device Name (diagnostic sensor)
  - Firmware Version (diagnostic sensor)
- **GPS Tracking** (for GPS-enabled Peplink routers):
  - Device Tracker Entity (for mapping and zone detection)
  - Speed Sensor (meters per second)
  - Altitude Sensor (meters)
  - Heading Sensor (degrees)
  - GPS Accuracy (PDOP) and GPS Fix Age sensors (diagnostic)
- **Cellular WAN** (any WAN with cellular data, including a Peplink 5G Adapter attached via Synergy):
  - Network Type, Data Technology, Carrier, Primary Band
  - Signal Level, SINR (dB), RSRP (dBm), RSRQ (dB)
  - Secondary CA Bands count (band details as attributes)
  - Roaming and Carrier Aggregation binary sensors
  - Active SIM Slot, APN and Modem Model (diagnostic)
- **Wi-Fi AP** (for routers with a built-in AP):
  - AP Enabled binary sensor on the main router device
  - Per-band sensors on the main router device (one set per band: 2.4 GHz / 5 GHz / 6 GHz):
    - Channel Utilization (%)
    - Channel number (diagnostic)
    - Client count across all SSIDs
    - Nearby APs visible on the band (diagnostic)
    - Nearby Devices visible on the band (diagnostic)
    - Transmit Power in dBm (diagnostic)
    - Average Client RSSI in dBm
    - AP Radio Online binary sensor (diagnostic)
  - Per-SSID virtual devices, each with:
    - Active binary sensor (is the SSID broadcasting?)
    - Client Count sensor
    - AP Count sensor (diagnostic)
    - Download Rate / Upload Rate sensors (kbps)
    - Security sensor (diagnostic)
- **Device Tracking**: Tracks client devices connected to your Peplink router
  - This fork differs from the [original integration](https://github.com/weirded/ha-peplink-local) in that clients are detected as home/not_home in Home Assistant
  - Trackers are created only for clients that are online. Clients are matched by MAC address, so a device that rotates its MAC (common on Apple Watch and iPhone) appears as a new tracker the next time it connects
  - A client that goes offline while Home Assistant is running shows as `not_home`; its tracker is removed on the next restart or integration reload and re-created when the client is online again. Trackers you disabled yourself are kept
  - Client trackers are enabled by default (Home Assistant 2026.11 disables scanner entities by default; the integration overrides that)
  - New devices are automatically detected during polling without requiring a restart
  - **Wi-Fi clients** appear under their associated SSID device with additional attributes: RSSI, frequency, Wi-Fi mode, Wi-Fi generation, and SSID name
  - **Ethernet clients** appear under the main router device
- **Traffic Statistics**:
  - WAN Download (data rate sensor)
  - WAN Upload (data rate sensor)
  - Total Download (data rate sensor)
  - Total Upload (data rate sensor)
- **Configurable Polling**: Adjust how frequently the integration polls your router (default: 5 seconds)
- **SpeedFusion Connect / PepVPN**:
  - Automatic detection of SpeedFusion Connect peers (e.g. SFC cloud nodes)
  - Per-peer device with Connection Status (binary), Status, Type, and WAN Smoothing sensors
  - Bandwidth Limit Upload / Download sensors per peer
  - Per-WAN-link tunnel sensors: State, RTT (ms), Download rate (kbit/s), Upload rate (kbit/s), and Loss
  - Virtual "SpeedFusion Connect" parent device groups all SFC peers under the router
- **WAN Interface Controls**:
  - Each WAN interface has a switch to enable/disable the connection
  - Each WAN interface has a priority select: Priority 1 (Highest), Priority 2, Priority 3, Priority 4, or Disabled — controls routing/failover order. Priority 4 is used by Synergy-attached WANs
- **Router Support Controls** (diagnostic switches, shown only when supported by firmware):
  - Watchdog — enable/disable the router watchdog
  - DPI Support — enable/disable the Deep Packet Inspection engine
  - Wi-Fi BSSID Steering — enable/disable BSSID steering for seamless roaming
  - Starlink gRPC Proxy — enable/disable the Starlink gRPC API proxy
  - Bluetooth — enable/disable Bluetooth
  - **5G Adapter only** (shown when the adapter reports support): Cellular TX Boost, Breakout Management, Wi-Fi Monitor, PCI Compliance Mode
- **Port Link Status** (diagnostic binary sensors, one per physical port):
  - LAN port link sensors — shows connected/disconnected per LAN port; uses the port's custom label if set on the router
  - WAN port link sensors — shows physical cable link state, separate from WAN connection/internet status
  - Each sensor includes `speed` (e.g. `1000FD`) and `auto_speed` attributes when the port is linked up

## Requirements

- The router must be accessible on your local network
- Valid admin credentials for your Peplink router
- Peplink firmware version 8.1.1 or higher
- Home Assistant 2026.6.3 or newer (see `hacs.json`). Device links use `via_device_id` where Home Assistant supports it and fall back to the older `via_device` otherwise

## Installation

### HACS Installation (Recommended)

1. Ensure [HACS](https://hacs.xyz/) is installed in your Home Assistant instance
2. Add this repository as a custom repository in HACS:
   - Go to HACS > Integrations > ⋮ > Custom repositories
   - Add `https://github.com/sjoerger/ha-peplink-local` as a repository
   - Select "Integration" as the category
3. Click "Install" on the Peplink Local integration
4. Restart Home Assistant

### Manual Installation

1. Download the latest release from the [GitHub repository](https://github.com/sjoerger/ha-peplink-local)
2. Extract the `custom_components/peplink_local` directory into your Home Assistant's `custom_components` directory
3. Restart Home Assistant

## Configuration

1. Go to **Settings** > **Devices & Services** > **Add Integration**
2. Search for "Peplink Local"
3. Enter the following information:
   - **IP Address**: The IP address of your Peplink router
   - **Username**: Admin username for your Peplink router
   - **Password**: Admin password for your Peplink router
   - **Verify SSL** (optional): Disable this if your router uses a self-signed certificate
   - **Polling Frequency** (optional): How often to poll the router for updates (in seconds, default: 5)
4. Click "Submit"

## GPS Features

The GPS tracking features are automatically enabled when your Peplink router has GPS capabilities. This is particularly useful for mobile routers like MAX Transit or MAX BR1 series with cellular connectivity.

- **Device Tracker**: The router's GPS location will appear on your Home Assistant map and can be used with zones
- **Sensors**: Speed, altitude and heading sensors provide additional data about the router's movement and orientation
- **Accuracy**: GPS accuracy is calculated based on horizontal dilution of precision (HDOP) when available
- **PDOP and Fix Age**: diagnostic sensors reporting position dilution of precision and the age of the last fix

## Peplink 5G Adapter

Cellular sensors appear on any WAN connection that reports cellular data, so they work both on a router with a Synergy-attached 5G Adapter and when the integration is pointed directly at the adapter. The adapter-only switches require connecting to the adapter itself. See [API_CELLULAR_ADAPTER.md](API_CELLULAR_ADAPTER.md) for the adapter API details.

**GPS from a Synergy-attached adapter:** a router without its own GPS receiver (for example a B One) can show the adapter's position by using Peplink's GPS Forwarding on the adapter and the GPS Receiver on the router. The router's receiver only accepts data from the addresses in its allowed-sender list. A carrier-assigned adapter address changes, so a fixed entry stops working; `0.0.0.0/0` works but lets any sender feed the router a location, so make sure the receiver port is not reachable from your WAN side. The router then exposes the GPS Location device tracker and the speed, altitude and heading sensors as usual.

## Contributing

Contributions to improve the integration are welcome! Please feel free to submit a pull request or open an issue on the [GitHub repository](https://github.com/sjoerger/ha-peplink-local).

## License

This project is licensed under the Apache License 2.0 - see the LICENSE file for details.

[releases-shield]: https://img.shields.io/github/release/sjoerger/ha-peplink-local.svg?style=for-the-badge
[releases]: https://github.com/sjoerger/ha-peplink-local/releases
[license-shield]: https://img.shields.io/github/license/sjoerger/ha-peplink-local.svg?style=for-the-badge
