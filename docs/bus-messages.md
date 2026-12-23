# Bus messages

<!-- agent-hint
covers: handled and published bus topics, message data, volume rules and the session rule
source: ovos_PHAL_plugin_alsa/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/loading.md
-->

Use this page to control the volume from a skill, a script or another service.
It lists each message that the plugin handles and each message that it publishes.

```mermaid
flowchart TD
    M[mycroft.volume message] --> S{Session id equals the bus session id?}
    S -- no --> I[The plugin ignores the message]
    S -- yes --> A[The plugin reads or changes the ALSA mixer]
    A --> R[mycroft.volume.get.response]
```

The last step has one exception after a change, which [Sessions](#sessions) describes.

## Messages the plugin handles

| Topic | Data | Effect |
| :--- | :--- | :--- |
| `mycroft.volume.get` | none | Publishes the volume and the mute state |
| `mycroft.volume.set` | `percent` (required), `play_sound` = `true` | Unmutes and sets the volume |
| `mycroft.volume.increase` | `percent` = `0.1`, `play_sound` = `true` | Raises the volume by `percent` |
| `mycroft.volume.decrease` | `percent` = `-0.1`, `play_sound` = `true` | Lowers the volume by `percent` |
| `mycroft.volume.mute` | none | Mutes the mixer |
| `mycroft.volume.unmute` | none | Unmutes the mixer |
| `mycroft.volume.mute.toggle` | none | Changes the mute state to the opposite state |

## Volume rules

- `percent` is a fraction: `0.5` is 50 percent.
- The plugin keeps the volume between 0 and 100 percent, as a whole number.
- `play_sound` must be a JSON boolean.
- A `set` message without `percent` changes nothing.

The `increase` and `decrease` messages have these rules:

- For `decrease`, `0.2` and `-0.2` both lower the volume by 20 percent.
- For `increase`, a negative `percent` lowers the volume.
- A `percent` of `0` on `increase` or `decrease` changes the volume by 15 percent.
- `increase` on a muted mixer unmutes it, then counts from 0. The result is the step.
- `decrease` on a muted mixer unmutes it and sets the volume to 0.

A mixer with no mute switch ignores `mute`, `unmute` and `mute.toggle`.
The plugin then logs a warning and reports `muted` as `false`.

## Messages the plugin publishes

| Topic | Data |
| :--- | :--- |
| `mycroft.volume.get.response` | `percent`, `muted` |
| `mycroft.audio.play_sound` | `uri` = `snd/blop-mark-diangelo.wav` |

The plugin publishes `mycroft.audio.play_sound` before a `set`, `increase` or `decrease` change.
Send `play_sound` as `false` to prevent the sound.

`mycroft.volume.get.response` answers `mycroft.volume.get`.
The plugin also publishes it as a report after each change.

## Sessions

The plugin handles a message only when its session id equals the session id of the bus connection of the plugin.
A message without a session has the session id `default`.
The PHAL service on an OpenVoiceOS device also connects with the session id `default`.

As a result, a message with the session id of a HiveMind satellite does not change the volume of the server.

The report after a change has no session, so its session id is `default`.
The plugin therefore publishes that report only when its bus session id is `default`.

On a voice satellite, [hivemind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat) starts PHAL on its HiveMind connection when `ovos-PHAL` is installed.
That connection has its own session id.
The plugin changes the volume and answers `mycroft.volume.get` for that session.
It sends no report after a change.

---

[Home](index.md) · [Next →](loading.md)
