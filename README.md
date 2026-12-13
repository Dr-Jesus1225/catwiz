# CatWiz

CatWiz is a cross-platform command-line tool for downloading audio, video, and thumbnails from YouTube links and playlists.

## Features

- **Audio:** MP3 downloads at 128, 192, 256, or 320 kbps.
- **Video:** MP4 downloads with selectable quality, including resolutions above 1080p when available.
- **Custom dimensions:** Enter a custom video or thumbnail resolution; choose how to handle a different aspect ratio for resized media.
- **Thumbnails:** Save a video's thumbnail or a playlist's cover art, with available quality choices.
- **Playlists:** Download a whole playlist or choose which items to download.
- **Lyrics and subtitles:** Save available lyrics for audio and subtitles for video.
- **Metadata:** Preserve available metadata, cover art, and chapters where supported.
- **Browser cookies:** Optionally use cookies from a supported browser when YouTube requires a signed-in session.
- **Configurable storage and shortcut:** Change the download folder and the command used to launch CatWiz.

CatWiz supports YouTube links from `youtube.com`, `music.youtube.com`, `youtu.be`, YouTube Shorts, and YouTube playlists.

## Supported systems

- Windows
- macOS
- Debian and Ubuntu
- Android through Termux

## Requirements

The installer checks for the required tools and offers to install missing dependencies:

- Git
- Python
- FFmpeg
- yt-dlp

CatWiz also sets up the JavaScript runtime and YouTube support components used by yt-dlp.

## Install

Run the command for your platform in a terminal.

### Android (Termux)

```bash
pkg install -y curl && bash -c "$(curl -fsSL https://raw.githubusercontent.com/Dr-Jesus1225/catwiz/main/install.sh)"
```

Allow Termux storage access when prompted so CatWiz can save files to your phone.

### Debian / Ubuntu

```bash
sudo apt-get update && sudo apt-get install -y curl && bash -c "$(curl -fsSL https://raw.githubusercontent.com/Dr-Jesus1225/catwiz/main/install.sh)"
```

### macOS

```bash
bash -c "$(curl -fsSL https://raw.githubusercontent.com/Dr-Jesus1225/catwiz/main/install.sh)"
```

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/Dr-Jesus1225/catwiz/main/install.ps1 | iex
```

The installers place CatWiz in `~/CatWiz` and create a command-line shortcut.

## Usage

Start CatWiz from a terminal:

```bash
catwiz
```

On Windows, use the `catwiz` command from PowerShell. You can also launch it directly:

```powershell
py "$HOME\CatWiz\main.py"
```

### Main menu

1. Choose **Audio**, **Video**, or **Extract Thumbnail**.
2. Paste a supported YouTube URL.
3. If the link is a playlist, choose the items to download.
4. Choose the quality and any additional options shown.
5. CatWiz downloads the selected files into the matching folder.

Use **Settings** from the main menu to update CatWiz, change preferences, manage cookies, or uninstall it. Choose **Back** or **Cancel** in submenus to return to the previous menu.

## Download location

By default, CatWiz creates a `CatWiz` folder inside your Downloads directory. Files are separated by type:

```text
CatWiz/
├── Audios/
├── Videos/
└── Thumbnails/
```

Default locations:

| Platform | Location |
| --- | --- |
| Android (Termux) | `/storage/emulated/0/Download/CatWiz` |
| Windows | `%USERPROFILE%\Downloads\CatWiz` |
| macOS / Linux | `~/Downloads/CatWiz` |

You can change the download location in **Settings → Change download location**. CatWiz can also offer to move recognised existing downloads to the new location.

## Settings

The Settings menu includes:

- **Update:** Update CatWiz and yt-dlp, update all supported system tools, or update CatWiz alone.
- **Uninstall CatWiz:** Remove the program and its launcher.
- **Clear cache:** Clear the yt-dlp cache without affecting downloaded media.
- **Change download location:** Choose where new downloads are saved.
- **Change shortcut:** Change the terminal command used to start CatWiz.
- **Check for updates on startup:** Optionally check for CatWiz and yt-dlp updates when the program starts.
- **YouTube browser cookies:** Configure browser-cookie access for supported browsers.
- **Reinstall:** Run the official installer to repair/update the installation, or uninstall and reinstall CatWiz.

## Updating

You can update from **Settings → Update**:

1. **Update what's necessary:** Update CatWiz and yt-dlp.
2. **Update everything:** Also update FFmpeg, Python, and Git where supported.
3. **Update CatWiz only:** Update the CatWiz program without updating the other tools.

You can also rerun the platform's install command above. The installer updates an existing Git-based installation in `~/CatWiz`.

## Uninstall

Open CatWiz and choose **Settings → Uninstall CatWiz**.

The uninstaller removes the CatWiz program and its launcher. It does not delete your downloaded media. It also lets you choose whether to remove supporting tools such as FFmpeg, yt-dlp, Python, and Git. Some system-managed dependencies may be excluded where removing them could affect the operating system.

## Troubleshooting

- **Command not found:** Close and reopen your terminal after installation. If the command is still unavailable, rerun the installer.
- **FFmpeg missing:** Install FFmpeg using your platform's package manager, then restart CatWiz.
- **YouTube requires sign-in:** Open **Settings → YouTube browser cookies** and configure a supported browser, if available.
- **A download fails:** Check your internet connection, update CatWiz and yt-dlp, and review the CatWiz log files for diagnostic details.

## Disclaimer

Only download content you have the right to download. You are responsible for following YouTube's Terms of Service and applicable laws.
