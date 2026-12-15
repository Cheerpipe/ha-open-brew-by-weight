"""Switches for Open Brew by Weight.

The Home Quick Settings switches mirror the Web UI header panel: changes are
session-only on the controller, never saved to a preset, and reset on preset
change or restart. On La Marzocco builds the machine power switch turns the
machine on or into standby through the Web UI's own gated power path, and two
configuration switches turn the machine's standby rules on and off.
"""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.switch import (
    SwitchDeviceClass,
    SwitchEntity,
    SwitchEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import ApiError, RequestRejected, describe_error
from .const import DOMAIN, MACHINE_POWER_CAPABILITY, MACHINE_STANDBY_CAPABILITY
from .coordinator import OpenBrewByWeightCoordinator
from .entity import OpenBrewByWeightEntity, async_change_machine_standby
from .models import ProtocolError, QuickSettings
from .runtime import OpenBrewByWeightRuntimeData

# Concurrent switch changes coalesce into one patch; the coordinator's command
# lock still serializes every controller command.
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class QuickSettingDescription(SwitchEntityDescription):
    """Map one switch to a complete Quick Settings field."""

    api_field: str
    state_field: str
    bbw_dependent: bool = False


DESCRIPTIONS = (
    QuickSettingDescription(
        key="brew_by_weight",
        translation_key="brew_by_weight",
        api_field="brewByWeight",
        state_field="brew_by_weight",
    ),
    QuickSettingDescription(
        key="no_scale_bbw",
        translation_key="no_scale_bbw",
        api_field="noScaleBbwMode",
        state_field="no_scale_bbw_mode",
        bbw_dependent=True,
    ),
    *(
        QuickSettingDescription(
            key=key,
            translation_key=key,
            api_field=api_field,
            state_field=state_field,
            bbw_dependent=True,
        )
        for key, api_field, state_field in (
            (
                "auto_to_manual_guard",
                "autoToManualGuardEnabled",
                "auto_to_manual_guard_enabled",
            ),
            (
                "slow_extraction_guard",
                "slowExtractionGuardEnabled",
                "slow_extraction_guard_enabled",
            ),
            (
                "fast_extraction_guard",
                "fastExtractionGuardEnabled",
                "fast_extraction_guard_enabled",
            ),
            (
                "avoid_accidental_touch",
                "avoidAccidentalTouchEnabled",
                "avoid_accidental_touch_enabled",
            ),
            (
                "cup_protection",
                "cupProtectionEnabled",
                "cup_protection_enabled",
            ),
        )
    ),
)


@dataclass(frozen=True, kw_only=True)
class StandbyRuleDescription(SwitchEntityDescription):
    """Map one switch to a standby rule."""

    api_field: str
    state_field: str


STANDBY_RULES = (
    StandbyRuleDescription(
        key="standby_after_shot",
        translation_key="standby_after_shot",
        api_field="afterShot",
        state_field="after_shot",
    ),
    StandbyRuleDescription(
        key="standby_when_idle",
        translation_key="standby_when_idle",
        api_field="whenIdle",
        state_field="when_idle",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[OpenBrewByWeightRuntimeData],
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create the seven Quick Settings switches and, when offered, machine power."""
    coordinator = entry.runtime_data.coordinator
    switches: list[SwitchEntity] = [
        QuickSettingSwitch(coordinator, item) for item in DESCRIPTIONS
    ]
    # Retire the read-only Brew by weight sensor an earlier release created.
    registry = er.async_get(hass)
    for switch in switches:
        if retired := registry.async_get_entity_id("binary_sensor", DOMAIN, switch.unique_id or ""):
            registry.async_remove(retired)
    if MACHINE_POWER_CAPABILITY in coordinator.data.snapshot.capabilities:
        switches.append(MachinePowerSwitch(coordinator))
    if MACHINE_STANDBY_CAPABILITY in coordinator.data.snapshot.capabilities:
        switches.extend(MachineStandbySwitch(coordinator, item) for item in STANDBY_RULES)
    async_add_entities(switches)


class QuickSettingSwitch(OpenBrewByWeightEntity, SwitchEntity):
    """A non-optimistic controller-owned Quick Setting."""

    entity_description: QuickSettingDescription

    def __init__(
        self, coordinator: OpenBrewByWeightCoordinator, description: QuickSettingDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self._last_non_off_mode = "warn_once"

    @property
    def _settings(self) -> QuickSettings:
        return self.coordinator.data.snapshot.quick_settings

    @property
    def available(self) -> bool:
        return (
            super().available
            and self.coordinator.data.snapshot.shot_state == "idle"
            and (
                not self.entity_description.bbw_dependent
                or self._settings.brew_by_weight
            )
        )

    @property
    def is_on(self) -> bool:
        value: bool | str = getattr(
            self._settings, self.entity_description.state_field
        )
        if self.entity_description.api_field == "noScaleBbwMode":
            if isinstance(value, str) and value != "off":
                self._last_non_off_mode = value
            return value != "off"
        return value is True

    async def async_turn_on(self, **kwargs: object) -> None:
        """Request ON and publish only the confirmed refresh."""
        value: bool | str = (
            self._last_non_off_mode
            if self.entity_description.api_field == "noScaleBbwMode"
            else True
        )
        await self._async_set(value)

    async def async_turn_off(self, **kwargs: object) -> None:
        """Request OFF and publish only the confirmed refresh."""
        value: bool | str = (
            "off" if self.entity_description.api_field == "noScaleBbwMode" else False
        )
        await self._async_set(value)

    async def _async_set(self, value: bool | str) -> None:
        try:
            await self.coordinator.async_set_quick_setting(
                self.entity_description.api_field, value
            )
        except (ApiError, ProtocolError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="quick_setting_change_failed",
                translation_placeholders={"error": describe_error(err)},
            ) from err


# Refusals the person can act on get their own message.
MACHINE_POWER_REFUSALS = {
    "MACHINE_POWER_DISABLED": "machine_power_disabled",
    "MACHINE_POWER_REQUIRES_READY": "machine_power_cycle_active",
}


class MachinePowerSwitch(OpenBrewByWeightEntity, SwitchEntity):
    """The machine's power, confirmed by the controller, never assumed here."""

    _attr_translation_key = "machine_power"
    _attr_device_class = SwitchDeviceClass.SWITCH

    def __init__(self, coordinator: OpenBrewByWeightCoordinator) -> None:
        super().__init__(coordinator, "machine_power")

    @property
    def available(self) -> bool:
        # Kept while Machine control is off: the state still shows.
        return super().available and self.coordinator.data.snapshot.machine_power in (
            "on",
            "off",
        )

    @property
    def is_on(self) -> bool:
        return self.coordinator.data.snapshot.machine_power == "on"

    async def async_turn_on(self, **kwargs: object) -> None:
        """Ask the controller to turn the machine on."""
        await self._async_set(True)

    async def async_turn_off(self, **kwargs: object) -> None:
        """Ask the controller to put the machine in standby."""
        await self._async_set(False)

    async def _async_set(self, on: bool) -> None:
        try:
            await self.coordinator.async_confirmed_command(
                lambda: self.coordinator.api.async_set_machine_power(on)
            )
        except RequestRejected as err:
            if key := MACHINE_POWER_REFUSALS.get(err.code):
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key=key
                ) from err
            raise self._failed(err) from err
        except (ApiError, ProtocolError, TimeoutError) as err:
            raise self._failed(err) from err

    @staticmethod
    def _failed(err: BaseException) -> HomeAssistantError:
        return HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="machine_power_failed",
            translation_placeholders={"error": describe_error(err)},
        )


class MachineStandbySwitch(OpenBrewByWeightEntity, SwitchEntity):
    """One of the machine's standby rules, saved on the controller."""

    entity_description: StandbyRuleDescription
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: OpenBrewByWeightCoordinator, description: StandbyRuleDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def available(self) -> bool:
        snapshot = self.coordinator.data.snapshot
        return (
            super().available
            and snapshot.machine_standby is not None
            and snapshot.shot_state == "idle"
        )

    @property
    def is_on(self) -> bool:
        rules = self.coordinator.data.snapshot.machine_standby
        return rules is not None and getattr(rules, self.entity_description.state_field) is True

    async def async_turn_on(self, **kwargs: object) -> None:
        """Turn the rule on once the controller saved it."""
        await async_change_machine_standby(
            self.coordinator, {self.entity_description.api_field: True}
        )

    async def async_turn_off(self, **kwargs: object) -> None:
        """Turn the rule off once the controller saved it."""
        await async_change_machine_standby(
            self.coordinator, {self.entity_description.api_field: False}
        )
