"""YouTube link validation and video/playlist information."""

import re

from .navigation import BackToMenu
from .ui import BANNER, CYAN, RED, RESET, YELLOW, ask_proceed, ask_yn, clear_screen, print_green
from .cookies import apply_browser_cookies
from .utils import format_duration
from .session_log import run_yt_dlp, write_diagnostic

def is_channel_url(url):
    """Return whether a URL identifies a YouTube channel rather than a video."""
    return re.match(
        r'^https?://(?:www\.|m\.)?youtube\.com/(?:@[^/?#]+|channel/[^/?#]+|c/[^/?#]+|user/[^/?#]+)(?:[/?#].*)?$',
        url,
        re.IGNORECASE,
    ) is not None


def is_valid_yt_url(url):
    pattern = r'^(https?://)?((www|m|music)\.)?(youtube\.com/(watch\?|playlist\?|shorts/|live/|embed/)|youtu\.be/)[^\s]+$'
    return re.match(pattern, url) is not None or (
        url.startswith(('http://', 'https://')) and is_channel_url(url)
    )

def fetch_playlist_info(url):
    opts = {
        'quiet': True,
        'no_warnings': False,
        'verbose': True,
        'extract_flat': True,
    }
    def extract(ydl):
        return ydl.extract_info(url, download=False)

    try:
        info = run_yt_dlp(apply_browser_cookies(opts), extract)
    except Exception as error:
        write_diagnostic(f"yt-dlp extraction error: {error}")
        print("Could not connect securely to YouTube. Check logs.txt for details.")
        return None
    if not info:
        return None
    name = info.get('title') or 'Unknown'
    creator = info.get('uploader') or info.get('channel')
    if 'entries' in info:
        items = [e['url'] for e in info['entries'] if e and e.get('url')]
    else:
        items = [url]
    return name, creator, items, info


def choose_playlist_items(items, playlist_info):
    """Let users download all, selected, or all except selected playlist items."""
    if not items:
        return []

    entries = (playlist_info or {}).get('entries') or []

    clear_screen()
    print(BANNER)
    print(f"\n{CYAN}--------------------------------------{RESET}")
    print(" Playlist Download Options:")
    print("  1. Download the whole playlist")
    print("  2. Download selected items")
    print("  3. Skip selected items")
    print("  0. Cancel")
    print(f"{CYAN}--------------------------------------{RESET}")

    while True:
        choice = input(
            f"{YELLOW}Select option [1/2/3/0]:{RESET} "
        ).strip()

        if choice == '0':
            print_green("Operation cancelled.")
            return []
        if choice == '1':
            return items
        if choice in ('2', '3'):
            break
        print_green("Invalid selection. Choose 1, 2, 3 or 0.")

    print(f"\nPlaylist items ({len(items)}):")
    for index, item_url in enumerate(items, 1):
        entry = entries[index - 1] if index <= len(entries) else {}
        title = (entry or {}).get('title') or (entry or {}).get('id') or 'Untitled'
        title = ' '.join(str(title).split())
        print(f"  {index:>3}. {title}")

    print("\nEnter item numbers separated by commas; ranges are supported.")
    print("Example: 1, 3, 5-8")
    selected = set()

    while True:
        raw = input(
            f"{YELLOW}Item numbers (or 0 to cancel):{RESET} "
        ).strip()
        if raw == '0':
            print_green("Operation cancelled.")
            return []

        try:
            parsed = set()
            for part in raw.split(','):
                part = part.strip()
                if not part:
                    raise ValueError
                if re.fullmatch(r'\d+', part):
                    start = end = int(part)
                else:
                    match = re.fullmatch(r'(\d+)\s*-\s*(\d+)', part)
                    if not match:
                        raise ValueError
                    start, end = map(int, match.groups())
                    if start > end:
                        raise ValueError
                if start < 1 or end > len(items):
                    raise ValueError
                parsed.update(range(start, end + 1))
            if not parsed:
                raise ValueError
            selected = parsed
            break
        except ValueError:
            print_green(
                f"Invalid item numbers. Enter values from 1 to {len(items)}, "
                "for example 1, 3, 5-8."
            )

    if choice == '2':
        chosen = [item for index, item in enumerate(items, 1) if index in selected]
    else:
        chosen = [item for index, item in enumerate(items, 1) if index not in selected]

    print_green(f"{len(chosen)} of {len(items)} playlist items selected.")
    return chosen


def get_validated_url(mode):
    """Prompt for a YouTube URL and automatically detect videos vs playlists."""
    attempts = 0
    max_attempts = 3
    while True:
        url = input(f"\n{YELLOW}Enter YouTube URL (or enter 0 to cancel):{RESET} ").strip()
        if url == '0':
            print_green("Operation cancelled.")
            raise BackToMenu
        print("\nChecking link...")
        if not url.startswith('http'):
            url = 'https://' + url
        channel_link = is_channel_url(url)
        if not is_valid_yt_url(url) or (channel_link and mode != '3'):
            print(f"{RED}Not a valid YouTube link{RESET}")
            print("  Expected: youtube.com, music.youtube.com, youtu.be, shorts, or playlist")
            data = None
        else:
            print_green("Valid YouTube channel link" if channel_link else "Valid YouTube link")
            data = fetch_playlist_info(url)
        result = None
        if data and (data[2] or (channel_link and data[3])):
            name, creator, items, info = data
            is_playlist = (info.get('_type') == 'playlist' or 'entries' in info) and not channel_link
            if is_playlist:
                print_green("Playlist found")
                print(f"  Name:    {name}")
                if creator:
                    print(f"  Creator: {creator}")
                print(f"  Items:   {len(items)}")
            elif channel_link:
                channel_name = (
                    info.get('channel') or info.get('uploader')
                    or info.get('title') or 'Unknown'
                )
                print_green("YouTube channel found")
                print(f"  Channel:      {channel_name}")
                if info.get('uploader_id'):
                    print(f"  Handle:       {info['uploader_id']}")
                if info.get('channel_id'):
                    print(f"  Channel ID:   {info['channel_id']}")
                if info.get('channel_follower_count') is not None:
                    print(f"  Subscribers:  {info['channel_follower_count']:,}")
                if info.get('channel_is_verified'):
                    print_green("  Verified channel")
            else:
                print_green("Video found")
                print(f"  Title:    {info.get('title', 'Unknown')}")
                who = info.get('artist') or info.get('uploader') or info.get('channel') or 'Unknown'
                print(f"  {'Artist' if mode == '1' else 'Channel'}: {who}")
                if mode != '3':
                    print(f"  Duration: {format_duration(info.get('duration'))}")
            result = (url, info, items if is_playlist else None)
        else:
            print(f"{RED}Video or playlist not available (private, deleted, or region-locked){RESET}")
        if result:
            if channel_link:
                channel_name = (
                    info.get('channel') or info.get('uploader')
                    or info.get('title') or 'Unknown'
                )
                if ask_yn(f"Is this the correct channel ({channel_name})?"):
                    return result
                print_green("Channel not confirmed. Enter another link.")
                continue
            if ask_proceed():
                return result
            continue
        attempts += 1
        if attempts >= max_attempts:
            print_green("Too many invalid attempts. Returning to the previous menu.")
            raise BackToMenu
        print(f"Attempt {attempts}/{max_attempts}")

def fetch_info(url):
    ydl_info_opts = {
        'quiet': True,
        'no_warnings': False,
        'verbose': True,
    }
    def extract(ydl):
        return ydl.extract_info(url, download=False)

    try:
        return run_yt_dlp(apply_browser_cookies(ydl_info_opts), extract)
    except Exception as error:
        write_diagnostic(f"yt-dlp extraction error: {error}")
        print("Could not connect securely to YouTube. Check logs.txt for details.")
        return None

def fetch_playlist_entries(url):
    ydl_opts = {
        'quiet': True,
        'no_warnings': False,
        'verbose': True,
        'extract_flat': True,
    }
    def extract(ydl):
        info = ydl.extract_info(url, download=False)
        if not info:
            return []
        if 'entries' in info:
            return [entry['url'] for entry in info['entries'] if entry]
        return [url]

    try:
        return run_yt_dlp(apply_browser_cookies(ydl_opts), extract)
    except Exception as error:
        write_diagnostic(f"yt-dlp extraction error: {error}")
        print("Could not connect securely to YouTube. Check logs.txt for details.")
        return []
