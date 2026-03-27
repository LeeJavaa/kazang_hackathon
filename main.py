import asyncio
import network
import machine
from api import app

WIFI_SSID = 'YOUR_SSID'
WIFI_PASSWORD = 'YOUR_PASSWORD'
WIFI_TIMEOUT_S = 20


async def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    for _ in range(WIFI_TIMEOUT_S * 10):
        if wlan.isconnected():
            print('WiFi connected:', wlan.ifconfig()[0])
            return
        await asyncio.sleep(0.1)

    print('WiFi connection failed — rebooting in 5s')
    await asyncio.sleep(5)
    machine.reset()


async def main():
    await connect_wifi()
    await app.start_server(host='0.0.0.0', port=80, debug=False)


asyncio.run(main())
