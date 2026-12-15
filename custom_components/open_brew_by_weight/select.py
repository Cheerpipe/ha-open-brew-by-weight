"""Selectors for Open Brew by Weight: the active preset and, on La Marzocco
builds, the delay of each standby rule."""

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import ApiError, describe_error
from .const import (
    DOMAIN,
    MACHINE_STANDBY_CAPABILITY,
    STANDBY_AFTER_SHOT_MINUTES,
    STANDBY_IDLE_MINUTES,
)
from .coordinator import OpenBrewByWeightCoordinator
from .entity import OpenBrewByWeightEntity, async_change_machine_standby
from .models import ProtocolError
from .runtime import OpenBrewByWeightRuntimeData

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[OpenBrewByWeightRuntimeData],
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create the non-optimistic preset selector and, when offered, the standby delays."""
    coordinator = entry.runtime_data.coordinator
    selects: list[SelectEntity] = [ActivePresetSelect(coordinator)]
    if MACHINE_STANDBY_CAPABILITY in coordinator.data.snapshot.capabilities:
        selects.extend(MachineStandbyDelaySelect(coordinator, item) for item in STANDBY_DELAYS)
    async_add_entities(selects)


@dataclass(frozen=True, kw_only=True)
class StandbyDelayDescription(SelectEntityDescription):
    """Map one select to a standby rule's delay, in minutes."""

    api_field: str
    state_field: str
    minutes: tuple[int, ...]


STANDBY_DELAYS = (
    StandbyDelayDescription(
        key="standby_after_shot_delay",
        translation_key="standby_after_shot_delay",
        api_field="afterShotMinutes",
        state_field="after_shot_minutes",
        minutes=STANDBY_AFTER_SHOT_MINUTES,
    ),
    StandbyDelayDescription(
        key="standby_idle_delay",
        translation_key="standby_idle_delay",
        api_field="idleMinutes",
        state_field="idle_minutes",
        minutes=STANDBY_IDLE_MINUTES,
    ),
)


class ActivePresetSelect(OpenBrewByWeightEntity, SelectEntity):
    """Select a preset only after durable controller confirmation."""

    _attr_translation_key = "active_preset"

    def __init__(self, coordinator: OpenBrewByWeightCoordinator) -> None:
        super().__init__(coordinator, "active_preset")

    @property
    def options(self) -> list[str]:
        return [item.name for item in self.coordinator.data.presets.items]

    @property
    def current_option(self) -> str | None:
        state = self.coordinator.data.presets
        return next(
            (item.name for item in state.items if item.id == state.active_id), None
        )

    async def async_select_option(self, option: str) -> None:
        state = self.coordinator.data.presets
        preset = next((item for item in state.items if item.name == option), None)
        if preset is None:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="preset_not_found"
            )
        try:
            await self.coordinator.async_confirmed_command(
                lambda: self.coordinator.api.async_select_preset(preset.id)
            )
        except (ApiError, ProtocolError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="preset_change_failed",
                translation_placeholders={"error": describe_error(err)},
            ) from err


class MachineStandbyDelaySelect(OpenBrewByWeightEntity, SelectEntity):
    """How long a standby rule waits, saved on the controller."""

    entity_description: StandbyDelayDescription
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: OpenBrewByWeightCoordinator, description: StandbyDelayDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self._attr_options = [str(minutes) for minutes in description.minutes]

    @property
    def available(self) -> bool:
        snapshot = self.coordinator.data.snapshot
        return (
            super().available
            and snapshot.machine_standby is not None
            and snapshot.shot_state == "idle"
        )

    @property
    def current_option(self) -> str | None:
        rules = self.coordinator.data.snapshot.machine_standby
        return None if rules is None else str(getattr(rules, self.entity_description.state_field))

    async def async_select_option(self, option: str) -> None:
        await async_change_machine_standby(
            self.coordinator, {self.entity_description.api_field: int(option)}
        )
