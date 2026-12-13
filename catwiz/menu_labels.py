"""Shared menu-label rendering and display history."""

import builtins
import json
import os
import re

_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_original_print = None
_original_input = None
_history = []
_history_set = set()
_installed = False
_capture_enabled = True


def _config_path():
    folder = os.path.join(os.path.expanduser("~"), ".catwiz")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "menu_layout.json")


def _default_path():
    return os.path.join(os.path.dirname(__file__), "default_menu_layout.json")


def load_layout():
    result = {}
    for path in (_default_path(), _config_path()):
        try:
            with open(path, "r", encoding="utf-8") as stream:
                data = json.load(stream)
            if isinstance(data, dict):
                result.update({
                    str(key): str(value)
                    for key, value in data.items()
                    if isinstance(key, str) and isinstance(value, str)
                })
        except (OSError, ValueError, TypeError):
            pass
    return result


def save_local_layout(layout):
    path = _config_path()
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as stream:
        json.dump(layout, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    os.replace(temporary, path)


def translate_text(value):
    if not isinstance(value, str):
        return value
    layout = load_layout()
    if not layout:
        return value
    lines = value.splitlines(keepends=True)
    translated = []
    for line in lines:
        ending = "\n" if line.endswith("\n") else ""
        body = line[:-1] if ending else line
        clean = _ANSI.sub("", body)
        leading = clean[:len(clean) - len(clean.lstrip())]
        trailing = clean[len(clean.rstrip()):]
        key = clean.strip()
        replacement = key
        seen = {key}
        for _ in range(8):
            candidate = layout.get(replacement)
            if candidate is None or candidate in seen:
                break
            seen.add(candidate)
            replacement = candidate

        # Replace only the visible label, leaving surrounding ANSI color codes
        # and whitespace intact. This keeps cyan/yellow/etc. styling working.
        if replacement != key and key:
            visible_positions = []
            raw_index = 0
            while raw_index < len(body):
                ansi_match = _ANSI.match(body, raw_index)
                if ansi_match:
                    raw_index = ansi_match.end()
                else:
                    visible_positions.append(raw_index)
                    raw_index += 1
            visible = [body[pos] for pos in visible_positions]
            first = next(
                (i for i, char in enumerate(visible) if not char.isspace()),
                None,
            )
            last = next(
                (i for i in range(len(visible) - 1, -1, -1)
                 if not visible[i].isspace()),
                None,
            )
            if first is not None and last is not None:
                start = visible_positions[first]
                end = visible_positions[last] + 1
                body = body[:start] + replacement + body[end:]
        translated.append(body + ending)
    return "".join(translated)


def record_display(value):
    if not _capture_enabled or not isinstance(value, str):
        return
    for line in _ANSI.sub("", value).splitlines():
        item = line.strip()
        if item and item not in _history_set and len(item) <= 240:
            _history_set.add(item)
            _history.append(item)


def get_display_history():
    return list(_history)


def set_capture_enabled(enabled):
    global _capture_enabled
    _capture_enabled = bool(enabled)


def install_menu_labels():
    global _original_print, _original_input, _installed
    if _installed:
        return
    _original_print = builtins.print
    _original_input = builtins.input

    def translated_print(*args, **kwargs):
        rendered = [translate_text(arg) if isinstance(arg, str) else arg for arg in args]
        sep = kwargs.get("sep", " ")
        try:
            record_display(sep.join(str(item) for item in rendered))
        except Exception:
            pass
        return _original_print(*rendered, **kwargs)

    def translated_input(prompt=""):
        translated = translate_text(prompt) if isinstance(prompt, str) else prompt
        record_display(str(translated))
        return _original_input(translated)

    builtins.print = translated_print
    builtins.input = translated_input
    _installed = True
