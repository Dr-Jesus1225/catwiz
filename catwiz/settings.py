 
"""The Settings menu."""

import subprocess
import os
import shutil
import sys

from .navigation import BackToMenu
from .ui import BANNER, CYAN, RESET, YELLOW, ask_yes_no, clear_screen, print_green
from .uninstaller import uninstall_menu
from .updater import update_menu
from .system import (
    get_default_download_dir,
    get_download_dir,
    set_download_dir,
    get_auto_update_check,
    set_auto_update_check
)
from .shortcuts import change_shortcut
from .cookies import browser_cookies_menu
from .logging_export import export_diagnostics
def reinstall_menu():
    print(f"\n{CYAN}--------------------------------------{RESET}")
    print(" Reinstall CatWiz")
    print("  1. Run the official GitHub installer (repair/update)")
    print("  2. Uninstall CatWiz, then reinstall")
    print("  0. Back")
    print(f"{CYAN}--------------------------------------{RESET}")
    choice = input(f"{YELLOW}Select option [1/2/0]:{RESET} ").strip()
    if choice == "0":
        return
    if choice == "1":
        if not ask_yes_no("Run the official CatWiz installer from GitHub?"):
            print_green("Cancelled.")
            return
        from .reinstall import run_github_installer
        run_github_installer()
    elif choice == "2":
        if not ask_yes_no("Remove the CatWiz program and shortcut, then reinstall it? Other tools and your downloads will be kept."):
            print_green("Cancelled.")
            return
        uninstall_menu(reinstall=True)
    else:
        print_green("Invalid option selected.")


def clear_cache():
    print()
    if not ask_yes_no(
        "Clear yt-dlp cache? Downloaded media will not be affected."
    ):
        print_green("Cancelled.")
        return

    try:
        result = subprocess.run(
            [sys.executable, "-m", "yt_dlp", "--rm-cache-dir"],
            capture_output=True,
            text=True,
            errors="replace",
        )

        if result.returncode == 0:
            print_green("yt-dlp cache cleared.")
        else:
            details = (result.stderr or result.stdout or "Unknown error").strip()
            reason = details.splitlines()[-1] if details else "Unknown error"
            print(f"{YELLOW}Could not clear cache: {reason}{RESET}")

    except OSError as e:
        print(f"{YELLOW}Could not clear cache: {e}{RESET}")


AUDIO_EXTENSIONS = {
    '.mp3', '.m4a', '.aac', '.flac',
    '.wav', '.opus', '.ogg', '.wma'
}

VIDEO_EXTENSIONS = {
    '.mp4', '.mkv', '.webm', '.mov',
    '.avi', '.m4v', '.flv', '.wmv'
}

THUMBNAIL_EXTENSIONS = {
    '.jpg', '.jpeg', '.png', '.webp',
    '.avif', '.bmp', '.gif'
}


def get_file_category(filename):
    ext = os.path.splitext(filename)[1].lower()

    if ext in AUDIO_EXTENSIONS:
        return 'Audios'

    if ext in VIDEO_EXTENSIONS:
        return 'Videos'

    if ext in THUMBNAIL_EXTENSIONS:
        return 'Thumbnails'

    return None


def move_downloaded_files(new_location):
    """Move only files inside CatWiz-owned folders to the new CatWiz folder.

    The user's general Downloads directory and unrelated folders are never
    scanned: file extensions alone cannot establish that a file belongs to
    CatWiz.
    """
    default_dir = get_default_download_dir()
    old_catwiz_dir = os.path.join(default_dir, 'CatWiz')
    new_location = os.path.abspath(os.path.expanduser(new_location))
    new_catwiz_dir = (
        new_location
        if os.path.basename(os.path.normpath(new_location)).lower() == 'catwiz'
        else os.path.join(new_location, 'CatWiz')
    )

    sources = []
    if os.path.isdir(old_catwiz_dir):
        # Older CatWiz versions may have placed media directly in CatWiz/.
        try:
            for filename in os.listdir(old_catwiz_dir):
                source = os.path.join(old_catwiz_dir, filename)
                if os.path.isfile(source):
                    category = get_file_category(filename)
                    if category:
                        sources.append((source, category))
        except OSError:
            pass

        # Also migrate the established category folders only.
        for category in ('Audios', 'Videos', 'Thumbnails'):
            directory = os.path.join(old_catwiz_dir, category)
            if not os.path.isdir(directory):
                continue
            try:
                for filename in os.listdir(directory):
                    source = os.path.join(directory, filename)
                    actual_category = get_file_category(filename)
                    if os.path.isfile(source) and actual_category:
                        sources.append((source, actual_category))
            except OSError:
                continue

    moved = 0
    failed = 0
    for source, category in sources:
        try:
            destination_dir = os.path.join(new_catwiz_dir, category)
            os.makedirs(destination_dir, exist_ok=True)
            destination = os.path.join(destination_dir, os.path.basename(source))
            if os.path.exists(destination):
                name, ext = os.path.splitext(destination)
                counter = 1
                while os.path.exists(f"{name}_{counter}{ext}"):
                    counter += 1
                destination = f"{name}_{counter}{ext}"
            if os.path.abspath(source) == os.path.abspath(destination):
                continue
            shutil.move(source, destination)
            moved += 1
        except OSError:
            failed += 1
    return moved, failed


def change_download_location():
    print(f"\nCurrent download location:")
    print(get_download_dir())
    print()
    new_location = input(
        f"{YELLOW}Enter new download location (0 to cancel):{RESET} "
    ).strip()
    if new_location == '0':
        print_green("Cancelled.")
        return
    new_location = os.path.abspath(
        os.path.expanduser(os.path.expandvars(new_location.strip('"')))
    )
    if not new_location:
        print_green("Invalid location.")
        return
    current_location = os.path.abspath(get_download_dir())
    if new_location == current_location:
        print_green("This is already your download location.")
        return
    if os.path.isfile(new_location):
        print_green("The selected location is a file, not a folder.")
        return
    try:
        os.makedirs(new_location, exist_ok=True)
        set_download_dir(new_location)
    except OSError as e:
        print(f"{YELLOW}Could not save download location: {e}{RESET}")
        return
    print_green(f"Download location changed to: {new_location}")
    default_dir = get_default_download_dir()
    old_catwiz_dir = os.path.join(default_dir, 'CatWiz')
    has_downloads = False
    try:
        if os.path.isdir(old_catwiz_dir):
            for root, _, files in os.walk(old_catwiz_dir):
                if any(get_file_category(filename) for filename in files):
                    has_downloads = True
                    break
    except OSError:
        pass
    if has_downloads:
        if ask_yes_no("Move downloaded files to new location?"):
            moved, failed = move_downloaded_files(new_location)
            print_green(f"Moved {moved} downloaded files.")
            if failed:
                print(f"{YELLOW}{failed} files could not be moved. Check file permissions or whether they are in use.{RESET}")
        else:
            print_green("Existing downloads were left in their original locations.")


def toggle_startup_update_check():
    enabled = get_auto_update_check()
    state = "ON" if enabled else "OFF"
    print(f"\nCheck for updates on startup: {state}")
    action = "off" if enabled else "on"
    if ask_yes_no(f"Turn {action}?"):
        set_auto_update_check(not enabled)
        print_green(f"Startup update check turned {action}.")
    else:
        print_green("No changes made.")


def settings_menu():
    max_attempts = 3
    while True:
        clear_screen()
        print(BANNER)
        print(f"{CYAN}======================================{RESET}")
        print(" Settings")
        print("  1. Update")
        print("  2. Uninstall CatWiz")
        print("  3. Clear cache")
        print("  4. Change download location")
        print("  5. Change shortcut")
        print("  6. Check for updates on startup")
        print("  7. YouTube browser cookies")
        print("  8. Reinstall")
        print("  9. Dump logs")
        print("  0. Back")
        print(f"{CYAN}--------------------------------------{RESET}")
        attempts = 0
        choice = None
        while attempts < max_attempts:
            choice = input(
                f"{YELLOW}Select option [1/2/3/4/5/6/7/8/9/0]:{RESET} "
            ).strip()
            if choice in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9"):
                break
            attempts += 1
            if attempts < max_attempts:
                print_green("Invalid option selected.")
            else:
                print_green("Too many invalid attempts. Returning to the main menu.")
                raise BackToMenu
        if choice == "0":
            return
        try:
            if choice == "1":
                update_menu()
            elif choice == "2":
                uninstall_menu()
            elif choice == "3":
                clear_cache()
            elif choice == "4":
                change_download_location()
            elif choice == "5":
                change_shortcut()
            elif choice == "6":
                toggle_startup_update_check()
            elif choice == "7":
                browser_cookies_menu()
            elif choice == "8":
                reinstall_menu()
            elif choice == "9":
                try:
                    destination = export_diagnostics("full")
                    print_green("Diagnostic logs exported successfully.")
                    print(f"Saved to: {destination}")
                    print("The ZIP stays on this device; CatWiz does not upload it.")
                except (OSError, ValueError) as e:
                    print(f"{YELLOW}Could not export diagnostic logs: {e}{RESET}")
        except BackToMenu:
            print_green("Returned to Settings.")
