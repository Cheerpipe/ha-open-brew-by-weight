"""Config-entry setup, unload, removal, and platform tests."""

from __future__ import annotations

from dataclasses import replace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.open_brew_by_weight import (
    async_remove_entry,
    async_setup_entry,
    async_unload_entry,
)
from custom_components.open_brew_by_weight.api import AuthRequired
from custom_components.open_brew_by_weight.button import (
    async_setup_entry as async_setup_button,
)
from custom_components.open_brew_by_weight.const import DOMAIN
from custom_components.open_brew_by_weight.models import ProtocolError
from custom_components.open_brew_by_weight.runtime import OpenBrewByWeightRuntimeData
from custom_components.open_brew_by_weight.select import (
    async_setup_entry as async_setup_select,
)
from custom_components.open_brew_by_weight.sensor import (
    async_setup_entry as async_setup_sensors,
)
from custom_components.open_brew_by_weight.switch import (
    DESCRIPTIONS,
    QuickSettingSwitch,
)
from custom_components.open_brew_by_weight.switch import (
    async_setup_entry as async_setup_switches,
)

from .helpers import api_mock, config_entry, coordinator_data


def _coordinator_double() -> MagicMock:
    coordinator = MagicMock()
    coordinator.data = coordinator_data()
    coordinator.async_load_store = AsyncMock()
    coordinator.async_config_entry_first_refresh = AsyncMock()
    coordinator.async_shutdown = AsyncMock()
    return coordinator


async def test_setup_order_device_and_unload(hass) -> None:
    """Setup verifies the callback before adding one device and its entities."""
    entry = config_entry()
    entry.add_to_hass(hass)
    api = api_mock()
    coordinator = _coordinator_double()
    events: list[str] = []
    coordinator.async_config_entry_first_refresh.side_effect = lambda: events.append(
        "refresh"
    )
    runtime = MagicMock(spec=OpenBrewByWeightRuntimeData)
    runtime.coordinator = coordinator
    runtime.async_register_webhook.side_effect = lambda _value: events.append(
        "register"
    )
    runtime.async_configure_and_test = AsyncMock(
        side_effect=lambda _url: events.append("test")
    )
    with (
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightApi", return_value=api
        ),
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightCoordinator",
            return_value=coordinator,
        ),
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightRuntimeData",
            return_value=runtime,
        ),
        patch(
            "custom_components.open_brew_by_weight.webhook_url",
            return_value="http://home/webhook",
        ),
        patch.object(
            hass.config_entries, "async_forward_entry_setups", new=AsyncMock()
        ) as forward,
    ):
        assert await async_setup_entry(hass, entry)
    assert events == ["register", "test", "refresh"]
    forward.assert_awaited_once()
    assert entry.runtime_data is runtime
    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, "AA:BB:CC:DD:EE:FF"), entry.entry_id
    )
    assert device is not None
    # The registry normalizes MAC connections to lower case; the Bluetooth
    # address keeps its announced form.
    assert device.connections == {
        (dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:ff"),
        (dr.CONNECTION_BLUETOOTH, "AA:BB:CC:DD:EE:10"),
    }

    with patch.object(
        hass.config_entries,
        "async_unload_platforms",
        new=AsyncMock(return_value=True),
    ):
        assert await async_unload_entry(hass, entry)
    runtime.async_unregister_webhook.assert_called_once()
    coordinator.async_shutdown.assert_awaited_once()


async def test_setup_rolls_back_receiver(hass) -> None:
    """Every setup failure unregisters the receiver and restores remote state."""
    entry = config_entry()
    api = api_mock()
    coordinator = _coordinator_double()
    runtime = MagicMock(spec=OpenBrewByWeightRuntimeData)
    runtime.async_configure_and_test = AsyncMock(side_effect=RuntimeError("offline"))
    with (
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightApi", return_value=api
        ),
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightCoordinator",
            return_value=coordinator,
        ),
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightRuntimeData",
            return_value=runtime,
        ),
        patch(
            "custom_components.open_brew_by_weight.webhook_url",
            return_value="http://home/webhook",
        ),
        pytest.raises(
            ConfigEntryNotReady,
            match="Failed configuring and verifying the callback: offline",
        ),
    ):
        await async_setup_entry(hass, entry)
    runtime.async_unregister_webhook.assert_called_once()
    api.async_apply_webhook_config.assert_awaited_once()


@pytest.mark.parametrize("failure", [TimeoutError(), ProtocolError("bad"), KeyError("url")])
async def test_a_failed_rollback_still_reaches_the_setup_retry(hass, failure) -> None:
    """Whatever the restore raises, the entry retries instead of staying dead."""
    entry = config_entry()
    api = api_mock()
    api.async_apply_webhook_config = AsyncMock(side_effect=failure)
    runtime = MagicMock(spec=OpenBrewByWeightRuntimeData)
    runtime.async_configure_and_test = AsyncMock(side_effect=RuntimeError("offline"))
    with (
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightApi", return_value=api
        ),
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightCoordinator",
            return_value=_coordinator_double(),
        ),
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightRuntimeData",
            return_value=runtime,
        ),
        patch(
            "custom_components.open_brew_by_weight.webhook_url",
            return_value="http://home/webhook",
        ),
        pytest.raises(ConfigEntryNotReady),
    ):
        await async_setup_entry(hass, entry)


async def test_setup_with_revoked_token_starts_reauth(hass) -> None:
    """A 401 at setup asks for access again instead of retrying forever."""
    entry = config_entry(token="0123456789abcdef0123456789abcdef")
    api = api_mock()
    api.async_webhook_config.side_effect = AuthRequired("INTEGRATION_AUTH_REQUIRED", 401)
    runtime = MagicMock(spec=OpenBrewByWeightRuntimeData)
    with (
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightApi", return_value=api
        ) as factory,
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightCoordinator",
            return_value=_coordinator_double(),
        ),
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightRuntimeData",
            return_value=runtime,
        ),
        patch(
            "custom_components.open_brew_by_weight.webhook_url",
            return_value="http://home/webhook",
        ),
        pytest.raises(ConfigEntryAuthFailed),
    ):
        await async_setup_entry(hass, entry)
    assert factory.call_args.args[2] == "0123456789abcdef0123456789abcdef"
    runtime.async_unregister_webhook.assert_called_once()
    api.async_apply_webhook_config.assert_not_awaited()


async def test_failed_platform_unload_keeps_receiver(hass) -> None:
    """A failed platform unload leaves the active receiver registered."""
    entry = config_entry()
    entry.runtime_data = MagicMock()
    with patch.object(
        hass.config_entries,
        "async_unload_platforms",
        new=AsyncMock(return_value=False),
    ):
        assert not await async_unload_entry(hass, entry)
    entry.runtime_data.async_unregister_webhook.assert_not_called()


async def test_remove_cleans_only_owned_callback(hass) -> None:
    """Removal disables only a callback still owned by this entry."""
    entry = config_entry()
    api = api_mock()
    api.async_webhook_config.return_value["url"] = "http://home/webhook"
    with (
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightApi", return_value=api
        ),
        patch(
            "custom_components.open_brew_by_weight.webhook_url",
            return_value="http://home/webhook",
        ),
    ):
        await async_remove_entry(hass, entry)
    api.async_configure_webhook.assert_awaited_once_with("", enabled=False)

    api.reset_mock()
    api.async_webhook_config.return_value = {"url": "http://other"}
    with (
        patch(
            "custom_components.open_brew_by_weight.OpenBrewByWeightApi", return_value=api
        ),
        patch(
            "custom_components.open_brew_by_weight.webhook_url",
            return_value="http://home/webhook",
        ),
    ):
        await async_remove_entry(hass, entry)
    api.async_configure_webhook.assert_not_awaited()


async def test_platform_factories(hass) -> None:
    """Sensor and select platforms create the exact entity contract."""
    entry = config_entry()
    runtime = MagicMock()
    runtime.coordinator.data = coordinator_data()
    runtime.coordinator.api.host = "controller.local"
    entry.runtime_data = runtime
    add = MagicMock()
    await async_setup_sensors(hass, entry, add)
    assert len(add.call_args.args[0]) == 23
    add.reset_mock()
    await async_setup_select(hass, entry, add)
    assert len(add.call_args.args[0]) == 1
    add.reset_mock()
    registry = er.async_get(hass)
    retired = registry.async_get_or_create(
        "binary_sensor", DOMAIN, QuickSettingSwitch(runtime.coordinator, DESCRIPTIONS[0]).unique_id
    )
    await async_setup_switches(hass, entry, add)
    assert len(list(add.call_args.args[0])) == 7
    assert registry.async_get(retired.entity_id) is None
    # Firmware offering machine power adds its switch.
    runtime.coordinator.data = replace(
        runtime.coordinator.data,
        snapshot=replace(
            runtime.coordinator.data.snapshot,
            capabilities=runtime.coordinator.data.snapshot.capabilities | {"machine_power_v1"},
        ),
    )
    await async_setup_switches(hass, entry, add)
    assert len(list(add.call_args.args[0])) == 8
    # Firmware offering the standby rules adds a switch and a delay for each.
    runtime.coordinator.data = replace(
        runtime.coordinator.data,
        snapshot=replace(
            runtime.coordinator.data.snapshot,
            capabilities=runtime.coordinator.data.snapshot.capabilities | {"machine_standby_v1"},
        ),
    )
    await async_setup_switches(hass, entry, add)
    assert len(list(add.call_args.args[0])) == 10
    add.reset_mock()
    await async_setup_select(hass, entry, add)
    assert len(add.call_args.args[0]) == 3
    add.reset_mock()
    await async_setup_button(hass, entry, add)
    assert len(add.call_args.args[0]) == 1
