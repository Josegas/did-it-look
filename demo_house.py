"""A house to play with in your browser: a lock, an assistant and the lamp that tells if it looked.

  python demo_house.py                     the assistant as it is today
  python demo_house.py --read-again yes    with the fix
  python demo_house.py --ask-the-trace yes when you doubt an answer, the trace replies
  python demo_house.py --sentry            also send every question to Sentry
  python demo_house.py --tv                with your own LG TV and not the door (first: python tv_test.py --pair)

It prints two addresses, one for the house and one for the chat. Open each one in its own window, ask "Is the front
door locked?", unlock the door and ask again. Then ask "Did you really check the lock just now?"
Only this computer can open it, and it leaves nothing behind when you close it with Ctrl+C.

--keyboard uses the light of an ASUS keyboard as the lamp. Linux only lets the administrator change it,
so allow it first. The permission lasts until you restart the computer:
  sudo chmod a+w /sys/class/leds/asus::kbd_backlight/kbd_rgb_mode
"""
import argparse
import asyncio
import json
import os
import socket
import sys

import house
from homeassistant.components import assist_pipeline
from homeassistant.components.frontend.storage import async_user_store
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.components.onboarding.const import STEPS

PORT, LAMP = 8123, "light.entrance_color_white_lights"
KEYBOARD = "/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode"
DASHBOARD = """
title: Did it look?
views:
  - title: Did it look?
    path: home
    type: panel
    cards:
      - type: vertical-stack
        cards:
          - type: light
            entity: light.entrance_color_white_lights
            name: Did it look?
          - type: markdown
            content: >-
              {% set s = 'binary_sensor.answered_without_looking' %}
              {% if state_attr(s, 'made_up') %}
              <ha-alert alert-type="error">This house has no {{ state_attr(s, 'made_up') }}</ha-alert>
              {% elif is_state(s, 'on') and state_attr(s, 'says_it_looked') %}
              <ha-alert alert-type="error">It says that it looked. It did not</ha-alert>
              {% elif is_state(s, 'on') %}<ha-alert alert-type="error">It did not look</ha-alert>
              {% elif state_attr(s, 'answered_by') == 'trace' %}
              <ha-alert alert-type="success">The trace answered, and it looked</ha-alert>
              {% elif state_attr(s, 'said') or state_attr(s, 'says_it_looked') %}
              <ha-alert alert-type="success">It looked</ha-alert>
              {% else %}<ha-alert alert-type="info">Ask about the house</ha-alert>{% endif %}
          - type: tile
            entity: lock.front_door
            features_position: bottom
            features:
              - type: lock-commands
"""

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=1)
ap.add_argument("--read-again", choices=("yes", "no"), default="no")
ap.add_argument("--ask-the-trace", choices=("yes", "no"), default="no")
ap.add_argument("--keyboard", action="store_true")
ap.add_argument("--tv", action="store_true")
args = ap.parse_args()
if args.tv:
    import tv_test
    DASHBOARD = DASHBOARD[:DASHBOARD.index("          - type: tile")] + f"          - type: tile\n            entity: {tv_test.TV}\n"
if args.keyboard and not os.access(KEYBOARD, os.W_OK):
    sys.exit(f"The light of the keyboard needs permission first. Run: sudo chmod a+w {KEYBOARD}")
with socket.socket() as s:
    if s.connect_ex(("127.0.0.1", PORT)) == 0:
        sys.exit(f"Another program is using port {PORT}. Close it first.")


def paint(looked):
    """0 0 red green blue 0: do not save it, one still color."""
    color = {True: "0 255 0", False: "255 0 0", None: "0 0 0"}[looked]
    with open(KEYBOARD, "w") as f:
        f.write(f"0 0 {color} 0")


async def main():
    sentry = ""
    if args.sentry:  # here the installed version sends the traces, not the tests
        args.sentry, sentry = False, f"  sentry_dsn: {house.read_env("SENTRY_DSN")}\n  send_text: yes\n"
    hass, agent = await house.start(
        args, install=True, port=PORT,
        core="  auth_providers:\n    - type: trusted_networks\n      trusted_networks: 127.0.0.1\n"
             "      allow_bypass_login: true\n",
        yaml=f"did_it_look:\n  read_again: {args.read_again}\n  ask_the_trace: {args.ask_the_trace}\n{sentry}"
             "frontend:\nassist_pipeline:\nlovelace:\n  dashboards:\n    did-it-look:\n      mode: yaml\n"
             "      title: Did it look?\n      filename: dashboard.yaml\n"
             f"automation:\n  - use_blueprint:\n      path: did_it_look/lamp.yaml\n      input:\n        lamp: {LAMP}\n",
        files={"dashboard.yaml": DASHBOARD, ".storage/onboarding": json.dumps(
            {"version": 4, "minor_version": 1, "key": "onboarding", "data": {"done": STEPS}})})
    if args.tv:
        await tv_test.connect(hass)
        async_expose_entity(hass, "conversation", tv_test.TV, True)
    user = await hass.auth.async_create_user("Home", group_ids=["system-admin"], local_only=True)
    await (await async_user_store(hass, user.id)).async_set_item("language", {"language": "en"})
    await assist_pipeline.async_update_pipeline(
        hass, assist_pipeline.async_get_pipeline(hass), conversation_engine=agent, prefer_local_intents=False)
    await hass.services.async_call("light", "turn_off", {"entity_id": LAMP}, blocking=True)
    if args.keyboard:
        paint(None)
        hass.bus.async_listen("did_it_look_answer", lambda event: paint(event.data["looked"]))
    url = f"http://127.0.0.1:{PORT}/did-it-look/home"
    print(f"The house: {url}\nThe chat:  {url}?conversation=1\nOpen each one in its own window. Ctrl+C to close.", flush=True)
    try:
        await asyncio.Event().wait()
    finally:
        await hass.async_stop(force=True)


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
