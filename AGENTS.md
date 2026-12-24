# ovos-PHAL-plugin-alsa

PHAL plugin that reads, sets and mutes the volume of an ALSA mixer in response to `mycroft.volume.*` bus messages.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_PHAL_plugin_alsa/__init__.py` | `AlsaValidator` (load test), `AlsaVolumeControlPlugin` (bus handlers), `AlsaControl` (mixer) |
| `ovos_PHAL_plugin_alsa/version.py` | version block that the release workflows write |
| `pyproject.toml` | dependencies and the `opm.phal` entry point |
| `test/test_alsa.py` | one mixer test, skipped with `@unittest.skip` |
| `test/test_ci_triggers.py` | checks the push triggers of the CI workflows |
| `docs/` | user pages and `check_examples.py` |
| `.github/workflows/` | callers of the shared `OpenVoiceOS/gh-automations` workflows, and `conventional-label.yml`, which labels pull requests |

## Setup and tests

`pyalsaaudio` needs the ALSA headers (`libasound2-dev`), as the workflows declare in `system_deps`.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test                                      # build-tests.yml
.venv/bin/python -m pytest --cov=ovos_PHAL_plugin_alsa test/         # coverage.yml
ruff check .                                                         # lint.yml
python3 docs/check_examples.py                                       # docs against the source
```

`opm-check.yml` checks the plugin entry point.
`license_check.yml`, `pip_audit.yml` and `repo-health.yml` run on pull requests to `dev`.

## Rules

- Work on a branch and open the pull request against `dev`.
- `test/test_ci_triggers.py` requires a `push` trigger for `dev` in `build-tests.yml`, `coverage.yml`,
  `license_check.yml`, `lint.yml`, `opm-check.yml` and `repo-health.yml`.
- Do not edit `version.py`.

## Releases

- A merged pull request to `dev` publishes an alpha (`release_workflow.yml`).
  A merge that changes only these files publishes nothing: Markdown files in the root, but not the changelog
  or a licence, and Markdown pages and images in `docs/`.
- A push to `master` publishes a stable release (`publish_stable.yml`).

## Docs

- A change of a bus topic, a data default or a config key also changes `README.md` and `docs/`.
  `docs/check_examples.py` compares them with the source.

## Behaviour to keep in mind

- Each bus handler returns early unless the session id of the message equals `bus.session_id`.
- The reports after a change are messages with no session, so they pass only on a `default` bus session.
- The load test skips this plugin when PulseAudio is present and `ovos-PHAL-plugin-pulseaudio` is installed.
