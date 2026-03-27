# CEO Office Status Indicator

A Raspberry Pi Pico 2W that drives a WaveShare 1.28" circular LCD (248×248px, GC9A01) to show the CEO's office status. State is controllable via a physical button **and** an HTTP API served directly from the Pico.

---

## Hardware

- **MCU:** Raspberry Pi Pico 2W
- **Display:** WaveShare 1.28" round LCD — 248×248px, GC9A01 driver (`russhughes/gc9a01_mpy`)
- **Button:** Cycles through states on press

---

## States

| State | Colour | Meaning |
|-------|--------|---------|
| `green` | Green | Come in |
| `purple` | Purple | Urgent only |
| `red` | Red | Do not enter |

### Red-state special options
When state is `red`, two extra options can be enabled:
- `show_middle_finger` — displays a middle finger on the LCD
- `show_text` — displays "Fuck Off" on the LCD

These are ignored for any other state.

## Display Modes

| Mode | Behaviour |
|------|-----------|
| `solid` | Constant colour |
| `ring` | Colour ring |
| `flash` | Colour flashes |

---

## Project Structure

```
main.py     Entry point — WiFi connection + asyncio task orchestration
api.py      HTTP API route handlers (Microdot)
state.py    Shared state singleton — READ THIS FIRST if you're a teammate
```

---

## For Teammates (LCD & Button Code)

All shared state lives in **`state.py`**. Import it and use `state.current` to know what to render:

```python
import state

# state.current is a dict:
# {
#   'state': 'green',            # 'red' | 'purple' | 'green'
#   'mode':  'solid',            # 'solid' | 'ring' | 'flash'
#   'show_middle_finger': False, # bool — only relevant when state == 'red'
#   'show_text': False,          # bool — only relevant when state == 'red'
# }
```

### What you need to implement

**1. `state.render_state()`** — fill in the body of this stub in `state.py`:

```python
def render_state():
    """Called by the API after every state/config change.
    Read state.current and update the LCD accordingly.
    """
    pass  # <-- your LCD code goes here
```

**2. Button handler** — when the button is pressed, cycle `state.current['state']` (red → purple → green → red) and then call `state.render_state()`. Leave `mode` and the red-only options unchanged.

**3. Register your async tasks in `main.py`** — add your button loop and display loop as asyncio tasks:

```python
async def main():
    await connect_wifi()
    server_task  = asyncio.create_task(app.start_server(host='0.0.0.0', port=80))
    button_task  = asyncio.create_task(your_button_loop())   # <-- add this
    display_task = asyncio.create_task(your_display_loop())  # <-- add this
    await server_task
```

> **Important:** Never busy-wait in your tasks. Always `await asyncio.sleep(...)` so the Microdot event loop stays responsive.

---

## API Reference

The Pico serves HTTP on **port 80**. Once booted, the assigned IP is printed to UART.

### `GET /health`
```json
{ "status": "ok", "uptime_ms": 12345 }
```

### `GET /state`
```json
{ "state": "red", "mode": "solid", "show_middle_finger": true, "show_text": false }
```

### `POST /state`
```json
{ "state": "red", "show_middle_finger": true, "show_text": false }
```
- `state` required
- `show_middle_finger` / `show_text` optional — **400 error if used with a non-red state**

### `GET /config`
```json
{ "mode": "flash" }
```

### `POST /config`
```json
{ "mode": "ring" }
```

---

## Setup & Deployment

### Prerequisites
```bash
pip install mpremote
```

### Install Microdot on the Pico
```bash
mpremote mip install microdot
```

### Configure WiFi
Edit `main.py` and set your credentials:
```python
WIFI_SSID = 'YOUR_SSID'
WIFI_PASSWORD = 'YOUR_PASSWORD'
```

### Deploy all files
```bash
mpremote cp state.py :state.py + cp api.py :api.py + cp main.py :main.py + soft-reset
```

### Find the Pico's IP
Open the REPL after boot — the IP is printed on successful WiFi connection:
```bash
mpremote
```

### Update a single file
```bash
mpremote cp api.py :api.py + soft-reset
```
