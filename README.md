# ovos-PHAL-plugin-alsa

<!-- agent-hint
covers: install, configuration, one bus example and HiveMind setup of the ALSA volume PHAL plugin
source: pyproject.toml, ovos_PHAL_plugin_alsa/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin controls the system volume through ALSA.
It reads, sets and mutes the volume when it receives `mycroft.volume.*` bus messages.
For voice control, also install [ovos-skill-volume](https://github.com/OpenVoiceOS/ovos-skill-volume).

## Install

The dependency `pyalsaaudio` builds from source.
It needs a C compiler and the ALSA development headers.
On Debian and Ubuntu, install the headers first:

```bash
sudo apt install libasound2-dev
```

Install the plugin in the environment that runs `ovos-PHAL`, then restart PHAL:

```bash
uv pip install ovos-PHAL-plugin-alsa
```

Release 0.1.6 needs `ovos-bus-client` below 2.0.0 and `ovos-plugin-manager` below 3.0.0.
If your environment has `ovos-bus-client` 2 or `ovos-plugin-manager` 3, allow prereleases:

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-alsa
```

The `linux` extra of `ovos-PHAL` also installs this plugin.

PHAL loads the plugin without a configuration entry.
The plugin does not load when both of these are true:

- The system has PulseAudio.
- [ovos-PHAL-plugin-pulseaudio](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio) is installed.

[When the plugin loads](docs/loading.md) gives the exact test.

## Configuration

The plugin reads its section of `mycroft.conf`:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-alsa": {
      "default_volume": 75
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `default_volume` | `75` | Volume in percent, from 0 to 100, that the plugin sets on its first start |
| `enabled` | not set | When `false`, PHAL does not load the plugin |

The plugin has no key that selects a sound card or a mixer.
It controls the [first mixer control that ALSA lists](docs/loading.md#which-mixer-it-controls).

## Example

This script sets the volume to half and prints the report that the plugin publishes after the change.
Run it on the device while PHAL runs:

```python
from ovos_bus_client import Message, MessageBusClient
bus = MessageBusClient()
bus.run_in_thread()
reply = bus.wait_for_response(Message("mycroft.volume.set", {"percent": 0.5}),
                              reply_type="mycroft.volume.get.response")
print(reply.data if reply else "no reply")
bus.close()
```

The reply data has two keys: `percent`, from 0 to 1, and `muted`.
[Bus messages](docs/bus-messages.md) lists each message and its data.

## HiveMind

The plugin also runs on a HiveMind satellite that runs PHAL.
To let the satellite send its volume to hivemind-core, allow the reply type on the server:

```bash
hivemind-core allow-msg mycroft.volume.get.response 1
```

Replace `1` with the node ID of the satellite.
On a satellite, the plugin answers `mycroft.volume.get`, but it sends no report after a change.
[Sessions](docs/bus-messages.md#sessions) explains the reason.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Bus messages](docs/bus-messages.md) | Each message that the plugin handles and publishes, its data and the session rule |
| [Loading and mixer](docs/loading.md) | When PHAL loads the plugin, which mixer it controls and what the first start does |
| [PHAL in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | How the PHAL service finds, configures and runs its plugins |

## License

Apache 2.0. See [LICENSE](LICENSE).
