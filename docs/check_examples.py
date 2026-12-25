#!/usr/bin/env python3
"""Compare the tables and names in the README and docs/ with the source files.

Reads the source as text and as an AST. Imports only the standard library.
Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "ovos_transcription_validator"
errors = []


def check(what, expected, found):
    if expected != found:
        errors.append(f"{what}: source {expected!r}, docs {found!r}")


def rows(page, header):
    """The cells of each row of the table whose first header cell is `header`."""
    lines = (ROOT / page).read_text(encoding="utf-8").splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(f"| {header} |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([c.strip() for c in line.strip("|").split("|")])
    return out


source = (PKG / "__init__.py").read_text(encoding="utf-8")
tree = ast.parse(source)
constants = {node.targets[0].id: node.value.value for node in tree.body
             if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)}
plugin = next(n for n in tree.body if isinstance(n, ast.ClassDef))
init = next(n for n in plugin.body if getattr(n, "name", "") == "__init__")
name, priority = (ast.literal_eval(d) for d in init.args.defaults)

# config keys and defaults
config = {}
for node in ast.walk(plugin):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        key = ast.literal_eval(node.args[0])
        config[key] = ast.literal_eval(node.args[1]) if len(node.args) > 1 else None
table = {}
for key, default, _ in rows("README.md", "Key"):
    default = default.strip("`")
    table[key.strip("`")] = None if default == "not set" else json.loads(default)
check("config keys", sorted(config), sorted(table))
for key in config:
    check(f"default of {key}", json.dumps(config[key]), json.dumps(table.get(key)))
print(f"config keys compared: {len(config)}")

# entry point, plugin name and mycroft.conf block
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
[(group, entries)] = project["entry-points"].items()
[(entry, target)] = entries.items()
readme = (ROOT / "README.md").read_text(encoding="utf-8")
block = json.loads(re.search(r"```json\n(.*?)```", readme, re.S).group(1))
check("sections of the README config", sorted([entry, name]),
      sorted(block["utterance_transformers"]))
for key in block["utterance_transformers"][name]:
    check(f"README config key {key} is read", True, key in config)
validation = (ROOT / "docs/validation.md").read_text(encoding="utf-8")
for needed in (plugin.name, group, f"priority to {priority}",
               constants["MISTRANSCRIPTION_CANCEL_WORD"]):
    check(f"validation.md names {needed}", True, needed in validation)
print(f"entry point compared: {entry} = {target}, settings name: {name}")

# default prompts
system = constants["STT_VALIDATION_PROMPT_SYSTEM"]
examples = re.findall(r'Language: (\w+)\s+Sentence: "(.*?)"\s+Answer: (\w+)', system)
documented = [tuple(c.strip("`") for c in r) for r in rows("docs/validation.md", "Language")]
check("prompt examples", examples, documented)
codes = re.findall(r"\((\w+)\)", re.search(r"multiple languages: (.*)", system).group(1))
line = re.search(r"names these languages: (.*)\.", validation).group(1)
check("prompt languages", codes, line.split(", "))
user = constants["STT_VALIDATION_PROMPT_USER_TEMPLATE"].strip()
check("user prompt", user, re.search(r"```text\n(.*?)\n```", validation, re.S).group(1))
print(f"prompt examples compared: {len(examples)}, languages: {len(codes)}")

# spoken prompts
folders = {p.parent.name: p.read_text(encoding="utf-8").splitlines()
           for p in PKG.glob("locale/*/say_again.dialog")}
listed = set()
for lang, text in rows("docs/rejection.md", "Language"):
    lang = lang.strip("`")
    listed.add(lang)
    if lang in folders:
        check(f"{lang} line is in its dialog file", True,
              text in [l.strip() for l in folders[lang]])
    else:
        check(f"{lang} has no folder", True,
              text.startswith(("Not supported", "No folder")))
check("locales with no row", set(), set(folders) - listed)
print(f"dialog folders compared: {len(folders)}")

for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
