"""Check the installed distribution metadata without loading the ALSA driver."""

from importlib.metadata import metadata


def test_license_expression():
    assert metadata("ovos_PHAL_plugin_alsa")["License-Expression"] == "Apache-2.0"
