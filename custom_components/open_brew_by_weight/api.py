"""Asynchronous client for the controller integration API."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from typing import Any
from urllib.parse import urlsplit

from aiohttp import (
    ClientConnectorCertificateError,
    ClientError,
    ClientResponse,
    ClientSession,
    ClientTimeout,
)
from yarl import URL

from .models import DeviceSnapshot, PresetState, ProtocolError, ShotDetail

_LOGGER = logging.getLogger(__package__)

# Far above anything the controller answers; a device on the network can send more.
MAX_RESPONSE_BYTES = 256 * 1024


async def _read_capped(response: ClientResponse) -> bytes:
    """Read a whole answer, whatever length it claims, up to the limit."""
    body = b""
    while len(body) <= MAX_RESPONSE_BYTES and (
        chunk := await response.content.read(MAX_RESPONSE_BYTES + 1 - len(body))
    ):
        body += chunk
    if len(body) > MAX_RESPONSE_BYTES:
        raise ValueError("controller response is too large")
    return body


class ApiError(Exception):
    """Base controller API error."""


class CannotConnect(ApiError):
    """The controller could not be reached."""


class IncompatibleApi(ApiError):
    """The controller API is not compatible."""


class CompanionUntrusted(ApiError):
    """The companion's HTTPS certificate no longer chains to the authority HA trusted."""


class RequestRejected(ApiError):
    """A mutation was rejected with a stable controller code."""

    def __init__(self, code: str, status: int) -> None:
        super().__init__(code)
        self.code = code
        self.status = status


class AuthRequired(RequestRejected):
    """The controller login is on and the stored token is missing or revoked."""


TOKEN_PATTERN = re.compile(r"^[0-9a-f]{32}$")
PAIRING_STATES = frozenset({"pending", "approved", "denied", "expired", "unknown"})
# Expected while the controller is briefly busy; the caller asks again later.
TRANSIENT_CODES = frozenset({"SHOT_CURVE_BUSY"})
# The companion offers its certificate authority in clear and its archive over HTTPS only.
COMPANION_CA_PATH = "/openbrewbyweight-ca.crt"
COMPANION_STATS_PATH = "/__companion/archive/stats"
MAX_CA_BYTES = 16 * 1024


def describe_error(err: BaseException) -> str:
    """Name an error even when its message is empty (timeouts)."""
    return str(err) or type(err).__name__


def normalize_host(value: str) -> str:
    """Accept only a host/IP, with an optional port."""
    candidate = value.strip()
    parsed = urlsplit(f"//{candidate}")
    if (
        not candidate
        or len(candidate) > 253
        or parsed.scheme
        or parsed.username
        or parsed.password
        or not parsed.hostname
        or parsed.path
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("invalid host")
    try:
        port = parsed.port
    except ValueError as err:
        raise ValueError("invalid port") from err
    return (
        f"[{parsed.hostname}]:{port}"
        if ":" in parsed.hostname and port
        else (parsed.hostname if port is None else f"{parsed.hostname}:{port}")
    )


class OpenBrewByWeightApi:
    """Bounded, session-injected local REST client."""

    def __init__(
        self, session: ClientSession, host: str, token: str | None = None
    ) -> None:
        self._session = session
        self.host = normalize_host(host)
        self.token = token
        self._base = f"http://{self.host}/api/v1/integration"

    async def _json(
        self,
        method: str,
        path: str = "",
        *,
        body: dict[str, Any] | None = None,
    ) -> tuple[int, dict[str, Any]]:
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            async with self._session.request(
                method,
                self._base + path,
                json=body,
                headers=headers,
                allow_redirects=False,
                timeout=ClientTimeout(total=10),
            ) as response:
                return await self._decode(response)
        except (TimeoutError, ClientError) as err:
            _LOGGER.debug("%s %s failed: %s", method, path or "/", describe_error(err))
            raise CannotConnect(describe_error(err)) from err
        except RequestRejected as err:
            _LOGGER.log(
                logging.DEBUG if err.code in TRANSIENT_CODES else logging.WARNING,
                "Controller rejected %s %s: %s (HTTP %s)",
                method, path or "/", err.code, err.status,
            )
            raise

    @staticmethod
    async def _decode(response: ClientResponse) -> tuple[int, dict[str, Any]]:
        try:
            payload = json.loads(await _read_capped(response))
        except (ValueError, RecursionError) as err:
            if response.status >= 400:
                raise RequestRejected("UNKNOWN", response.status) from err
            raise ProtocolError("controller response is not JSON") from err
        if not isinstance(payload, dict):
            raise ProtocolError("controller response must be an object")
        if response.status >= 400:
            code = payload.get("error")
            code = code if isinstance(code, str) else "UNKNOWN"
            if code == "INTEGRATION_AUTH_REQUIRED":
                raise AuthRequired(code, response.status)
            raise RequestRejected(code, response.status)
        return response.status, payload

    async def async_auth_required(self) -> bool:
        """Ask whether the controller wants a token; firmware without /info never does."""
        try:
            _, payload = await self._json("GET", "/info")
        except RequestRejected as err:
            if err.status == 404:
                return False
            raise
        return payload.get("authRequired") is True

    @staticmethod
    def _token(payload: dict[str, Any]) -> str:
        token = payload.get("token")
        if not isinstance(token, str) or not TOKEN_PATTERN.fullmatch(token):
            raise ProtocolError("controller returned an invalid token")
        return token

    async def _access(self, path: str, body: dict[str, Any]) -> dict[str, Any] | None:
        """POST an access route; None when the login was turned off meanwhile."""
        try:
            _, payload = await self._json("POST", path, body=body)
        except RequestRejected as err:
            if err.code == "AUTH_NOT_REQUIRED":
                return None
            raise
        return payload

    async def async_exchange_password(self, password: str) -> str | None:
        """Trade the device password, once, for the integration token."""
        payload = await self._access("/auth", {"password": password})
        return None if payload is None else self._token(payload)

    async def async_start_pairing(self) -> tuple[int, str, int] | None:
        """Open a pairing request; return its id, code, and lifetime in seconds."""
        payload = await self._access("/pair", {})
        if payload is None:
            return None
        pairing_id, code, expires = (
            payload.get("id"), payload.get("code"), payload.get("expiresInS")
        )
        if (
            isinstance(pairing_id, bool)
            or not isinstance(pairing_id, int)
            or not isinstance(code, str)
            or not re.fullmatch(r"[0-9]{4}", code)
            or isinstance(expires, bool)
            or not isinstance(expires, int)
        ):
            raise ProtocolError("pairing response is invalid")
        return pairing_id, code, expires

    async def async_pairing_state(self, pairing_id: int) -> tuple[str, str | None]:
        """Read a pairing request; an approved one carries the token exactly once."""
        _, payload = await self._json("GET", f"/pair?id={pairing_id}")
        state = payload.get("state")
        if not isinstance(state, str) or state not in PAIRING_STATES:
            raise ProtocolError("pairing state is invalid")
        return str(state), self._token(payload) if state == "approved" else None

    async def async_snapshot(self) -> DeviceSnapshot:
        _, payload = await self._json("GET")
        try:
            return DeviceSnapshot.from_dict(payload)
        except ProtocolError as err:
            if "API version" in str(err) or "capability" in str(err):
                raise IncompatibleApi from err
            raise

    async def async_presets(self) -> PresetState:
        _, payload = await self._json("GET", "/presets")
        return PresetState.from_dict(payload)

    async def async_last_shot(self) -> ShotDetail | None:
        """Read the newest shot as one Stats row with its curve."""
        _, payload = await self._json("GET", "/shots/last")
        return ShotDetail.from_dict(payload)

    async def async_shots_page(self) -> dict[str, Any]:
        """Read one bounded shots page carrying the firmware stats aggregate."""
        _, payload = await self._json("GET", "/shots?limit=1")
        return payload if isinstance(payload, dict) else {}

    async def async_stats_charts(self, window: int, preset: int) -> dict[str, Any]:
        """Read the Web UI Stats header for one window and chart preset."""
        _, payload = await self._json("GET", f"/stats?window={window}&preset={preset}")
        if not isinstance(payload.get("good"), int) or not isinstance(payload.get("stats"), dict):
            raise ProtocolError("stats charts response is invalid")
        return {"good": payload["good"], "stats": payload["stats"]}

    async def async_companion_ca(self, address: str) -> str:
        """The companion's certificate authority, read once in clear to trust its HTTPS."""
        try:
            async with self._session.request(
                "GET",
                URL.build(scheme="http", host=address, path=COMPANION_CA_PATH),
                allow_redirects=False,
                timeout=ClientTimeout(total=10),
            ) as response:
                status, body = response.status, await _read_capped(response)
        except (TimeoutError, ClientError, ValueError) as err:
            raise CannotConnect(describe_error(err)) from err
        text = body.decode("ascii", "replace")
        if status != 200 or len(body) > MAX_CA_BYTES or "-----BEGIN CERTIFICATE-----" not in text:
            raise ProtocolError("companion certificate authority is invalid")
        return text

    async def async_companion_stats(
        self, address: str, ssl_context: Any, window: int, preset: int, epoch: int
    ) -> dict[str, Any]:
        """Read the companion's whole-history Stats header once its copy reached `epoch`."""
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        url = URL.build(
            scheme="https",
            host=address,
            path=COMPANION_STATS_PATH,
            query={"window": window, "active": preset, "epoch": epoch},
        )
        try:
            async with self._session.request(
                "GET",
                url,
                headers=headers,
                ssl=ssl_context,
                allow_redirects=False,
                # The companion waits a few seconds for its copy to catch up.
                timeout=ClientTimeout(total=15),
            ) as response:
                _, payload = await self._decode(response)
        except ClientConnectorCertificateError as err:
            raise CompanionUntrusted(describe_error(err)) from err
        except (TimeoutError, ClientError) as err:
            raise CannotConnect(describe_error(err)) from err
        good, stats, synced = payload.get("good"), payload.get("stats"), payload.get("epoch")
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (good, synced)) or (
            not isinstance(stats, dict)
        ):
            raise ProtocolError("companion stats response is invalid")
        return {"good": good, "stats": stats, "epoch": synced}

    async def async_webhook_config(self) -> dict[str, Any]:
        _, payload = await self._json("GET", "/webhook")
        return payload

    async def async_wait_request(self, request_id: int, timeout: float = 10) -> None:
        observed: object = None
        state: object = None
        try:
            async with asyncio.timeout(timeout):
                while True:
                    _, payload = await self._json("GET", "/request")
                    observed = payload.get("requestId")
                    state = payload.get("state")
                    if observed == request_id and state == "PERSISTED":
                        return
                    if observed == request_id and state in ("FAILED", "CANCELED"):
                        raise RequestRejected("PERSISTENCE_FAILED", 500)
                    if isinstance(observed, int) and observed > request_id:
                        raise RequestRejected("REQUEST_SUPERSEDED", 409)
                    await asyncio.sleep(0.2)
        except RequestRejected as err:
            _LOGGER.warning(
                "Controller command %s not confirmed: %s (last seen %s %s)",
                request_id, err.code, observed, state,
            )
            raise
        except TimeoutError:
            _LOGGER.warning(
                "Controller command %s not confirmed within %ss (last seen %s %s)",
                request_id, timeout, observed, state,
            )
            raise

    async def _mutation(self, method: str, path: str, body: dict[str, Any]) -> None:
        _, payload = await self._json(method, path, body=body)
        request_id = payload.get("requestId")
        if isinstance(request_id, bool) or not isinstance(request_id, int):
            raise ProtocolError("mutation did not return requestId")
        await self.async_wait_request(request_id)

    async def async_configure_webhook(self, url: str, enabled: bool = True) -> None:
        await self.async_apply_webhook_config(
            {
                "enabled": enabled,
                "url": url if enabled else "",
                "brewState": enabled,
                "firstDrop": enabled,
                "end": enabled,
                "presetChanges": enabled,
                "deferDuringShot": False,
            }
        )

    async def async_apply_webhook_config(self, config: dict[str, Any]) -> None:
        """Apply a complete webhook snapshot through the durable command path."""
        fields = (
            "enabled",
            "url",
            "brewState",
            "firstDrop",
            "end",
            "presetChanges",
            "deferDuringShot",
        )
        await self._mutation("PUT", "/webhook", {key: config[key] for key in fields})

    async def async_test_webhook(self, correlation_id: str) -> None:
        await self._json(
            "POST",
            "/webhook/test",
            body={"correlationId": correlation_id},
        )

    async def async_select_preset(self, preset_id: int) -> None:
        await self._mutation("PUT", "/presets/active", {"id": preset_id})

    async def async_set_quick_settings(
        self, changes: dict[str, bool | str], base_revision: int
    ) -> None:
        """Apply Home Quick Settings as one patch and wait for confirmation."""
        await self._mutation(
            "PUT", "/quick-settings", {"baseRevision": base_revision, **changes}
        )

    async def async_set_machine_power(self, on: bool) -> None:
        """Queue turning the machine on or into standby.

        The controller answers once the cloud command is queued; the new state
        arrives with the machine_power webhook.
        """
        status, payload = await self._json("POST", "/machine/power", body={"on": on})
        request_id = payload.get("requestId")
        if (
            status != 202
            or isinstance(request_id, bool)
            or not isinstance(request_id, int)
        ):
            raise ProtocolError("machine power did not return requestId")

    async def async_set_machine_standby(self, changes: dict[str, bool | int]) -> None:
        """Change the machine's standby rules and wait for them to be saved."""
        await self._mutation("PUT", "/machine/standby", changes)

    async def async_restart(self) -> None:
        """Queue one safe restart without polling the rebooting controller."""
        status, payload = await self._json("POST", "/restart", body={})
        request_id = payload.get("requestId")
        if (
            status != 202
            or isinstance(request_id, bool)
            or not isinstance(request_id, int)
        ):
            raise ProtocolError("restart did not return requestId")
