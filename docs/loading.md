# Loading and mixer

<!-- agent-hint
covers: the entry point, the load test, mixer selection, mute support and the first start
source: pyproject.toml, ovos_PHAL_plugin_alsa/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/bus-messages.md
-->

Use this page when the plugin does not load or when it controls the wrong mixer.
It tells you when PHAL loads the plugin and what the plugin does at start.

## Entry point

The package registers the name `ovos-PHAL-plugin-alsa` as a PHAL entry point.
Use this name as the key in the `PHAL` section of `mycroft.conf`.

Release 0.1.6 registers the name in the `ovos.plugin.phal` group.
The prereleases after 0.1.6 register it in the `opm.phal` group.
`ovos-plugin-manager` 2.1.0 and later reads both groups.

## When the plugin loads

PHAL runs a test of the plugin before it loads the plugin.

| PulseAudio found | `ovos-PHAL-plugin-pulseaudio` installed | This plugin loads |
| :--- | :--- | :--- |
| no | no | yes |
| no | yes | yes |
| yes | no | yes |
| yes | yes | no |

PulseAudio counts as found when one of these is true:

- The `pulseaudio` program is on the `PATH`.
- A line of the process list contains `pulseaudio`.

The test reads only the installed plugins, not their configuration.
If you disable the PulseAudio plugin but keep it installed, this plugin still does not load.
`"enabled": true` does not change the result of the test.
`"enabled": false` stops the load of this plugin.

## Which mixer it controls

The plugin takes the first name that `alsaaudio.mixers()` returns.
It passes no sound card and no device to `pyalsaaudio`, so `pyalsaaudio` uses its default.
No configuration key changes this choice.

Run this command in the PHAL environment to see the name:

```bash
python -c "import alsaaudio; print(alsaaudio.mixers()[0])"
```

If the plugin cannot open that control, it tries `Master`.
If the list is empty, or if both controls fail, the plugin fails to load.
PHAL then logs `failed to load PHAL plugin: ovos-PHAL-plugin-alsa`.

The plugin reads the volume of the first channel of the mixer.

## Mute support

Mute works when the switch capabilities of the mixer include one of these names:

- `Mute`
- `Playback Mute`
- `Joined Playback Mute`

## First start

On its first start, the plugin sets the volume to `default_volume`.
It also asks for the volume change sound.
It then writes `first_boot` as `false` to its settings file:

```text
~/.config/OpenVoiceOS/ovos-PHAL-plugin-alsa.json
```

If `XDG_CONFIG_HOME` is set, the file is in that folder instead of `~/.config`.

A later change of `default_volume` has no effect.
To apply it, delete the settings file and restart PHAL.

---

[← Prev](bus-messages.md) · [Home](index.md)
