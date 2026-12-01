# Peplink 5G Adapter — API Supplement

This document covers the APIs specific to Peplink cellular adapter products (e.g. `ADP-5GY-T-PRM`, `Pepwave 5G Adapter`).
It supplements the main `API.md` and focuses on **cellular signal data**, **GPS**, and **adapter-specific features**.
All authentication, session handling, and base URL conventions are identical to `API.md`.

---

## Device Detection

Use the `status.system.info` device response to identify adapter products and gate cellular/GPS feature loading.

```
GET /cgi-bin/MANGA/api.cgi?func=status.system.info&infoType=device
```

Example response:
```json
{
  "stat": "ok",
  "response": {
    "device": {
      "serialNumber": "293E-8E73-XXXX",
      "name": "5G_ADP_A672",
      "model": "Pepwave 5G Adapter",
      "productCode": "ADP-5GY-T-PRM",
      "hardwareRevision": "1",
      "firmwareVersion": "2.0.3 build 1035",
      "host": "5g-adp-a672",
      "company": "Pepwave",
      "legal": true
    }
  }
}
```

**Detection logic:**
- `productCode` starting with `"ADP-"` → cellular adapter
- `model` containing `"Adapter"` → cellular adapter
- Alternatively, inspect WAN connections: if all WANs have `type == "cellular"` the device is adapter-only

Adapter products do **not** support: WiFi AP (`cmd.ap` returns `support: false`), Bluetooth (404),
SpeedFusion/PepVPN (code 999), physical LAN/WAN ports (`status.port.lan/wan` return empty `order: []`),
thermal sensors and fan speed (`status.system.info` returns empty `{}`).

---

## Cellular WAN Data

The existing `status.wan.connection` endpoint is extended with a `cellular` sub-object on adapter devices.
This sub-object is present on **any Peplink device** when a WAN connection `type == "cellular"`, but the
5G adapter exposes significantly richer data (dual-band CA, 5G SA, per-band SINR/RSRP/RSRQ).

```
GET /api/status.wan.connection
```
or equivalently:
```
GET /cgi-bin/MANGA/api.cgi?func=status.wan.connection
```

The top-level WAN entry shape is unchanged. The `cellular` key is added when `type == "cellular"`:

### Top-level WAN fields (same as router)

```json
{
  "1": {
    "name": "Cellular",
    "enable": true,
    "locked": false,
    "managementOnly": false,
    "ip": "192.0.0.2",
    "statusLed": "green",
    "message": "Connected to T-Mobile",
    "uptime": 0,
    "type": "cellular",
    "virtualType": "cellular",
    "virtual": false,
    "priority": 1,
    "portId": 1,
    "dns": ["10.177.0.34", "10.177.0.210"],
    "mask": 30,
    "gateway": "192.0.0.1",
    "bandwidthAllowanceMonitor": { "enable": false, "hasSmtp": false },
    "method": "gobi",
    "routingMode": "NAT",
    "mtu": 1428,
    "cellular": { "...": "see below" }
  },
  "order": [1]
}
```

### `cellular` sub-object — full structure

```json
{
  "network": "5G",
  "mobileType": "5G",
  "modulePowerOn": true,

  "sim": {
    "1": {
      "active": true,
      "simCardDetected": true,
      "imsi": "310260XXXXXXXXX",
      "iccid": "8901260XXXXXXXXXXXXXXX",
      "mtn": "1XXXXXXXXXX",
      "autoApn": true,
      "apn": "fast.t-mobile.com",
      "bandwidthAllowanceMonitor": { "enable": false, "hasSmtp": false }
    },
    "2": {
      "active": false,
      "simCardDetected": false,
      "autoApn": true,
      "bandwidthAllowanceMonitor": { "enable": false, "hasSmtp": false }
    },
    "order": [1, 2]
  },

  "roamingStatus": {
    "code": 1,
    "message": "home"
  },

  "carrier": {
    "name": "T-Mobile",
    "country": "United States of America"
  },

  "carrierAggregation": true,
  "signalLevel": 4,

  "dataTechnology": "5G SA",
  "mcc": "310",
  "mnc": "260",

  "cellTower": {
    "cellPlmn": 310260,
    "tac": 5437184
  },

  "rat": [
    {
      "name": "",
      "band": [
        {
          "name": "5G Band n71 (600 MHz)",
          "channel": 124590,
          "pci": 998,
          "channelWidth": "20 MHz",
          "signal": {
            "sinr": 4,
            "rsrp": -111,
            "rsrq": -11
          }
        },
        {
          "name": "5G Band n41 (2500 MHz)",
          "channel": 502110,
          "pci": 610,
          "channelWidth": "90 MHz"
        }
      ]
    }
  ],

  "imei": "86310XXXXXXXXXX",
  "eid": "890330XXXXXXXXXXXXXXXXXXXXXXXX",
  "meid": { "hex": "", "dec": "" },
  "esn": "",

  "manufacturer": "Quectel",
  "model": "RG520N-NA",
  "firmware": "RG520NNADBR03A03M8G",

  "speedfusionConnect5gLte": {
    "active": false,
    "imsi": "...",
    "iccid": "..."
  }
}
```

### Field reference

| Field | Type | Notes |
|---|---|---|
| `network` | string | `"5G"`, `"LTE"`, `"3G"`, `"2G"` — current radio access type |
| `mobileType` | string | Same as `network` |
| `modulePowerOn` | bool | Whether the cellular modem is powered |
| `signalLevel` | int 0–4 | Bar-level signal (4 = strongest) |
| `carrierAggregation` | bool | Whether CA is currently active |
| `dataTechnology` | string | `"5G SA"`, `"5G NSA"`, `"LTE"`, etc. |
| `carrier.name` | string | Operator name |
| `carrier.country` | string | Country of the operator |
| `roamingStatus.code` | int | `1` = home, `2` = roaming |
| `roamingStatus.message` | string | `"home"` or `"roaming"` |
| `mcc` | string | Mobile Country Code |
| `mnc` | string | Mobile Network Code |
| `cellTower.cellPlmn` | int | PLMN (MCC+MNC combined) |
| `cellTower.tac` | int | Tracking Area Code |
| `rat[].band[].name` | string | Human-readable band (e.g. `"5G Band n71 (600 MHz)"`) |
| `rat[].band[].channel` | int | ARFCN / NR-ARFCN channel number |
| `rat[].band[].pci` | int | Physical Cell ID |
| `rat[].band[].channelWidth` | string | e.g. `"20 MHz"`, `"90 MHz"` |
| `rat[].band[].signal.sinr` | int | SINR in dB (only on primary band) |
| `rat[].band[].signal.rsrp` | int | RSRP in dBm (only on primary band) |
| `rat[].band[].signal.rsrq` | int | RSRQ in dB (only on primary band) |
| `sim[N].active` | bool | Whether this SIM slot is in use |
| `sim[N].simCardDetected` | bool | Physical SIM present |
| `sim[N].iccid` | string | SIM identifier (treat as sensitive) |
| `sim[N].apn` | string | APN in use |
| `imei` | string | Modem IMEI (treat as sensitive/diagnostic) |
| `eid` | string | eSIM EID |
| `manufacturer` | string | Modem chipset maker (e.g. `"Quectel"`) |
| `model` | string | Modem model (e.g. `"RG520N-NA"`) |
| `firmware` | string | Modem firmware version |

### Notes

- `rat` (Radio Access Technology) is an array but in practice contains a single entry. Iterate `rat[0].band[]` for band info.
- Only the **primary band** (`rat[0].band[0]`) includes a `signal` object with SINR/RSRP/RSRQ. Secondary CA component carriers omit `signal`.
- `signalLevel` (0–4 bars) is safe to use in the UI as a summary. Use `rsrp` for precise monitoring.
- `uptime` at the top-level WAN object is `0` on this adapter (known quirk); derive connection age from session tracking in HA instead.
- The `portType` in `status.traffic` for cellular WANs is `"gobi"` (not `"ethernet"`). Use this to identify cellular WAN entries in traffic stats.

---

## GPS / Location

The adapter has a built-in GPS receiver. Location data is available via the CGI API.

```
GET /cgi-bin/MANGA/api.cgi?func=info.location
```

Example response:
```json
{
  "stat": "ok",
  "response": {
    "gps": true,
    "type": "GPS",
    "location": {
      "timeElapsed": 8,
      "timestamp": 1783446447,
      "latitude": 41.7939,
      "longitude": -70.6002,
      "altitude": 10.7,
      "speed": 0,
      "pdop": 1.3,
      "hdop": 0.9,
      "vdop": 0.9
    }
  }
}
```

### Field reference

| Field | Type | Notes |
|---|---|---|
| `gps` | bool | `true` if device has GPS hardware |
| `type` | string | `"GPS"` when active; may differ on non-GPS devices |
| `location.latitude` | float | Decimal degrees, WGS84 |
| `location.longitude` | float | Decimal degrees, WGS84 |
| `location.altitude` | float | Meters above sea level |
| `location.speed` | float | Speed in m/s |
| `location.timestamp` | int | Unix timestamp of last GPS fix |
| `location.timeElapsed` | int | Seconds since last GPS fix |
| `location.pdop` | float | Position Dilution of Precision (3D accuracy) |
| `location.hdop` | float | Horizontal DOP |
| `location.vdop` | float | Vertical DOP |

### Detection logic

```python
location_data = response.get("response", {})
has_gps = location_data.get("gps", False)
location = location_data.get("location")
is_fix_valid = location is not None and location_data.get("type") == "GPS"
```

A PDOP ≤ 2.0 is a good fix. `timeElapsed` > 60 may indicate the GPS has lost signal.

---

## Adapter-Specific Experimental Features

`config.experimental` on adapter firmware returns a different set of features than on router firmware.
Parse defensively — check for key existence before creating HA entities.

```
GET /cgi-bin/MANGA/api.cgi?func=config.experimental
```

Example response:
```json
{
  "stat": "ok",
  "response": {
    "breakoutManagement": { "support": true, "enable": false },
    "wifiMonitor":        { "support": true, "enable": false },
    "pciComplianceMode":  { "support": true, "enable": false },
    "cellularTXBoost":    { "enable": false },
    "gpsForwardWithGpio": { "enable": false },
    "offChannelScanning": { "auto": true },
    "dpi":                { "support": false, "enable": true },
    "bssidSteering":      { "enable": false },
    "lowestLatency":      {},
    "sessionTimeout":     {}
  }
}
```

### Adapter-specific fields (not present on routers)

| Field | Notes |
|---|---|
| `cellularTXBoost.enable` | Boosts cellular transmit power |
| `gpsForwardWithGpio` | Enables GPIO-triggered GPS forwarding |
| `breakoutManagement` | Traffic breakout control |
| `wifiMonitor` | Passive Wi-Fi monitoring (no AP required) |
| `pciComplianceMode` | PCI-DSS compliance hardening |

### Write — enable/disable

```
POST /cgi-bin/MANGA/api.cgi?func=config.experimental
Content-Type: application/json

{"cellularTXBoost": {"enable": true}}
```

No `cmd.config.apply` needed — experimental settings take effect immediately.

---

## Suggested HA Entities

### Per cellular WAN (create when `wan.type == "cellular"`)

| Entity | Type | Source field |
|---|---|---|
| Network Type | `sensor` | `cellular.network` (`"5G"`, `"LTE"`, …) |
| Data Technology | `sensor` | `cellular.dataTechnology` (`"5G SA"`, `"5G NSA"`, …) |
| Carrier | `sensor` | `cellular.carrier.name` |
| Roaming | `binary_sensor` | `cellular.roamingStatus.code == 2` |
| Signal Level | `sensor` | `cellular.signalLevel` (0–4, state_class: measurement) |
| SINR | `sensor` | `cellular.rat[0].band[0].signal.sinr` (dB) |
| RSRP | `sensor` | `cellular.rat[0].band[0].signal.rsrp` (dBm) |
| RSRQ | `sensor` | `cellular.rat[0].band[0].signal.rsrq` (dB) |
| Primary Band | `sensor` | `cellular.rat[0].band[0].name` |
| Carrier Aggregation | `binary_sensor` | `cellular.carrierAggregation` |
| Active SIM Slot | `sensor` | active slot key from `cellular.sim` |
| APN | `sensor` diagnostic | `cellular.sim[active_slot].apn` |
| Modem Model | `sensor` diagnostic | `cellular.model` |
| IMEI | `sensor` diagnostic | `cellular.imei` |

### GPS (create when `info.location` returns `gps: true`)

| Entity | Type | Source field |
|---|---|---|
| Device Tracker | `device_tracker` | `location.latitude` + `location.longitude` |
| Altitude | `sensor` | `location.altitude` (m) |
| Speed | `sensor` | `location.speed` (m/s) |
| GPS Accuracy (PDOP) | `sensor` diagnostic | `location.pdop` |
| GPS Fix Age | `sensor` diagnostic | `location.timeElapsed` (s) |

### Adapter-specific switches (gate on `support: true` or key presence)

| Entity | Type | `config.experimental` key |
|---|---|---|
| Cellular TX Boost | `switch` | `cellularTXBoost.enable` |
| Breakout Management | `switch` | `breakoutManagement.enable` (check `support`) |
| Wi-Fi Monitor | `switch` | `wifiMonitor.enable` (check `support`) |
| PCI Compliance Mode | `switch` | `pciComplianceMode.enable` (check `support`) |

---

## What Is Not Supported on Adapter Firmware

These endpoints return 404 or code 999 and should be skipped during setup:

| Feature | Endpoint | Result |
|---|---|---|
| Wi-Fi AP | `cmd.ap` | `support: false` |
| SSID stats | `status.extap.vap.summary` | 404 |
| Wi-Fi clients | `status.extap.client` | 404 |
| AP radio bands | `data.cgi?option=extap_ap_status` | empty |
| SpeedFusion / PepVPN | `status.pepvpn` | code 999 |
| Bluetooth | `config.bluetooth` | 404 |
| Physical LAN ports | `status.port.lan` | `order: []` |
| Physical WAN ports | `status.port.wan` | `order: []` |
| Thermal sensors | `status.system.info&infoType=thermalSensor` | empty `{}` |
| Fan speed | `status.system.info&infoType=fanSpeed` | empty `{}` |
| AP group status | `data.cgi?option=extap_ap_status` | empty |
| HC logical stat | `data.cgi?option=hc_logical_stat` | `<data></data>` |
