# ovos-PHAL-plugin-alsa documentation

<!-- agent-hint
covers: the reading order of the pages
source: pyproject.toml, ovos_PHAL_plugin_alsa/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

The plugin lets OpenVoiceOS read, set and mute the volume of an ALSA mixer through bus messages.
The [README](../README.md) gives the install steps and the configuration.

| Page | What you get there |
| :--- | :--- |
| [Bus messages](bus-messages.md) | Each message that the plugin handles and publishes, its data and the session rule |
| [Loading and mixer](loading.md) | When PHAL loads the plugin, which mixer it controls and what the first start does |
