"""Temporary interactive menu renaming and one-time GitHub publisher."""

import json
import re
import subprocess
import builtins
from pathlib import Path

from . import menu_labels


_INSTALLED = False
_EDITING = False


def _is_menu_prompt(prompt):
    text = re.sub(r"\x1b\[[0-9;]*m", "", str(prompt)).lower()
    return any(word in text for word in (
        "select option", "select browser", "select (", "choose browser",
        "select item", "select quality", "select photo", "select video",
        "select audio", "select [", "choose an option", "item numbers"
    ))


def _rename_screen():
    global _EDITING
    _EDITING = True
    menu_labels.set_capture_enabled(False)
    try:
        history = menu_labels.get_display_history()
        if not history:
            print("Nothing has been displayed to rename yet.")
            return

        layout = menu_labels.load_layout()
        print("\nRename displayed text")
        print("Choose a line number, type its replacement, and press Enter to save.")
        print("Press Enter at the line-number prompt when you are finished.\n")
        for index, item in enumerate(history, 1):
            shown = item
            if len(shown) > 110:
                shown = shown[:107] + "..."
            print(f"  {index:>3}. {shown}")

        while True:
            raw = input("\nLine number to rename (Enter to finish): ").strip()
            if not raw:
                break
            if not raw.isdigit() or not (1 <= int(raw) <= len(history)):
                print("Please enter a listed number.")
                continue

            old_text = history[int(raw) - 1]
            prefix_match = re.match(r"^((-?\d+|[A-Za-z])[.)]\s+)(.+)$", old_text)
            prefix = prefix_match.group(1) if prefix_match else ""
            editable_text = prefix_match.group(3) if prefix_match else old_text
            replacement = input(f"New text for '{editable_text}' (Enter to skip): ")
            if replacement == "":
                continue
            replacement = prefix + replacement

            # If this is already a translated label, update its original key too.
            matching_keys = [key for key, value in layout.items() if value == old_text]
            if matching_keys:
                for key in matching_keys:
                    layout[key] = replacement
            else:
                layout[old_text] = replacement

            menu_labels.save_local_layout(layout)
            print("Saved.")
    finally:
        menu_labels.set_capture_enabled(True)
        _EDITING = False


def install_menu_editor():
    global _INSTALLED
    if _INSTALLED:
        return
    original_input = builtins.input

    def menu_input(prompt=""):
        while True:
            response = original_input(prompt)
            if (
                not _EDITING
                and isinstance(response, str)
                and response.strip().lower() == "r"
                and _is_menu_prompt(prompt)
            ):
                _rename_screen()
                continue
            return response

    builtins.input = menu_input
    _INSTALLED = True


def _git(repo, *args, check=True):
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        errors="replace"
    )
    if check and result.returncode:
        detail = (result.stderr or result.stdout or "Git command failed").strip()
        raise RuntimeError(detail.splitlines()[-1][:300])
    return result


def _restore(repo, original_head):
    _git(repo, "reset", "--hard", original_head, check=False)
    _git(repo, "clean", "-f", "--", "catwiz/default_menu_layout.json", check=False)


def publish_layout():
    """Commit the new defaults, then remove this temporary editor in a second commit."""
    repo = Path(__file__).resolve().parent.parent
    defaults_path = repo / "catwiz" / "default_menu_layout.json"
    original_head = None

    try:
        if not (repo / ".git").exists():
            raise RuntimeError("This CatWiz installation is not a Git checkout. Reinstall it using the official installer first.")
        if _git(repo, "--version").returncode:
            raise RuntimeError("Git is not available.")
        branch = _git(repo, "branch", "--show-current").stdout.strip()
        if branch != "main":
            raise RuntimeError("Switch this CatWiz checkout to the main branch before publishing.")
        status = _git(repo, "status", "--porcelain").stdout.strip()
        if status:
            raise RuntimeError("The CatWiz source folder has local changes. Commit or stash them before publishing.")
        name = _git(repo, "config", "user.name", check=False).stdout.strip()
        email = _git(repo, "config", "user.email", check=False).stdout.strip()
        if not name or not email:
            raise RuntimeError("Git author details are not configured. Set git config user.name and user.email, then try again.")

        _git(repo, "fetch", "origin", "main")
        local_head = _git(repo, "rev-parse", "HEAD").stdout.strip()
        remote_head = _git(repo, "rev-parse", "origin/main").stdout.strip()
        if local_head != remote_head:
            raise RuntimeError("This installation is not up to date with GitHub. Run git pull, restart CatWiz, and try again.")

        original_head = local_head
        layout = menu_labels.load_layout()
        defaults_path.write_text(
            json.dumps(layout, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8"
        )
        _git(repo, "add", "catwiz/default_menu_layout.json")
        _git(repo, "commit", "-m", "Set default CatWiz menu layout")

        main_path = repo / "main.py"
        settings_path = repo / "catwiz" / "settings.py"
        main_text = main_path.read_text(encoding="utf-8")
        settings_text = settings_path.read_text(encoding="utf-8")

        main_text = re.sub(
            r"^from catwiz\.menu_editor import install_menu_editor\s*\n",
            "",
            main_text,
            flags=re.MULTILINE,
        )
        main_text = re.sub(
            r"^\s*install_menu_editor\(\)\s*\n",
            "",
            main_text,
            flags=re.MULTILINE,
        )
        settings_text = re.sub(
            r"^from \.menu_editor import publish_layout\s*\n",
            "",
            settings_text,
            flags=re.MULTILINE,
        )
        settings_text = settings_text.replace('        print("  G. Publish layout to GitHub")\n', "")
        settings_text = settings_text.replace(
            '("0", "1", "2", "3", "4", "5", "6", "7", "8", "G", "g")',
            '("0", "1", "2", "3", "4", "5", "6", "7", "8")'
        )
        settings_text = re.sub(
            r'^\s*if choice\.upper\(\) == "G":\s*\n'
            r'\s*publish_layout\(\)\s*\n'
            r'\s*continue\s*\n',
            "",
            settings_text,
            flags=re.MULTILINE,
        )
        settings_text = settings_text.replace(
            'Select option [1/2/3/4/5/6/7/8/G/0]',
            'Select option [1/2/3/4/5/6/7/8/0]'
        )
        if "install_menu_editor" in main_text or "publish_layout" in settings_text:
            raise RuntimeError("Could not safely remove the temporary editor hooks; no second commit was made.")

        main_path.write_text(main_text, encoding="utf-8")
        settings_path.write_text(settings_text, encoding="utf-8")
        _git(repo, "rm", "catwiz/menu_editor.py")
        _git(repo, "add", "main.py", "catwiz/settings.py")
        _git(repo, "commit", "-m", "Remove temporary menu layout editor")

        pushed = _git(repo, "push", "origin", "main", check=False)
        if pushed.returncode:
            detail = (pushed.stderr or pushed.stdout or "GitHub push failed").strip()
            _restore(repo, original_head)
            raise RuntimeError("GitHub rejected the push: " + detail.splitlines()[-1][:220])

        print("Your menu layout is now the default on GitHub.")
        print("Both commits were pushed. CatWiz will restart without the temporary R/G controls.")
        raise SystemExit(75)

    except SystemExit:
        raise
    except Exception as error:
        if original_head:
            _restore(repo, original_head)
        print(f"Could not publish the menu layout: {error}")
        print("Your current local menu customisations have been kept.")
