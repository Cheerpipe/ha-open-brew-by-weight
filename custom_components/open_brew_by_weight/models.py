"""Strict protocol models for Open Brew by Weight."""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Self

from .const import (
    API_VERSION,
    MACHINE_POWER_CAPABILITY,
    MACHINE_STANDBY_CAPABILITY,
    REQUIRED_CAPABILITIES,
    SHOT_TYPES,
    STANDBY_AFTER_SHOT_MINUTES,
    STANDBY_IDLE_MINUTES,
    STOP_DETAILS,
)

MAX_WEBHOOK_BYTES = 8192
# The largest whole number JSON and the frontend's numbers keep exact, and year 9999.
MAX_INTEGER = 2**53
MAX_UNIX_SEC = 253402300799
MAX_PRESETS = 8
DEVICE_ID = re.compile(r"^[0-9A-F]{2}(?::[0-9A-F]{2}){5}$")
MAC = re.compile(r"^[0-9A-F]{2}(?::[0-9A-F]{2}){5}$")
IPV4 = re.compile(
    r"^(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])"
    r"(\.(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])){3}$"
)
MDNS_HOST = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$", re.IGNORECASE)
EVENT_TYPES = {
    "brew_state",
    "first_drop",
    "end",
    "test",
    "presets_changed",
    "quick_settings_changed",
    "controller_started",
    "ip_changed",
    "integration_history_end",
    "machine_power",
}
MACHINE_POWER_STATES = ("on", "off", "unknown")
NO_SCALE_BBW_MODES = ("off", "warn_once", "require_scale")
DEFAULT_MANUFACTURER = "Cheerpipe"
DEFAULT_MODEL = "Open Brew by Weight"
DEFAULT_HARDWARE_PROFILE = "unknown"
DEFAULT_ARCH = "unknown"
DEFAULT_MACHINE_NAME = "Unknown machine"
DEFAULT_MACHINE_PROFILE = "unknown"


class ProtocolError(ValueError):
    """The controller returned data outside the public contract."""


def _mapping(value: Any, field: str = "response") -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ProtocolError(f"{field} must be an object")
    return value


def _string(value: Any, field: str, maximum: int) -> str:
    if not isinstance(value, str) or not value or len(value) > maximum:
        raise ProtocolError(f"{field} is invalid")
    return value


def _integer(value: Any, field: str, minimum: int = 0, maximum: int = MAX_INTEGER) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or not minimum <= value <= maximum
    ):
        raise ProtocolError(f"{field} is invalid")
    return value


def _number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ProtocolError(f"{field} is invalid")
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise ProtocolError(f"{field} is invalid")
    return result


def _optional_string(value: Any, fallback: str, maximum: int) -> str:
    """Accept an optional informational string; fall back when absent."""
    return fallback if value is None else _string(value, "identity field", maximum)


def _optional_ip(value: Any) -> str | None:
    """Accept an optional dotted-quad IPv4 address; None when absent."""
    if value is None:
        return None
    if not isinstance(value, str) or not IPV4.fullmatch(value):
        raise ProtocolError("ip is invalid")
    return value


def _optional_mac(value: Any) -> str | None:
    """Accept an optional upper-case MAC address; None when absent."""
    if value is None:
        return None
    if not isinstance(value, str) or not MAC.fullmatch(value):
        raise ProtocolError("MAC address is invalid")
    return value


def _optional_mdns_host(value: Any) -> str | None:
    """Accept an optional single DNS label; None when absent or empty."""
    if value is None or value == "":
        return None
    if not isinstance(value, str) or not MDNS_HOST.fullmatch(value):
        raise ProtocolError("mdnsHost is invalid")
    return value.lower()


def _boolean(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise ProtocolError(f"{field} is invalid")
    return value


# Preset rule fields the cards need; the rest of the Web UI preset render
# (dose, first drop, recent arrivals, grind hint) passes through unchanged.
RULE_NUMBERS = (
    "goalWeightG",
    "fastBeforeS",
    "slowAfterS",
    "fastMarginG",
    "slowMarginG",
    "operationalWallMs",
    "bbwProtectionMs",
)
RULE_FLAGS = ("brewByWeight", "fastExtractionGuardEnabled", "slowExtractionGuardEnabled")


def _preset_rule(item: dict[str, Any]) -> dict[str, Any] | None:
    """Return the preset_rules_v1 fields beyond the original contract."""
    if "goalWeightG" not in item:
        return None
    for key in RULE_NUMBERS:
        _number(item.get(key), f"preset.{key}")
    for key in RULE_FLAGS:
        _boolean(item.get(key), f"preset.{key}")
    return {k: v for k, v in item.items() if k not in ("id", "name", "isFactory")}


@dataclass(frozen=True, slots=True)
class Preset:
    """A named controller preset."""

    id: int
    name: str
    is_factory: bool
    rule: dict[str, Any] | None = field(default=None, hash=False)


@dataclass(frozen=True, slots=True)
class PresetState:
    """Authoritative preset inventory."""

    active_id: int
    revision: int
    items: tuple[Preset, ...]

    @classmethod
    def from_dict(cls, value: Any) -> Self:
        data = _mapping(value)
        if data.get("apiVersion") != API_VERSION:
            raise ProtocolError("unsupported preset API version")
        raw_items = data.get("items")
        if not isinstance(raw_items, list) or len(raw_items) > MAX_PRESETS:
            raise ProtocolError("items is invalid")
        items: list[Preset] = []
        ids: set[int] = set()
        names: set[str] = set()
        for raw in raw_items:
            item = _mapping(raw, "preset")
            preset_id = _integer(item.get("id"), "preset.id", 1)
            name = _string(item.get("name"), "preset.name", 23)
            factory = item.get("isFactory")
            if not isinstance(factory, bool) or preset_id in ids or name in names:
                raise ProtocolError("preset inventory is ambiguous")
            ids.add(preset_id)
            names.add(name)
            items.append(Preset(preset_id, name, factory, _preset_rule(item)))
        active_id = _integer(data.get("activeId"), "activeId", 1)
        if active_id not in ids:
            raise ProtocolError("activeId is missing from items")
        return cls(active_id, _integer(data.get("revision"), "revision"), tuple(items))


@dataclass(frozen=True, slots=True)
class Shot:
    """A completed shot captured by the controller."""

    cycle_id: int
    uptime_ms: int
    duration_ms: int
    target_weight_g: float
    preset_id: int
    preset_name: str
    shot_type: str
    stop_detail: str
    first_drop_ms: int | None = None
    weight_g: float | None = None
    average_flow_gps: float | None = None
    rating: int | None = None
    ended_at_unix_sec: int | None = None
    shot_id: int | None = None

    @classmethod
    def from_dict(cls, value: Any) -> Self:
        data = _mapping(value, "shot")
        shot_type = _string(data.get("shotType"), "shotType", 16)
        if shot_type not in SHOT_TYPES:
            raise ProtocolError("shotType is invalid")
        detail = _string(data.get("stopDetail"), "stopDetail", 31)
        if detail == "prediction":
            detail = "other"
        if detail not in STOP_DETAILS:
            raise ProtocolError("stopDetail is invalid")
        optional_int = data.get("firstDropMs")
        optional_weight = data.get("weightG")
        optional_flow = data.get("averageFlowGps")
        optional_rating = data.get("rating")
        optional_ended_at = data.get("endedAtUnixSec")
        optional_shot_id = data.get("shotId")
        return cls(
            cycle_id=_integer(data.get("cycleId"), "cycleId"),
            uptime_ms=_integer(data.get("uptimeMs"), "uptimeMs"),
            duration_ms=_integer(data.get("durationMs"), "durationMs"),
            target_weight_g=_number(data.get("targetWeightG"), "targetWeightG"),
            preset_id=_integer(data.get("presetId"), "presetId"),
            preset_name=_string(data.get("presetName"), "presetName", 23),
            shot_type=shot_type,
            stop_detail=detail,
            first_drop_ms=None
            if optional_int is None
            else _integer(optional_int, "firstDropMs"),
            weight_g=None
            if optional_weight is None
            else _number(optional_weight, "weightG"),
            average_flow_gps=None
            if optional_flow is None
            else _number(optional_flow, "averageFlowGps"),
            rating=None
            if optional_rating is None
            else _integer(optional_rating, "rating", 1),
            ended_at_unix_sec=None
            if optional_ended_at is None
            else _integer(optional_ended_at, "endedAtUnixSec", maximum=MAX_UNIX_SEC),
            shot_id=None
            if optional_shot_id is None
            else _integer(optional_shot_id, "shotId"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-safe storage representation."""
        data = asdict(self)
        result = {
            "cycleId": data["cycle_id"],
            "uptimeMs": data["uptime_ms"],
            "durationMs": data["duration_ms"],
            "targetWeightG": data["target_weight_g"],
            "presetId": data["preset_id"],
            "presetName": data["preset_name"],
            "shotType": data["shot_type"],
            "stopDetail": data["stop_detail"],
            "firstDropMs": data["first_drop_ms"],
            "weightG": data["weight_g"],
            "averageFlowGps": data["average_flow_gps"],
            "rating": data["rating"],
        }
        if data["ended_at_unix_sec"] is not None:
            result["endedAtUnixSec"] = data["ended_at_unix_sec"]
        if data["shot_id"] is not None:
            result["shotId"] = data["shot_id"]
        return result


@dataclass(frozen=True, slots=True)
class ShotDetail:
    """The newest shot as one Web UI Stats row, its curve under "curve"."""

    shot_id: int
    values: dict[str, Any] = field(hash=False)

    @classmethod
    def from_dict(cls, value: Any) -> Self | None:
        """Parse a last_shot_curve_v1 response; None before the first shot."""
        data = _mapping(value)
        if data.get("apiVersion") != API_VERSION:
            raise ProtocolError("unsupported last shot API version")
        row, cols = data.get("shot"), data.get("cols")
        if row is None:
            return None
        if not isinstance(cols, str) or not isinstance(row, list):
            raise ProtocolError("last shot is invalid")
        names = cols.split(",")
        if len(row) != len(names) + 1 or not isinstance(row[-1], dict):
            raise ProtocolError("last shot row does not match its columns")
        values = {**dict(zip(names, row, strict=False)), "curve": row[-1]}
        return cls(_integer(values.get("id"), "shot.id"), values)

    def to_dict(self) -> dict[str, Any]:
        """Return the response form, for storage."""
        names = [name for name in self.values if name != "curve"]
        return {
            "apiVersion": API_VERSION,
            "cols": ",".join(names),
            "shot": [self.values[name] for name in names] + [self.values["curve"]],
        }


@dataclass(frozen=True, slots=True)
class QuickSettings:
    """Complete authoritative Home Quick Settings snapshot."""

    revision: int
    active_preset_id: int
    brew_by_weight: bool
    no_scale_bbw_mode: str
    auto_to_manual_guard_enabled: bool
    slow_extraction_guard_enabled: bool
    fast_extraction_guard_enabled: bool
    avoid_accidental_touch_enabled: bool
    cup_protection_enabled: bool

    @classmethod
    def from_dict(cls, value: Any) -> Self:
        data = _mapping(value, "quickSettings")
        expected = {
            "revision",
            "activePresetId",
            "brewByWeight",
            "noScaleBbwMode",
            "autoToManualGuardEnabled",
            "slowExtractionGuardEnabled",
            "fastExtractionGuardEnabled",
            "avoidAccidentalTouchEnabled",
            "cupProtectionEnabled",
        }
        if set(data) != expected:
            raise ProtocolError("quickSettings fields are invalid")
        mode = data.get("noScaleBbwMode")
        if mode not in NO_SCALE_BBW_MODES:
            raise ProtocolError("noScaleBbwMode is invalid")
        return cls(
            revision=_integer(data.get("revision"), "revision"),
            active_preset_id=_integer(data.get("activePresetId"), "activePresetId", 1),
            brew_by_weight=_boolean(data.get("brewByWeight"), "brewByWeight"),
            no_scale_bbw_mode=mode,
            auto_to_manual_guard_enabled=_boolean(
                data.get("autoToManualGuardEnabled"),
                "autoToManualGuardEnabled",
            ),
            slow_extraction_guard_enabled=_boolean(
                data.get("slowExtractionGuardEnabled"),
                "slowExtractionGuardEnabled",
            ),
            fast_extraction_guard_enabled=_boolean(
                data.get("fastExtractionGuardEnabled"),
                "fastExtractionGuardEnabled",
            ),
            avoid_accidental_touch_enabled=_boolean(
                data.get("avoidAccidentalTouchEnabled"),
                "avoidAccidentalTouchEnabled",
            ),
            cup_protection_enabled=_boolean(
                data.get("cupProtectionEnabled"), "cupProtectionEnabled"
            ),
        )


@dataclass(frozen=True, slots=True)
class LastActivation:
    """Newest confirmed machine activation (History card mirror)."""

    activation_id: int
    type: str
    duration_s: float
    has_wall_time: bool
    ended_at_unix_sec: int
    ended_at_local_sec: int

    @classmethod
    def from_dict(cls, value: Any) -> Self:
        data = _mapping(value, "lastActivation")
        return cls(
            activation_id=_integer(data.get("id"), "lastActivation.id", 1),
            # Newer firmware may add types: kept here, unknown to the sensor.
            type=_string(data.get("type"), "lastActivation.type", 32),
            duration_s=_number(data.get("durationS"), "lastActivation.durationS"),
            has_wall_time=_boolean(
                data.get("hasWallTime"), "lastActivation.hasWallTime"
            ),
            ended_at_unix_sec=_integer(
                data.get("endedAtUnixSec"),
                "lastActivation.endedAtUnixSec",
                maximum=MAX_UNIX_SEC,
            ),
            ended_at_local_sec=_integer(
                data.get("endedAtLocalSec"), "lastActivation.endedAtLocalSec"
            ),
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-safe storage representation."""
        return {
            "id": self.activation_id,
            "type": self.type,
            "durationS": self.duration_s,
            "hasWallTime": self.has_wall_time,
            "endedAtUnixSec": self.ended_at_unix_sec,
            "endedAtLocalSec": self.ended_at_local_sec,
        }


@dataclass(frozen=True, slots=True)
class ShotStats:
    """Firmware-computed rolling stats (Stats card mirror)."""

    shot_count: int
    avg_duration_s: float | None
    avg_yield_g: float | None
    avg_error_pct: float | None
    avg_flow_gps: float | None
    shots_per_day: float | None

    @classmethod
    def from_dict(cls, value: Any) -> Self:
        data = _mapping(value, "stats")

        def optional(field: str) -> float | None:
            raw = data.get(field)
            return None if raw is None else _number(raw, f"stats.{field}")

        return cls(
            shot_count=_integer(data.get("shotCount"), "stats.shotCount"),
            avg_duration_s=optional("avgDurationS"),
            avg_yield_g=optional("avgYieldG"),
            avg_error_pct=optional("avgErrorPct"),
            avg_flow_gps=optional("avgFlowGps"),
            shots_per_day=optional("shotsPerDay"),
        )


@dataclass(frozen=True, slots=True)
class MachineStandby:
    """The machine's standby rules as the controller saved them."""

    after_shot: bool
    after_shot_minutes: int
    when_idle: bool
    idle_minutes: int

    @classmethod
    def from_dict(cls, value: Any) -> Self:
        data = _mapping(value, "machineStandby")
        after_shot, when_idle = data.get("afterShot"), data.get("whenIdle")
        after_shot_minutes, idle_minutes = data.get("afterShotMinutes"), data.get("idleMinutes")
        if (
            not isinstance(after_shot, bool)
            or not isinstance(when_idle, bool)
            or isinstance(after_shot_minutes, bool)
            or isinstance(idle_minutes, bool)
            or after_shot_minutes not in STANDBY_AFTER_SHOT_MINUTES
            or idle_minutes not in STANDBY_IDLE_MINUTES
        ):
            raise ProtocolError("machineStandby is invalid")
        return cls(after_shot, after_shot_minutes, when_idle, idle_minutes)


@dataclass(frozen=True, slots=True)
class DeviceSnapshot:
    """Authoritative controller snapshot."""

    device_id: str
    manufacturer: str
    model: str
    firmware_version: str
    capabilities: frozenset[str]
    shot_state: str
    boot_id: int
    active_preset_id: int
    preset_revision: int
    quick_settings: QuickSettings
    last_shot: Shot | None
    hardware_profile: str = DEFAULT_HARDWARE_PROFILE
    last_activation: LastActivation | None = None
    stats: ShotStats | None = None
    arch: str = DEFAULT_ARCH
    machine_name: str = DEFAULT_MACHINE_NAME
    machine_profile: str = DEFAULT_MACHINE_PROFILE
    ip: str | None = None
    mdns_host: str | None = None
    wifi_mac: str | None = None
    bluetooth_mac: str | None = None
    # Changes with every stored, rated or deleted shot; None on older firmware.
    shot_epoch: int | None = None
    # The paired companion keeping the shot archive, by IP address.
    companion_address: str | None = None
    # La Marzocco builds: on, off (standby) or unknown; None without the switch.
    machine_power: str | None = None
    # La Marzocco builds: the standby rules; None without them.
    machine_standby: MachineStandby | None = None

    @classmethod
    def from_dict(cls, value: Any) -> Self:
        data = _mapping(value)
        if (
            data.get("apiVersion") not in (API_VERSION, 2)
            or _integer(data.get("minimumClientApiVersion", 1), "minimumClientApiVersion") > 2
        ):
            raise ProtocolError("incompatible API version")
        device_id = _string(data.get("deviceId"), "deviceId", 17).upper()
        if not DEVICE_ID.fullmatch(device_id):
            raise ProtocolError("deviceId is invalid")
        capabilities = data.get("capabilities")
        if not isinstance(capabilities, list) or not all(
            isinstance(item, str) and 0 < len(item) <= 32 for item in capabilities
        ):
            raise ProtocolError("capabilities is invalid")
        if not REQUIRED_CAPABILITIES.issubset(capabilities):
            raise ProtocolError("required capability is missing")
        state = data.get("shotState")
        if state not in ("idle", "brewing"):
            raise ProtocolError("shotState is invalid")
        machine_power = (
            _machine_power(data.get("machinePower"))
            if MACHINE_POWER_CAPABILITY in capabilities
            else None
        )
        raw_shot = data.get("lastGoodShot") if "lastGoodShot" in data else data.get("lastShot")
        raw_activation = data.get("lastActivation")
        raw_stats = data.get("stats")
        quick = QuickSettings.from_dict(data.get("quickSettings"))
        if quick.active_preset_id != data.get("activePresetId") or (
            quick.revision != data.get("presetRevision")
        ):
            raise ProtocolError("quickSettings revision is inconsistent")
        return cls(
            device_id=device_id,
            manufacturer=_optional_string(
                data.get("manufacturer"), DEFAULT_MANUFACTURER, 64
            ),
            model=_optional_string(data.get("model"), DEFAULT_MODEL, 64),
            firmware_version=_string(
                data.get("firmwareVersion"), "firmwareVersion", 31
            ),
            capabilities=frozenset(capabilities),
            shot_state=state,
            boot_id=_integer(data.get("bootId"), "bootId"),
            active_preset_id=_integer(data.get("activePresetId"), "activePresetId", 1),
            preset_revision=_integer(data.get("presetRevision"), "presetRevision"),
            quick_settings=quick,
            last_shot=None if raw_shot is None else Shot.from_dict(raw_shot),
            last_activation=None
            if raw_activation is None
            else LastActivation.from_dict(raw_activation),
            stats=None if raw_stats is None else ShotStats.from_dict(raw_stats),
            hardware_profile=_optional_string(
                data.get("hardwareProfile"), DEFAULT_HARDWARE_PROFILE, 64
            ),
            arch=_optional_string(data.get("arch"), DEFAULT_ARCH, 16),
            machine_name=_optional_string(
                data.get("machineName"), DEFAULT_MACHINE_NAME, 64
            ),
            machine_profile=_optional_string(
                data.get("machineProfile"), DEFAULT_MACHINE_PROFILE, 64
            ),
            ip=_optional_ip(data.get("ip")),
            mdns_host=_optional_mdns_host(data.get("mdnsHost")),
            wifi_mac=_optional_mac(data.get("wifiMac")),
            bluetooth_mac=_optional_mac(data.get("bluetoothMac")),
            shot_epoch=None
            if data.get("shotEpoch") is None
            else _integer(data.get("shotEpoch"), "shotEpoch"),
            companion_address=_companion_address(data.get("companion")),
            machine_power=machine_power,
            machine_standby=MachineStandby.from_dict(data.get("machineStandby"))
            if MACHINE_STANDBY_CAPABILITY in capabilities
            else None,
        )


def _machine_power(value: Any) -> str:
    """A power state this release knows; a newer one reads as unknown."""
    if not isinstance(value, str):
        raise ProtocolError("machinePower is invalid")
    return value if value in MACHINE_POWER_STATES else "unknown"


def _companion_address(value: Any) -> str | None:
    """The archive companion's IP address, or None (an older or companion-less controller)."""
    if value is None:
        return None
    address = _optional_ip(_mapping(value, "companion").get("address"))
    if address is None:
        raise ProtocolError("companion.address is invalid")
    return address


@dataclass(frozen=True, slots=True)
class WebhookEvent:
    """Validated webhook envelope."""

    event: str
    device_id: str
    boot_id: int
    cycle_id: int
    uptime_ms: int
    data: dict[str, Any]

    @property
    def deduplication_key(self) -> tuple[str, int, int, str, int]:
        return (self.device_id, self.boot_id, self.cycle_id, self.event, self.uptime_ms)

    @classmethod
    def from_bytes(cls, payload: bytes) -> Self:
        if not payload or len(payload) > MAX_WEBHOOK_BYTES:
            raise ProtocolError("webhook body size is invalid")
        try:
            data = _mapping(json.loads(payload), "webhook")
        except (UnicodeDecodeError, json.JSONDecodeError) as err:
            raise ProtocolError("webhook is not valid JSON") from err
        if data.get("schemaVersion") != 1:
            raise ProtocolError("unsupported webhook schema")
        event = data.get("event")
        if not isinstance(event, str) or event not in EVENT_TYPES:
            raise ProtocolError("webhook event is invalid")
        device_id = _string(data.get("deviceId"), "deviceId", 17).upper()
        if not DEVICE_ID.fullmatch(device_id):
            raise ProtocolError("deviceId is invalid")
        if event == "quick_settings_changed":
            try:
                QuickSettings.from_dict(
                    {
                        key: data[key]
                        for key in (
                            "revision",
                            "activePresetId",
                            "brewByWeight",
                            "noScaleBbwMode",
                            "autoToManualGuardEnabled",
                            "slowExtractionGuardEnabled",
                            "fastExtractionGuardEnabled",
                            "avoidAccidentalTouchEnabled",
                            "cupProtectionEnabled",
                        )
                    }
                )
            except KeyError as err:
                raise ProtocolError("quick settings webhook is incomplete") from err
        if event == "controller_started":
            _integer(data.get("revision"), "revision")
        if event == "ip_changed":
            _optional_ip(data.get("ip"))
        if event == "machine_power":
            data["power"] = _machine_power(data.get("power"))
        return cls(
            event=event,
            device_id=device_id,
            boot_id=_integer(data.get("bootId"), "bootId"),
            cycle_id=_integer(data.get("cycleId"), "cycleId"),
            uptime_ms=_integer(data.get("uptimeMs"), "uptimeMs"),
            data=data,
        )
