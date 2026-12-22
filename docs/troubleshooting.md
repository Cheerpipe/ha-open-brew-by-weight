# Troubleshooting

When something's off, it's almost always one of two things: the controller
can't reach Home Assistant, or something else is set as the controller's
webhook. This page helps you figure out which, and fix it.

## Common situations

### The controller doesn't show up under Discovered

Discovery relies on your network passing local announcements (mDNS). Many
mesh systems, guest networks, and hotel or office Wi-Fi block them.

- Make sure Home Assistant and the controller are on the same network, not
  one on the main network and the other on a guest or IoT network.
- Add it by hand instead: **Add integration → Open Brew by Weight**, and enter
  the controller's IP address. You'll find it in the controller's Web UI under
  **Admin → Network**, or in your router's list of connected devices. Its
  local name, `openbrewbyweight.local` unless you renamed it, also works on
  most networks.

### Setup says it couldn't use the address

Check the controller's address first. If it's right, Home Assistant doesn't have
an address the controller can use to reach it. Go to **Settings → System →
Network**, and under **Home Assistant URL** set *Local network* to an address like
`http://192.168.1.20:8123`. It must start with `http://` (the controller can't use
`https://`) and must be reachable from your LAN, not only from the internet.

### Setup asks whether to send updates to Home Assistant

The controller already sends its updates somewhere else: an old YAML package,
Node-RED, or a custom webhook. It can only send to one place. Turn on **Send
updates to Home Assistant** if Home Assistant should get them. If you leave it off,
nothing changes and the controller isn't added.

### Setup fails at the callback test

Home Assistant registered its webhook, but the test message from the
controller never arrived. Check that:

- the Internal URL above points at the right machine and port;
- nothing between the two blocks the connection, such as a firewall on the
  Home Assistant host or client isolation on the Wi-Fi access point;
- Home Assistant isn't only listening on a different network interface.

The Home Assistant log names the step that failed and the reason the
controller gave.

### Home Assistant asks for permission to connect

The controller's Web UI password is on, so Home Assistant needs your OK. Do
either of these and select **Submit**:

- Open the controller's Web UI. It asks whether Home Assistant may connect and
  shows a four-digit code. Tap **Allow** only if it matches the code Home
  Assistant shows.
- Type the controller password into Home Assistant. It's used once and not saved.

If the Web UI shows no request, reload it. A request lasts two minutes; after
that, select **Submit** in Home Assistant to start a new one.

What the messages mean:

- **That isn't the controller password.** Check for typos. It's the one you use to
  sign in to the Web UI and unlock **Admin**.
- **Too many wrong passwords.** Five wrong tries in a row pause password
  checks on the controller for 30 seconds, for everyone. Wait, then try again.
- **The controller is busy with another request to connect.** It handles one
  request at a time, and keeps a finished one for 30 seconds more. Wait two
  minutes and select **Submit** again, or type the controller password
  instead.
- **Not approved yet.** Tap **Allow** in the Web UI first, then **Submit**.
- **Someone denied the request** or **nobody approved it in time.** Select
  **Submit** to ask again.

If someone turns the Web UI password off while you're on this screen, setup
simply carries on without it.

### A reauthentication notice appeared

The controller stopped letting Home Assistant in. That happens when someone turns
on the Web UI password, taps **Disconnect** in **Admin → Access**, or restores the
factory password. Changing the controller password doesn't cause it.

Until you answer, the entities read *unavailable*; nothing is deleted and your
history stays. Open the notice under **Settings → Devices & services**, select
**Submit**, and approve Home Assistant the same way as during setup.

If the controller seems to forget Home Assistant again and again, check that
nobody else is connecting a second Home Assistant to it. The controller keeps
one Home Assistant key at a time, so each new connection replaces the previous
one.

### The firmware isn't compatible

The controller is running firmware too old to talk to this integration. Update
it from the controller's Web UI (**Admin → Firmware update**), then try again.

### Entities are unavailable

Home Assistant couldn't read from the controller. Usually it's powered off,
changed address, or dropped off Wi-Fi.

When a read fails, Home Assistant retries on its own after 5, 10, 20, 40, and
60 seconds, and stops as soon as one succeeds. After that it checks every
5 minutes, and an update from the controller, an action you take in Home
Assistant, or a reload of the integration brings it back sooner.

If the controller has a new IP address, Home Assistant picks it up from discovery
only when the Web UI password is off and nothing answers as that controller at
the old address. That way, another device on your network can't take its place.
Otherwise, open the integration and choose **Reconfigure** to enter the new
address.

### Values look stale after a shot

Updates are pushed by the controller and are best effort. If one was lost (a
Wi-Fi hiccup at the wrong moment), the sensors keep the previous shot until
the next update, the next action you take, or a reload. If this happens
often, the controller is probably struggling to reach Home Assistant; see
[Find the cause](#find-the-cause).

### A preset or switch change fails

During a shot, a rinse or a cleaning, the error says so. Try again when it ends.

For anything else, open **Settings → System → Logs** and search for Open Brew by
Weight. The controller's reason is there. The usual ones:

- **`STALE_REVISION`.** Home Assistant missed an earlier change, usually because
  updates from the controller aren't arriving. It catches up by itself, but if it
  keeps happening, see [Find the cause](#find-the-cause).
- **`REQUEST_BUSY`.** The controller was saving something else. Wait a moment and
  try again.

### A repair says your controller may not be sending updates

Home Assistant couldn't set up the new connection or go back to the old one. Open
**Reconfigure** and select **Submit** without changing anything.

## Find the cause

### Turn on debug logging

This shows each step of setup and every update that arrives from the
controller. Add to `configuration.yaml` and restart, or turn it on from the
integration's page with **Enable debug logging**:

```yaml
logger:
  logs:
    custom_components.open_brew_by_weight: debug
```

### Ask the controller

Open `http://<controller-address>/api/v1/integration/webhook` in a browser.
(While the Web UI password is on, the browser gets an
`INTEGRATION_AUTH_REQUIRED` error instead; use the Web UI log below.) The
`delivery` section tells you whether the controller is sending updates,
holding them back, or failing, and why. A failed update is retried after 3, 6,
and 9 seconds.

To keep a record of failures on the controller, open its Web UI, go to
**Diagnostic → Log → Logging settings**, and set **Kept in memory** to
**Warning**. With **Error**, only updates that were finally given up on are kept.

### Download diagnostics

On the device page, **Download diagnostics** saves a file with the
integration's state. Addresses, the webhook secret, and Home Assistant's key
for the controller are removed, so it's safe to attach to an issue.

## Still stuck?

[Open an issue](https://github.com/Cheerpipe/ha-open-brew-by-weight/issues)
with your Home Assistant, integration, and firmware versions, what you
expected, what happened, and the debug log around it. If the problem is with
the controller itself (scale connection, Web UI, shots not stopping), the
[firmware repository](https://github.com/Cheerpipe/Advanced-Shot-Stopper/issues)
is the better place.
