"""Compare the documentation tables with the plugin source, without an import of the package."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_PHAL_plugin_wallpaper_manager"
TREE = ast.parse((PACKAGE / "__init__.py").read_text(encoding="utf-8"))
errors = []


def topic(node):
    """A topic literal or f-string; each f-string field reads as {provider}."""
    if isinstance(node, ast.Constant):
        return node.value
    return "".join(p.value if isinstance(p, ast.Constant) else "{provider}" for p in node.values)


def is_call(node, attr):
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == attr


def rows(page, heading):
    """Cells of each body row of the first table under a heading."""
    text = (ROOT / page).read_text(encoding="utf-8")
    section = text.split(f"\n{heading}\n", 1)[1]
    table = re.search(r"(?:^\|.*\n)+", section, re.M).group(0).splitlines()[2:]
    return [[c.strip() for c in line.strip("|").split("|")] for line in table]


def names(cell):
    return set(re.findall(r"`([^`]+)`", cell))


def compare(what, documented, source):
    print(f"{what}: {len(documented)} documented, {len(source)} in the source")
    if documented != source:
        errors.append(f"{what}: documented {documented!r}, source {source!r}")


methods = {n.name: n for n in ast.walk(TREE) if isinstance(n, ast.FunctionDef)}
received, sent = {}, set()
for node in ast.walk(TREE):
    if is_call(node, "on") and isinstance(node.args[0], ast.Constant):
        handler = methods[node.args[1].attr]
        calls = [n for n in ast.walk(handler) if isinstance(n, ast.Call)]
        reads = {c.args[0].value for c in calls
                 if is_call(c, "get") and ast.unparse(c.func.value) == "message.data"}
        replies = set()
        for call in calls:
            if is_call(call, "response"):
                data = call.args[0] if call.args else next(k.value for k in call.keywords if k.arg == "data")
                replies |= {key.value for key in data.keys}
        received[node.args[0].value] = (reads, replies)
    if is_call(node, "emit"):
        message = node.args[0]
        if isinstance(message, ast.Call) and not is_call(message, "response"):
            sent.add(topic(message.args[0]))

documented = {names(r[0]).pop(): (names(r[1]), names(r[2]))
              for r in rows("docs/bus-messages.md", "## Messages the manager receives")}
compare("received messages (data, reply)", documented, received)
compare("sent messages", {names(r[0]).pop() for r in rows("docs/bus-messages.md", "## Messages the manager sends")},
        sent)

defaults = {}
for node in ast.walk(TREE):
    if isinstance(node, ast.BoolOp) and is_call(node.values[0], "get") \
            and ast.unparse(node.values[0].func.value) == "self.config":
        value = node.values[1]
        if isinstance(value, ast.JoinedStr):
            default = json.dumps("<storage folder>" + value.values[-1].value)
        else:
            default = json.dumps(value.value)
        defaults[node.values[0].args[0].value] = default
# `enabled` comes from PHALValidator in ovos-plugin-manager, not from this source
table = {names(r[0]).pop(): names(r[1]).pop() for r in rows("README.md", "## Configuration")}
table.pop("enabled")
compare("config defaults", table, defaults)

pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
entry_points = set(pyproject["project"]["entry-points"]["opm.phal"])
config_block = re.search(r"```json\n(.*?)```", (ROOT / "README.md").read_text(encoding="utf-8"), re.S).group(1)
compare("config section under PHAL", set(json.loads(config_block)["PHAL"]), entry_points)

compare("bundled images", {names(r[0]).pop() for r in rows("docs/wallpapers.md", "## Storage folder")},
        {p.name for p in (PACKAGE / "wallpapers").iterdir()})

known = set(received) | sent
for page in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
    for block in re.findall(r"```python\n(.*?)```", page.read_text(encoding="utf-8"), re.S):
        code = ast.parse(block)
        for node in ast.walk(code):
            if isinstance(node, ast.Call) and (is_call(node, "forward") or is_call(node, "add_event")
                                               or getattr(node.func, "id", "") == "Message"):
                name = topic(node.args[0])
                if name not in known:
                    errors.append(f"{page.name}: example uses unknown topic {name}")
    print(f"python examples parsed and topics checked: {page.name}")

for error in errors:
    print("DIFF", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
