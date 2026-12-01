# The Peplink Local API

## Authentication

We will POST to the `/api/login` endpoint to authenticate, passing the username and password in the body per this example:

```json
{
    "username": "admin",
    "password": "password",
    "challenge": "challenge"
}
```

> IMPORTANT: We need to use a cookie jar and maintain the cookie for all future calls so the `bauth` cookie is available for all future calls.

### Official API documentation

Documentation: https://download.peplink.com/resources/Peplink-Router-API-Documentation-for-Firmware-8.5.2.pdf

#### APIs used by this integration

##### Reading device information
- /api/status.client -- Get client information for device_tracker

Example response: 
```json
{
  "list": [
    {
      "ip": "192.168.211.2",
      "connectionType": "ethernet",
      "lease": {
        "expiresIn": 53128,
        "type": "dhcp"
      },
      "name": "UDM Pro WAN1",
      "mac": "AA:BB:CC:DD:EE:FF",
      "active": true,
      "vlanId": 100
    },
    {
      "ip": "192.168.212.2",
      "connectionType": "ethernet",
      "lease": {
        "expiresIn": 53228,
        "type": "dhcp"
      },
      "name": "UDM Pro WAN2",
      "mac": "AA:BB:CC:DD:EE:EE",
      "active": true,
      "vlanId": 110
    }
  ],
  "client": [
    {
      "ip": "192.168.211.2",
      "connectionType": "ethernet",
      "lease": {
        "expiresIn": 53128,
        "type": "dhcp"
      },
      "name": "UDM Pro WAN1",
      "mac": "AA:BB:CC:DD:EE:FF",
      "active": true,
      "vlanId": 100
    },
    {
      "ip": "192.168.212.2",
      "connectionType": "ethernet",
      "lease": {
        "expiresIn": 53228,
        "type": "dhcp"
      },
      "name": "UDM Pro WAN2",
      "mac": "AA:BB:CC:DD:EE:EE",
      "active": true,
      "vlanId": 110
    }
  ]
}
```

##### Reading WAN status 

- /api/status.wan.connection -- Get status of WAN connections

Example response: 

```json
{
  "1": {
    "name": "Peak Wifi",
    "enable": true,
    "locked": false,
    "managementOnly": false,
    "ip": "10.10.10.101",
    "statusLed": "green",
    "message": "Connected",
    "uptime": 439609,
    "type": "ethernet",
    "virtualType": "ethernet",
    "virtual": false,
    "priority": 1,
    "portId": 1,
    "dns": [
      "8.8.4.4",
      "1.0.0.1"
    ],
    "mask": 22,
    "gateway": "10.10.10.102",
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "staticIp",
    "routingMode": "NAT",
    "mtu": 1500
  },
  "2": {
    "name": "T-Mobile (RM550)",
    "enable": true,
    "locked": false,
    "managementOnly": false,
    "ip": "192.168.1.44",
    "statusLed": "green",
    "message": "Connected",
    "uptime": 440176,
    "type": "ethernet",
    "virtualType": "ethernet",
    "virtual": false,
    "priority": 1,
    "portId": 2,
    "dns": [
      "192.168.1.1"
    ],
    "mask": 24,
    "gateway": "192.168.1.1",
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "dhcp",
    "routingMode": "NAT",
    "mtu": 1472
  },
  "3": {
    "name": "T-Mobile (RM520)",
    "enable": true,
    "locked": false,
    "managementOnly": false,
    "ip": "192.168.2.45",
    "statusLed": "green",
    "message": "Connected",
    "uptime": 440093,
    "type": "ethernet",
    "virtualType": "ethernet",
    "virtual": false,
    "priority": 1,
    "portId": 3,
    "dns": [
      "192.168.2.1"
    ],
    "mask": 24,
    "gateway": "192.168.2.1",
    "gatewayUrl": "../../WAN3/Gateway/",
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "dhcp",
    "routingMode": "NAT",
    "mtu": 1472
  },
  "4": {
    "name": "WAN 4",
    "enable": false,
    "locked": false,
    "managementOnly": false,
    "statusLed": "gray",
    "message": "Disabled",
    "uptime": 0,
    "type": "ethernet",
    "virtualType": "ethernet",
    "virtual": false,
    "portId": 4,
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "dhcp",
    "routingMode": "NAT",
    "mtu": 1440
  },
  "5": {
    "name": "WAN 5",
    "enable": false,
    "locked": false,
    "managementOnly": false,
    "statusLed": "gray",
    "message": "Disabled",
    "uptime": 0,
    "type": "ethernet",
    "virtualType": "ethernet",
    "virtual": false,
    "portId": 5,
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "dhcp",
    "routingMode": "NAT",
    "mtu": 1440
  },
  "6": {
    "name": "WAN 6",
    "enable": false,
    "locked": false,
    "managementOnly": false,
    "statusLed": "gray",
    "message": "Disabled",
    "uptime": 0,
    "type": "ethernet",
    "virtualType": "ethernet",
    "virtual": false,
    "portId": 6,
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "dhcp",
    "routingMode": "NAT",
    "mtu": 1440
  },
  "7": {
    "name": "WAN 7",
    "enable": false,
    "locked": false,
    "managementOnly": false,
    "statusLed": "gray",
    "message": "Disabled",
    "uptime": 0,
    "type": "ethernet",
    "virtualType": "ethernet",
    "virtual": false,
    "portId": 7,
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "dhcp",
    "routingMode": "NAT",
    "mtu": 1440
  },
  "8": {
    "name": "Mobile Internet",
    "enable": false,
    "locked": false,
    "managementOnly": false,
    "statusLed": "gray",
    "message": "Disabled",
    "uptime": 0,
    "type": "modem",
    "virtualType": "modem",
    "virtual": false,
    "portId": 8,
    "bandwidthAllowanceMonitor": {
      "enable": false,
      "hasSmtp": false
    },
    "method": "ppp",
    "routingMode": "NAT",
    "mtu": 1428
  },
  "order": [
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8
  ],
  "supportGatewayProxy": true,
  "connection": [
    {
      "name": "Peak Wifi",
      "enable": true,
      "locked": false,
      "managementOnly": false,
      "ip": "10.10.10.101",
      "statusLed": "green",
      "message": "Connected",
      "uptime": 439609,
      "type": "ethernet",
      "virtualType": "ethernet",
      "virtual": false,
      "priority": 1,
      "portId": 1,
      "dns": [
        "8.8.4.4",
        "1.0.0.1"
      ],
      "mask": 22,
      "gateway": "10.10.10.102",
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "staticIp",
      "routingMode": "NAT",
      "mtu": 1500,
      "id": 1
    },
    {
      "name": "T-Mobile (RM550)",
      "enable": true,
      "locked": false,
      "managementOnly": false,
      "ip": "192.168.1.44",
      "statusLed": "green",
      "message": "Connected",
      "uptime": 440176,
      "type": "ethernet",
      "virtualType": "ethernet",
      "virtual": false,
      "priority": 1,
      "portId": 2,
      "dns": [
        "192.168.1.1"
      ],
      "mask": 24,
      "gateway": "192.168.1.1",
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "dhcp",
      "routingMode": "NAT",
      "mtu": 1472,
      "id": 2
    },
    {
      "name": "T-Mobile (RM520)",
      "enable": true,
      "locked": false,
      "managementOnly": false,
      "ip": "192.168.2.45",
      "statusLed": "green",
      "message": "Connected",
      "uptime": 440093,
      "type": "ethernet",
      "virtualType": "ethernet",
      "virtual": false,
      "priority": 1,
      "portId": 3,
      "dns": [
        "192.168.2.1"
      ],
      "mask": 24,
      "gateway": "192.168.2.1",
      "gatewayUrl": "../../WAN3/Gateway/",
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "dhcp",
      "routingMode": "NAT",
      "mtu": 1472,
      "id": 3
    },
    {
      "name": "WAN 4",
      "enable": false,
      "locked": false,
      "managementOnly": false,
      "statusLed": "gray",
      "message": "Disabled",
      "uptime": 0,
      "type": "ethernet",
      "virtualType": "ethernet",
      "virtual": false,
      "portId": 4,
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "dhcp",
      "routingMode": "NAT",
      "mtu": 1440,
      "id": 4
    },
    {
      "name": "WAN 5",
      "enable": false,
      "locked": false,
      "managementOnly": false,
      "statusLed": "gray",
      "message": "Disabled",
      "uptime": 0,
      "type": "ethernet",
      "virtualType": "ethernet",
      "virtual": false,
      "portId": 5,
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "dhcp",
      "routingMode": "NAT",
      "mtu": 1440,
      "id": 5
    },
    {
      "name": "WAN 6",
      "enable": false,
      "locked": false,
      "managementOnly": false,
      "statusLed": "gray",
      "message": "Disabled",
      "uptime": 0,
      "type": "ethernet",
      "virtualType": "ethernet",
      "virtual": false,
      "portId": 6,
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "dhcp",
      "routingMode": "NAT",
      "mtu": 1440,
      "id": 6
    },
    {
      "name": "WAN 7",
      "enable": false,
      "locked": false,
      "managementOnly": false,
      "statusLed": "gray",
      "message": "Disabled",
      "uptime": 0,
      "type": "ethernet",
      "virtualType": "ethernet",
      "virtual": false,
      "portId": 7,
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "dhcp",
      "routingMode": "NAT",
      "mtu": 1440,
      "id": 7
    },
    {
      "name": "Mobile Internet",
      "enable": false,
      "locked": false,
      "managementOnly": false,
      "statusLed": "gray",
      "message": "Disabled",
      "uptime": 0,
      "type": "modem",
      "virtualType": "modem",
      "virtual": false,
      "portId": 8,
      "bandwidthAllowanceMonitor": {
        "enable": false,
        "hasSmtp": false
      },
      "method": "ppp",
      "routingMode": "NAT",
      "mtu": 1428,
      "id": 8
    }
  ]
}
```

##### Setting WAN enabled/disabled

```
POST /api/config.wan.connection
```

```json
{
  "action": "update",
  "list": [{"id": 2, "enable": true}]
}
```

Followed by:

```
POST /api/cmd.config.apply
```

(empty body `{}`) to commit the change.

##### Setting WAN priority

```
POST /api/config.wan.connection.priority
```

```json
{
  "action": "update",
  "list": [{"connId": 2, "priority": 1}]
}
```

Priority values: `1` = Priority 1 (Highest), `2` = Priority 2, `3` = Priority 3, `4` = Priority 4 (observed on a Synergy-attached WAN; not covered by the official docs), `0` = Disabled.

Note: the identifier field is `connId` (not `id`) for this endpoint.

Followed by `POST /api/cmd.config.apply` to commit.

#### Reading AP enabled status

`GET /api/cmd.ap`

Returns whether the built-in AP is enabled and supported on this device.

Example response:
```json
{
  "stat": "ok",
  "response": {
    "enable": true,
    "support": true
  }
}
```

### Unofficial APIs 

- Can use same authentication. 
- _ parameter is the current timestamp in milliseconds
- use the same IP, but use /cgi-bin/MANGA/api.cgi?func=<function> instead of /api/<function>

#### Reading per-SSID (VAP) summary

URL Example: `https://10.0.6.1/cgi-bin/MANGA/api.cgi?func=status.extap.vap.summary&_=<timestamp>`

Returns runtime stats for each SSID (Virtual Access Point), keyed by `vap_id`.

Example response:
```json
{
  "stat": "ok",
  "response": {
    "vap_info": {
      "0": {
        "vap_id": 0,
        "ssid": "390rv-2.4ghz",
        "active": true,
        "station": 8,
        "ap": 1,
        "security": "wpa2-psk",
        "tx_byte": 102400,
        "rx_byte": 204800
      },
      "1": {
        "vap_id": 1,
        "ssid": "390rv-5ghz",
        "active": true,
        "station": 7,
        "ap": 1,
        "security": "wpa2-psk",
        "tx_byte": 512000,
        "rx_byte": 1024000
      }
    }
  }
}
```

Notes:
- `tx_byte` and `rx_byte` are bytes transferred in the last 60-second window; convert to kbps: `value / 60 * 8 / 1000`
- `active` reflects whether the SSID is broadcasting; `station` is the connected client count

#### Reading per-client Wi-Fi details

URL Example: `https://10.0.6.1/cgi-bin/MANGA/api.cgi?func=status.extap.client&_=<timestamp>`

Returns per-client Wi-Fi data for all clients the AP has seen, keyed by MAC address.

Example response:
```json
{
  "stat": "ok",
  "response": {
    "client_info": {
      "04c29b75605e": {
        "mac": "04:C2:9B:75:60:5E",
        "client_name": "Aura",
        "ip_addr": "10.0.6.42",
        "rssi": -35,
        "freq": "5GHz",
        "mode": "802.11ax (5GHz)",
        "wifigen": 6,
        "is_assoc": true,
        "vap_id": 1,
        "ssid": "390rv-5ghz",
        "duration": 3600
      }
    }
  }
}
```

Notes:
- `is_assoc: false` means the AP remembers the client but it is not currently connected
- `vap_id` links back to the `vap_info` key in `status.extap.vap.summary`
- `ip_addr` may be `"0.0.0.0"` when not yet assigned
- `freq` is a string label (`"2.4GHz"`, `"5GHz"`, `"6GHz"`), not a numeric MHz value

#### Reading AP radio / band status

This endpoint uses `data.cgi` rather than `api.cgi` and returns JSON directly (no `stat`/`response` wrapper).

URL: `https://<router>/cgi-bin/MANGA/data.cgi?option=extap_ap_status&_=<timestamp>`

Example response:
```json
{
  "group_info": {
    "1": {
      "group_name": "Default Group",
      "ap_info": {
        "1": {
          "is_local_ap": true,
          "channel_info": {
            "2.4 GHz": {
              "ch_util": 42,
              "channel": 6,
              "clients": 8,
              "nearby_ap": 12,
              "nearby_device": 34,
              "power": 20
            },
            "5 GHz": {
              "ch_util": 18,
              "channel": 36,
              "clients": 10,
              "nearby_ap": 5,
              "nearby_device": 11,
              "power": 23
            }
          },
          "is_online": true
        }
      }
    }
  }
}
```

Notes:
- `is_local_ap: true` identifies the router's own built-in AP (vs. remote managed APs)
- `ch_util` is channel utilization percentage (0–100)
- `power` is transmit power in dBm
- `nearby_ap` counts competing APs; `nearby_device` counts all Wi-Fi devices visible on the band

#### Reading SpeedFusion Connect / PepVPN status

URL Example: `https://10.0.6.1/cgi-bin/MANGA/api.cgi?func=status.pepvpn&infoType=peer&size=1000&searchPattern=&_=<timestamp>`

For tunnel stats, add `infoType=tunnel` and one `tunnelOption=<peerId>` per peer:
`https://10.0.6.1/cgi-bin/MANGA/api.cgi?func=status.pepvpn&infoType=tunnel&size=1000&searchPattern=&tunnelOption=60000-1&_=<timestamp>`

Peer response example:
```json
{
  "stat": "ok",
  "notice": { "status": "beta" },
  "response": {
    "peer": [
      {
        "serialNumber": "1150-DB4D-CA7C",
        "status": "CONNECTED",
        "name": "SFC-NYC-021",
        "profileId": 60000,
        "type": "SFC Client",
        "username": "SFC-NYC-021",
        "dataUseTcp": false,
        "bandwidthLimit": {
          "upload": { "value": 200000, "unit": "kbps" },
          "download": { "value": 200000, "unit": "kbps" }
        },
        "wanSmoothing": "normal",
        "latencyDiffCutoff": 500,
        "peerId": "60000-1"
      }
    ]
  }
}
```

Notes:
- SpeedFusion Connect peers use `profileId` values ≥ 60000 (virtual SFC profile)
- Traditional site-to-site PepVPN peers use lower `profileId` values
- `rx` and `tx` in the tunnel response are **cumulative bytes** since tunnel establishment; instantaneous rates must be computed as `delta_bytes × 8 / elapsed_seconds / 1000` (kbps)
- Tunnel `state` values: `ACTIVE`, `STANDBY`, `WAN_DOWN`, `WAN_DISABLED`, `DETECTING`, `FAILURE`, etc.

#### Reading traffic 

URL Example: https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=status.traffic&_=1741818098974

Example response: 
```json
{
  "lifetime": {
    "timestamp": 1741038369,
    "datetime": "Mon Mar 03 13:46:09 PST 2025",
    "unit": "MB",
    "all": {
      "overall": {
        "download": 208003,
        "upload": 116122
      }
    },
    "order": [
      "all"
    ]
  },
  "bandwidth": {
    "timestamp": 1741891413,
    "unit": "kbps",
    "1": {
      "name": "Peak Wifi",
      "portType": "ethernet",
      "virtual": false,
      "overall": {
        "download": 2342,
        "upload": 1634
      },
      "details": {
        "http": {
          "download": 178,
          "upload": 8
        },
        "https": {
          "download": 2090,
          "upload": 1562
        },
        "imap": {
          "download": 0,
          "upload": 0
        },
        "pop3": {
          "download": 0,
          "upload": 0
        },
        "smtp": {
          "download": 0,
          "upload": 0
        },
        "others": {
          "download": 73,
          "upload": 63
        }
      }
    },
    "2": {
      "name": "T-Mobile (RM550)",
      "portType": "ethernet",
      "virtual": false,
      "overall": {
        "download": 224,
        "upload": 163
      },
      "details": {
        "http": {
          "download": 117,
          "upload": 7
        },
        "https": {
          "download": 96,
          "upload": 149
        },
        "imap": {
          "download": 0,
          "upload": 0
        },
        "pop3": {
          "download": 0,
          "upload": 0
        },
        "smtp": {
          "download": 0,
          "upload": 0
        },
        "others": {
          "download": 10,
          "upload": 6
        }
      }
    },
    "3": {
      "name": "T-Mobile (RM520)",
      "portType": "ethernet",
      "virtual": false,
      "overall": {
        "download": 120,
        "upload": 9
      },
      "details": {
        "http": {
          "download": 118,
          "upload": 7
        },
        "https": {
          "download": 0,
          "upload": 0
        },
        "imap": {
          "download": 0,
          "upload": 0
        },
        "pop3": {
          "download": 0,
          "upload": 0
        },
        "smtp": {
          "download": 0,
          "upload": 0
        },
        "others": {
          "download": 1,
          "upload": 1
        }
      }
    },
    "order": [
      1,
      2,
      3
    ]
  },
  "traffic": {
    "timestamp": 1741891413,
    "unit": "MB",
    "1": {
      "name": "Peak Wifi",
      "portType": "ethernet",
      "virtual": false,
      "overall": {
        "download": 150791,
        "upload": 109331
      }
    },
    "2": {
      "name": "T-Mobile (RM550)",
      "portType": "ethernet",
      "virtual": false,
      "overall": {
        "download": 15130,
        "upload": 1754
      }
    },
    "3": {
      "name": "T-Mobile (RM520)",
      "portType": "ethernet",
      "virtual": false,
      "overall": {
        "download": 3379,
        "upload": 468
      }
    },
    "order": [
      1,
      2,
      3
    ]
  }
}
```

#### Reading Fan Speeds

URL Example: https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=status.system.info&infoType=fanSpeed&_=1741816779871

Example response: 
```json
{
  "fanSpeed": [
    {
      "active": true,
      "value": 0,
      "total": 17000,
      "percentage": 0.0
    },
    {
      "active": true,
      "value": 0,
      "total": 17000,
      "percentage": 0.0
    }
  ]
}
```

#### Reading Thermal Sensors

URL Example: https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=status.system.info&infoType=thermalSensor&_=1741816779871

Example response: 
```json
{
  "thermalSensor": [
    {
      "max": 110.0,
      "min": -30.0,
      "threshold": 30.0,
      "temperature": 37.0
    }
  ]
}
```

#### Reading System Information

https://10.10.10.1/cgi-bin/MANGA/api.cgi?infoType=device&func=status.system.info&_=1742056274776

Example response: 
```json
{{
  "stat": "ok",
  "response": {
    "device": {
      "serialNumber": "AB12-BC34-DE56",
      "name": "Example Site Balance 710",
      "model": "Peplink Balance 710",
      "descriptionSupport": "",
      "productCode": "BPL-710",
      "hardwareRevision": "3",
      "firmwareVersion": "8.5.1 build 5340",
      "host": "example-site-balance-710",
      "pepvpnVersion": "9.2.2",
      "modemSupport": {
        "version": "1026",
        "url": "http://www.peplink.com/modem/1026/UExCNzEwIEdFTkVSSUM="
      },
      "company": "Peplink",
      "legal": true
    }
  }
}
```

#### Reading / Writing Watchdog State

GET: `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=system.action&action=watchdog&_=<ts>`

Example response:
```json
{
  "stat": "ok",
  "response": {
    "support": true,
    "enable": false
  }
}
```

POST (to enable): `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=system.action`
Body: `{"action": "watchdog", "enable": true}`

#### Reading / Writing Experimental Features (DPI, BSSID Steering, Starlink gRPC Proxy)

GET: `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=config.experimental&_=<ts>`

Example response:
```json
{
  "stat": "ok",
  "response": {
    "dpi": { "support": true, "enable": false },
    "bssidSteering": { "enable": false },
    "starlinkApiProxy": { "enable": false }
  }
}
```

POST (to enable DPI): `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=config.experimental`
Body: `{"dpi": {"enable": true}}`

POST (to enable BSSID Steering): same endpoint, body `{"bssidSteering": {"enable": true}}`

POST (to enable Starlink gRPC Proxy): same endpoint, body `{"starlinkApiProxy": {"enable": true}}`

#### Reading / Writing Bluetooth State

GET: `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=config.bluetooth&_=<ts>`

Example response:
```json
{
  "stat": "ok",
  "response": {
    "enable": false
  }
}
```

POST (to enable): `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=config.bluetooth`
Body: `{"enable": true}`

#### Reading LAN Port Physical Status

GET: `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=status.port.lan&lite=no&_=<ts>`

Use `lite=no` to include negotiated link speed. Without it, `speed` and `autoSpeed` are omitted.

Example response:
```json
{
  "stat": "ok",
  "response": {
    "1": {
      "linkUp": true,
      "enable": true,
      "autoSpeed": true,
      "speed": "1000FD",
      "hardwareInfo": {
        "portType": "RJ45",
        "supportSpeed": ["10HD", "10FD", "100HD", "100FD", "1000FD"]
      },
      "name": "minisrv"
    },
    "2": {
      "linkUp": false,
      "enable": true,
      "autoSpeed": false,
      "hardwareInfo": {
        "portType": "RJ45",
        "supportSpeed": ["10HD", "10FD", "100HD", "100FD", "1000FD"]
      },
      "name": "LAN Port 2"
    },
    "order": [1, 2, 3, 4],
    "reference": {
      "vlanIdInfo": {
        "0": { "id": 0, "name": "" }
      }
    }
  }
}
```

Notes:
- Keys are port IDs (strings). `order` lists port IDs in display order; `reference` and `hardwareInfo` are metadata, not per-port state.
- `speed` is only present when `linkUp` is `true`. Format: `"<speed><duplex>"` e.g. `"1000FD"` (1 Gbps full-duplex), `"100HD"` (100 Mbps half-duplex).
- `name` reflects the custom label set on the router's admin UI.

#### Reading WAN Port Physical Status

GET: `https://10.10.10.1/cgi-bin/MANGA/api.cgi?func=status.port.wan&lite=no&_=<ts>`

Example response:
```json
{
  "stat": "ok",
  "response": {
    "1": {
      "linkUp": true,
      "enable": true,
      "autoSpeed": true,
      "speed": "1000FD",
      "name": "WAN 1",
      "asLan": false
    },
    "2": {
      "linkUp": true,
      "enable": true,
      "autoSpeed": true,
      "speed": "1000FD",
      "name": "WAN 2",
      "asLan": false
    },
    "order": [1, 2]
  }
}
```

Notes:
- Same structure as LAN port status. `asLan` indicates whether the WAN port is currently configured to act as a LAN port.
- This reflects physical link state only — not WAN internet connectivity (use `status.wan.connection` for that).
