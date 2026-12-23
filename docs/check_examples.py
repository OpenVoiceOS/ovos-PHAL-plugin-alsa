#!/usr/bin/env python3
"""Compare the tables and names in the README and docs/ with the plugin source.

The script reads the source as text and as an AST. It does not import the package.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ovos_PHAL_plugin_alsa" / "__init__.py"
# read by the PHAL service, not by this repository
LOADER_KEYS = {"enabled"}

errors = []


def same(what, docs, code):
    print(f"compared {what}: {code}")
    if docs != code:
        errors.append(f"{what}: docs {docs!r} != source {code!r}")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def section(text, heading):
    return text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text):
    table = [line for line in text.splitlines() if line.startswith("|")]
    return [[c.strip() for c in line.strip("|").split("|")] for line in table[2:]]


def plain(cell):
    return cell.strip("`")


def calls(node, name):
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call) and ast.unparse(sub.func) == name:
            yield sub


tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
plugin = classes["AlsaVolumeControlPlugin"]
methods = {n.name: n for n in plugin.body if isinstance(n, ast.FunctionDef)}

handled = {c.args[0].value: c.args[1].attr
           for c in calls(methods["__init__"], "self.bus.on")}


def handler_data(method):
    data = {}
    for call in calls(method, "message.data.get"):
        data[call.args[0].value] = ast.literal_eval(call.args[1])
    for sub in ast.walk(method):
        if isinstance(sub, ast.Subscript) and ast.unparse(sub.value) == "message.data":
            data[sub.slice.value] = "required"
    return data


def docs_data(cell):
    data = {}
    for key, required, default in re.findall(r"`(\w+)`(?: (\(required\))| = `([^`]+)`)?", cell):
        data[key] = "required" if required else json.loads(default)
    return data


bus_page = read("docs/bus-messages.md")
table = {plain(r[0]): r[1] for r in rows(section(bus_page, "Messages the plugin handles"))}
same("handled topics", sorted(table), sorted(handled))
for topic, method in handled.items():
    if topic in table:
        same(f"data of {topic}", docs_data(table[topic]), handler_data(methods[method]))

published = {}
for call in calls(plugin, "message.response"):
    published["mycroft.volume.get.response"] = [k.value for k in call.args[0].keys]
play_uris = {ast.literal_eval(c.args[1])["uri"] for c in calls(plugin, "Message")
             if len(c.args) > 1 and c.args[0].value == "mycroft.audio.play_sound"}
table = {plain(r[0]): r[1] for r in rows(section(bus_page, "Messages the plugin publishes"))}
same("published topics", sorted(table),
     sorted([*published, "mycroft.audio.play_sound"]))
same("response keys", re.findall(r"`(\w+)`", table.get("mycroft.volume.get.response", "")),
     published["mycroft.volume.get.response"])
same("sound uri", set(re.findall(r"`(snd/[^`]+)`", table.get("mycroft.audio.play_sound", ""))),
     play_uris)

steps = {abs(ast.literal_eval(n.value))
         for name in ("increase_volume", "decrease_volume")
         for n in ast.walk(methods[name])
         if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Constant, ast.UnaryOp))}
same("step for percent 0", {int(v) for v in re.findall(r"by (\d+) percent\.\n- `increase` on", bus_page)},
     steps)

defaults = {c.args[0].value: ast.literal_eval(c.args[1])
            for c in calls(plugin, "self.config.get")}
readme = read("README.md")
config_rows = rows(section(readme, "Configuration"))
same("config keys", sorted(plain(r[0]) for r in config_rows),
     sorted(set(defaults) | LOADER_KEYS))
for key, default in defaults.items():
    cell = next((plain(r[1]) for r in config_rows if plain(r[0]) == key), "null")
    same(f"default of {key}", json.loads(cell), default)
print(f"not compared, read by the PHAL service: {sorted(LOADER_KEYS)}")

entry_points = tomllib.loads(read("pyproject.toml"))["project"]["entry-points"]["opm.phal"]
block = json.loads(re.search(r"```json\n(.*?)```", readme, re.S).group(1))
same("plugin names in the config block", sorted(block["PHAL"]), sorted(entry_points))
for name, keys in block["PHAL"].items():
    same(f"keys of {name}", {k: keys[k] for k in keys}, {k: defaults.get(k) for k in keys})

example = re.search(r"```python\n(.*?)```", readme, re.S).group(1)
example_topics = sorted({c.args[0].value for c in calls(ast.parse(example), "Message")})
same("topics of the README example", example_topics,
     [t for t in example_topics if t in handled])

mutes = []
for sub in ast.walk(classes["AlsaControl"]):
    if isinstance(sub, ast.Compare) and isinstance(sub.comparators[0], ast.Tuple):
        mutes = list(ast.literal_eval(sub.comparators[0]))
loading = read("docs/loading.md")
same("mute capabilities",
     re.findall(r"^- `([^`]+)`$", section(loading, "Mute support"), re.M), mutes)

settings = next(calls(methods["__init__"], "JsonConfigXDG"))
subfolder = next(k.value.value for k in settings.keywords if k.arg == "subfolder")
name = next(k.value.value for c in calls(methods["__init__"], "super().__init__")
            for k in c.keywords if k.arg == "name")
same("settings file", re.findall(r"~/\.config/\S+\.json", loading),
     [f"~/.config/{subfolder}/{name}.json"])

for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
