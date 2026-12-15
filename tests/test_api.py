"""Async client tests without network access."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from custom_components.open_brew_by_weight.api import (
    MAX_RESPONSE_BYTES,
    AuthRequired,
    CannotConnect,
    IncompatibleApi,
    OpenBrewByWeightApi,
    RequestRejected,
    normalize_host,
)
from custom_components.open_brew_by_weight.models import ProtocolError

FIXTURES = Path(__file__).parent / "fixtures"


class Body:
    """An aiohttp stream double: each read returns what has arrived, then nothing."""

    def __init__(self, data: bytes) -> None:
        self.data = data

    async def read(self, maximum: int = -1) -> bytes:
        size = len(self.data) if maximum < 0 else maximum
        piece, self.data = self.data[:size], self.data[size:]
        return piece


class Response:
    """Minimal aiohttp response double."""

    def __init__(self, status: int, payload: object) -> None:
        self.status = status
        self.content = Body(payload if isinstance(payload, bytes) else json.dumps(payload).encode())


class Request:
    """Async context manager returned by a fake session."""

    def __init__(self, response: Response) -> None:
        self.response = response

    async def __aenter__(self) -> Response:
        return self.response

    async def __aexit__(self, *args) -> None:
        return None


class Session:
    """Finite response queue that records requests."""

    def __init__(self, *responses: Response) -> None:
        self.responses = list(responses)
        self.calls: list[tuple] = []

    def request(self, *args, **kwargs) -> Request:
        self.calls.append((args, kwargs))
        return Request(self.responses.pop(0))


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


@pytest.mark.parametrize("host", ["192.168.1.8", "controller.local", "controller.local:8080"])
def test_normalize_host(host: str) -> None:
    assert normalize_host(host) == host


@pytest.mark.parametrize(
    "host", ["", "http://controller", "user@controller", "controller/path", "controller:70000"]
)
def test_reject_host(host: str) -> None:
    with pytest.raises(ValueError):
        normalize_host(host)


async def test_reads_snapshot_and_presets() -> None:
    session = Session(
        Response(200, fixture("integration_snapshot.json")),
        Response(200, fixture("integration_presets.json")),
    )
    api = OpenBrewByWeightApi(session, "controller.local")
    assert (await api.async_snapshot()).shot_state == "idle"
    assert (await api.async_presets()).active_id == 2


async def test_durable_mutation_is_open_on_the_local_api() -> None:
    session = Session(
        Response(202, {"apiVersion": 1, "requestId": 5}),
        Response(200, {"apiVersion": 1, "requestId": 5, "state": "PERSISTED"}),
    )
    api = OpenBrewByWeightApi(session, "controller.local")
    await api.async_select_preset(2)
    assert session.calls[0][1]["headers"] == {"Accept": "application/json"}


async def test_maps_stable_errors() -> None:
    api = OpenBrewByWeightApi(
        Session(Response(409, {"error": "CONFIG_LOCKED_DURING_ACTIVE_CYCLE"})),
        "controller",
    )
    with pytest.raises(RequestRejected) as raised:
        await api.async_select_preset(2)
    assert raised.value.code == "CONFIG_LOCKED_DURING_ACTIVE_CYCLE"


async def test_transport_and_response_validation() -> None:
    """Transport and JSON failures retain stable meanings."""

    class BrokenSession:
        def request(self, *args, **kwargs):
            raise TimeoutError

    with pytest.raises(CannotConnect):
        await OpenBrewByWeightApi(BrokenSession(), "controller").async_snapshot()

    with pytest.raises(ProtocolError, match="not JSON"):
        await OpenBrewByWeightApi._decode(Response(200, b"<html>"))
    with pytest.raises(ProtocolError, match="not JSON"):
        await OpenBrewByWeightApi._decode(Response(200, b"[" * 200000))
    with pytest.raises(ProtocolError, match="not JSON"):
        await OpenBrewByWeightApi._decode(Response(200, b" " * (MAX_RESPONSE_BYTES + 1)))
    with pytest.raises(ProtocolError, match="object"):
        await OpenBrewByWeightApi._decode(Response(200, []))
    with pytest.raises(RequestRejected) as raised:
        await OpenBrewByWeightApi._decode(Response(500, {}))
    assert raised.value.code == "UNKNOWN"


async def test_incompatible_snapshot() -> None:
    """An incompatible version is rejected before config-entry creation."""
    incompatible = fixture("integration_snapshot.json")
    incompatible["apiVersion"] = 3
    with pytest.raises(IncompatibleApi):
        await OpenBrewByWeightApi(
            Session(Response(200, incompatible)), "controller"
        ).async_snapshot()
    incompatible = fixture("integration_snapshot.json")
    incompatible["capabilities"] = ["webhook_v1"]
    with pytest.raises(IncompatibleApi):
        await OpenBrewByWeightApi(
            Session(Response(200, incompatible)), "controller"
        ).async_snapshot()

async def test_request_polling_states(monkeypatch) -> None:
    """Durable request polling detects terminal failures."""
    monkeypatch.setattr("asyncio.sleep", AsyncMock())
    session = Session(
        Response(200, {"requestId": 7, "state": "QUEUED"}),
        Response(200, {"requestId": 7, "state": "PERSISTED"}),
    )
    await OpenBrewByWeightApi(session, "controller").async_wait_request(7)

    for payload, code in (
        ({"requestId": 7, "state": "FAILED"}, "PERSISTENCE_FAILED"),
        ({"requestId": 8, "state": "PERSISTED"}, "REQUEST_SUPERSEDED"),
    ):
        with pytest.raises(RequestRejected) as raised:
            await OpenBrewByWeightApi(Session(Response(200, payload)), "controller").async_wait_request(7)
        assert raised.value.code == code


async def test_failures_are_logged_with_their_code(caplog) -> None:
    """Rejections and unconfirmed commands name the cause in the log."""
    api = OpenBrewByWeightApi(
        Session(Response(409, {"error": "STALE_REVISION"})), "controller"
    )
    with pytest.raises(RequestRejected):
        await api.async_set_quick_settings({"cupProtectionEnabled": False}, 3)
    assert "PUT /quick-settings: STALE_REVISION (HTTP 409)" in caplog.text

    session = Session(Response(200, {"requestId": 6, "state": "PERSISTED"}))
    with pytest.raises(TimeoutError):
        await OpenBrewByWeightApi(session, "controller").async_wait_request(7, 0.01)
    assert "command 7 not confirmed within 0.01s (last seen 6 PERSISTED)" in caplog.text

    class BrokenSession:
        def request(self, *args, **kwargs):
            raise TimeoutError

    with pytest.raises(CannotConnect, match="TimeoutError"):
        await OpenBrewByWeightApi(BrokenSession(), "controller").async_snapshot()


async def test_all_mutation_shapes() -> None:
    """Every mutation uses the bounded open integration API shape."""
    persisted = Response(200, {"requestId": 9, "state": "PERSISTED"})
    session = Session(
        Response(202, {"requestId": 9}),
        persisted,
        Response(200, {}),
        Response(202, {"requestId": 10}),
        Response(200, {"requestId": 10, "state": "PERSISTED"}),
        Response(202, {"requestId": 11}),
        Response(200, {"requestId": 11, "state": "PERSISTED"}),
        Response(202, {"apiVersion": 1, "requestId": 12}),
    )
    api = OpenBrewByWeightApi(session, "controller")
    await api.async_configure_webhook("http://home/webhook")
    await api.async_test_webhook("proof")
    await api.async_select_preset(2)
    await api.async_set_quick_settings(
        {"brewByWeight": False, "cupProtectionEnabled": True}, 19
    )
    await api.async_restart()
    assert session.calls[0][0][:2] == (
        "PUT",
        "http://controller/api/v1/integration/webhook",
    )
    assert session.calls[2][1]["json"] == {"correlationId": "proof"}
    assert session.calls[5][1]["json"] == {
        "baseRevision": 19,
        "brewByWeight": False,
        "cupProtectionEnabled": True,
    }
    assert session.calls[7][1]["json"] == {}

    with pytest.raises(ProtocolError, match="requestId"):
        await OpenBrewByWeightApi(
            Session(Response(202, {})), "controller"
        ).async_select_preset(2)
    with pytest.raises(ProtocolError, match="restart"):
        await OpenBrewByWeightApi(
            Session(Response(200, {"requestId": True})), "controller"
        ).async_restart()


async def test_machine_power_is_queued_without_waiting() -> None:
    """Power is one POST; its result arrives by webhook, never by polling."""
    session = Session(Response(202, {"requestId": 13}), Response(202, {"requestId": 14}))
    api = OpenBrewByWeightApi(session, "controller")
    await api.async_set_machine_power(True)
    await api.async_set_machine_power(False)
    assert session.calls[0][0][:2] == (
        "POST",
        "http://controller/api/v1/integration/machine/power",
    )
    assert [call[1]["json"] for call in session.calls] == [{"on": True}, {"on": False}]
    with pytest.raises(ProtocolError, match="machine power"):
        await OpenBrewByWeightApi(
            Session(Response(200, {"requestId": 15})), "controller"
        ).async_set_machine_power(True)
    with pytest.raises(RequestRejected) as rejected:
        await OpenBrewByWeightApi(
            Session(Response(403, {"error": "MACHINE_POWER_DISABLED"})), "controller"
        ).async_set_machine_power(True)
    assert rejected.value.code == "MACHINE_POWER_DISABLED"


async def test_machine_standby_waits_for_the_save() -> None:
    """A standby rule change is a patch that waits until the controller saved it."""
    session = Session(
        Response(202, {"requestId": 21}),
        Response(200, {"requestId": 21, "state": "PERSISTED"}),
    )
    await OpenBrewByWeightApi(session, "controller").async_set_machine_standby(
        {"whenIdle": True, "idleMinutes": 90}
    )
    assert session.calls[0][0][:2] == (
        "PUT",
        "http://controller/api/v1/integration/machine/standby",
    )
    assert session.calls[0][1]["json"] == {"whenIdle": True, "idleMinutes": 90}


TOKEN = "0123456789abcdef0123456789abcdef"


async def test_stored_token_is_sent_as_bearer() -> None:
    """Every integration request carries the stored token."""
    session = Session(Response(200, fixture("integration_presets.json")))
    await OpenBrewByWeightApi(session, "controller", TOKEN).async_presets()
    assert session.calls[0][1]["headers"] == {
        "Accept": "application/json",
        "Authorization": f"Bearer {TOKEN}",
    }


async def test_revoked_token_raises_auth_required() -> None:
    api = OpenBrewByWeightApi(
        Session(Response(401, {"error": "INTEGRATION_AUTH_REQUIRED"})), "controller"
    )
    with pytest.raises(AuthRequired):
        await api.async_presets()


@pytest.mark.parametrize(
    ("response", "required"),
    [
        (Response(200, {"apiVersion": 1, "authRequired": True}), True),
        (Response(200, {"apiVersion": 1, "authRequired": False}), False),
        (Response(404, {"error": "NOT_FOUND"}), False),
    ],
)
async def test_auth_required_reads_info(response: Response, required: bool) -> None:
    session = Session(response)
    assert await OpenBrewByWeightApi(session, "controller").async_auth_required() is required
    assert session.calls[0][0] == ("GET", "http://controller/api/v1/integration/info")


async def test_auth_required_handles_old_firmware_and_errors() -> None:
    """Firmware without /info answers 404, sometimes without JSON."""
    not_json = Response(404, b"<html>")
    api = OpenBrewByWeightApi(Session(not_json), "controller")
    assert await api.async_auth_required() is False
    with pytest.raises(RequestRejected):
        await OpenBrewByWeightApi(
            Session(Response(500, {})), "controller"
        ).async_auth_required()


async def test_password_exchange() -> None:
    session = Session(Response(200, {"apiVersion": 1, "token": TOKEN}))
    assert await OpenBrewByWeightApi(session, "c").async_exchange_password("pw") == TOKEN
    assert session.calls[0][0] == ("POST", "http://c/api/v1/integration/auth")
    assert session.calls[0][1]["json"] == {"password": "pw"}
    assert "Authorization" not in session.calls[0][1]["headers"]
    for response, outcome in (
        (Response(200, {"apiVersion": 1, "token": "SHORT"}), ProtocolError),
        (Response(401, {"error": "DEVICE_PASSWORD_INVALID"}), RequestRejected),
        (Response(429, {"error": "AUTH_COOLDOWN"}), RequestRejected),
    ):
        with pytest.raises(outcome):
            await OpenBrewByWeightApi(Session(response), "c").async_exchange_password(
                "pw"
            )
    not_required = Response(409, {"error": "AUTH_NOT_REQUIRED"})
    assert (
        await OpenBrewByWeightApi(Session(not_required), "c").async_exchange_password(
            "pw"
        )
        is None
    )


async def test_pairing_start_and_state() -> None:
    session = Session(
        Response(200, {"apiVersion": 1, "id": 3735928559, "code": "0421", "expiresInS": 120}),
        Response(200, {"apiVersion": 1, "state": "pending"}),
        Response(200, {"apiVersion": 1, "state": "approved", "token": TOKEN}),
        Response(200, {"apiVersion": 1, "state": "denied"}),
    )
    api = OpenBrewByWeightApi(session, "c")
    assert await api.async_start_pairing() == (3735928559, "0421", 120)
    assert session.calls[0][1]["json"] == {}
    assert await api.async_pairing_state(3735928559) == ("pending", None)
    assert session.calls[1][0] == (
        "GET",
        "http://c/api/v1/integration/pair?id=3735928559",
    )
    assert await api.async_pairing_state(3735928559) == ("approved", TOKEN)
    assert await api.async_pairing_state(3735928559) == ("denied", None)
    for response in (
        Response(200, {"apiVersion": 1, "id": 1, "code": "12345", "expiresInS": 120}),
        Response(200, {"apiVersion": 1, "id": True, "code": "1234", "expiresInS": 120}),
    ):
        with pytest.raises(ProtocolError):
            await OpenBrewByWeightApi(Session(response), "c").async_start_pairing()
    with pytest.raises(ProtocolError):
        await OpenBrewByWeightApi(
            Session(Response(200, {"state": "maybe"})), "c"
        ).async_pairing_state(1)
    with pytest.raises(ProtocolError):
        await OpenBrewByWeightApi(
            Session(Response(200, {"state": "approved"})), "c"
        ).async_pairing_state(1)
    with pytest.raises(RequestRejected) as raised:
        await OpenBrewByWeightApi(
            Session(Response(429, {"error": "PAIRING_BUSY"})), "c"
        ).async_start_pairing()
    assert raised.value.code == "PAIRING_BUSY"
    assert (
        await OpenBrewByWeightApi(
            Session(Response(409, {"error": "AUTH_NOT_REQUIRED"})), "c"
        ).async_start_pairing()
        is None
    )


async def test_redirects_are_not_followed() -> None:
    """A redirect would carry a request, password included, to another address."""
    session = Session(Response(200, fixture("integration_snapshot.json")))
    await OpenBrewByWeightApi(session, "controller").async_snapshot()
    assert session.calls[0][-1]["allow_redirects"] is False


async def test_a_pairing_state_of_the_wrong_type_is_a_protocol_error() -> None:
    api = OpenBrewByWeightApi(Session(Response(200, {"state": ["pending"]})), "controller")
    with pytest.raises(ProtocolError, match="pairing state"):
        await api.async_pairing_state(1)
