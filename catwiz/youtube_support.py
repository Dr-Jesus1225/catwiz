"""Automatic setup for yt-dlp's YouTube JavaScript and PO-token support."""

import importlib.metadata
import os
import shutil
import subprocess
import sys

from .logging_service import component_logger, log_activity

PROVIDER_REPO = "https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git"
PROVIDER_REF = "2.0.2"
PROVIDER_HOME = os.path.join(os.path.expanduser("~"), "bgutil-ytdlp-pot-provider")


def _run(command, cwd=None, timeout=900):
    return subprocess.run(
        command, cwd=cwd, capture_output=True, text=True,
        errors="replace", timeout=timeout
    )


def ensure_youtube_support():
    """Install and prepare EJS plus BgUtils PO-token support for yt-dlp."""
    logger = component_logger("youtube-setup")
    python = sys.executable

    try:
        server_dir = os.path.join(PROVIDER_HOME, "server")
        ready = (
            shutil.which("deno")
            and os.path.isdir(os.path.join(server_dir, "node_modules"))
            and os.path.isdir(os.path.join(PROVIDER_HOME, ".git"))
        )
        if ready:
            expected_versions = {
                "yt-dlp": "2026.12.12",
                "yt-dlp-ejs": "0.9.0",
                "bgutil-ytdlp-pot-provider": "2.0.2",
            }
            try:
                if all(
                    importlib.metadata.version(package) == version
                    for package, version in expected_versions.items()
                ):
                    return True
            except importlib.metadata.PackageNotFoundError:
                pass

        # Keep yt-dlp, its matching EJS package, and the PO-token plugin in
        # the exact interpreter used by CatWiz.
        requirements_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "requirements-youtube.txt",
        )
        if not os.path.isfile(requirements_file):
            logger.error("YouTube dependency lock file is missing: %s", requirements_file)
            return False

        result = _run([
            python, "-m", "pip", "install", "--upgrade",
            "-r", requirements_file,
        ])
        if result.returncode:
            logger.error("YouTube support package setup failed: %s",
                         (result.stderr or result.stdout).strip()[-600:])
            return False

        importlib.invalidate_caches()
        try:
            importlib.metadata.version("yt-dlp-ejs")
            importlib.metadata.version("bgutil-ytdlp-pot-provider")
        except importlib.metadata.PackageNotFoundError:
            logger.error("YouTube EJS or PO-token provider package is not installed")
            return False

        if not shutil.which("deno"):
            logger.error("Deno is unavailable; YouTube challenge solving may be incomplete")
            return False

        # BgUtils' script provider is the simplest no-daemon setup. Its
        # documented default location is ~/bgutil-ytdlp-pot-provider/server.
        if os.path.isdir(os.path.join(PROVIDER_HOME, ".git")):
            update = _run([
                "git", "-C", PROVIDER_HOME, "fetch", "--depth", "1",
                "origin", PROVIDER_REF,
            ])
            if update.returncode:
                logger.error("Could not fetch BgUtils provider %s: %s",
                             PROVIDER_REF,
                             (update.stderr or update.stdout).strip()[-400:])
                return False
            checkout = _run([
                "git", "-C", PROVIDER_HOME, "checkout", "--detach", "FETCH_HEAD"
            ])
            if checkout.returncode:
                logger.error("Could not select BgUtils provider %s: %s",
                             PROVIDER_REF,
                             (checkout.stderr or checkout.stdout).strip()[-400:])
                return False
        elif not os.path.exists(PROVIDER_HOME):
            clone = _run([
                "git", "clone", "--depth", "1", "--branch", PROVIDER_REF,
                PROVIDER_REPO, PROVIDER_HOME
            ])
            if clone.returncode:
                logger.error("Could not download BgUtils provider %s: %s",
                             PROVIDER_REF,
                             (clone.stderr or clone.stdout).strip()[-500:])
                return False
        else:
            logger.error("BgUtils provider path exists but is not a Git checkout: %s",
                         PROVIDER_HOME)
            return False

        server_dir = os.path.join(PROVIDER_HOME, "server")
        if not os.path.isdir(server_dir):
            logger.error("BgUtils provider source has no server directory")
            return False

        if os.environ.get("PREFIX", "").endswith("com.termux"):
            # BgUtils' canvas dependency needs these Termux build/runtime packages.
            _run(["pkg", "install", "-y", "libvips", "xorgproto"], timeout=1200)
            gyp_dir = os.path.join(os.path.expanduser("~"), ".gyp")
            os.makedirs(gyp_dir, exist_ok=True)
            with open(os.path.join(gyp_dir, "include.gypi"), "w", encoding="utf-8") as stream:
                stream.write("{'variables':{'android_ndk_path':''}}")

        install = _run([
            shutil.which("deno"), "install",
            "--allow-scripts=npm:canvas", "--frozen"
        ], cwd=server_dir, timeout=1200)
        if install.returncode:
            logger.error("BgUtils Deno dependencies could not be installed: %s",
                         (install.stderr or install.stdout).strip()[-700:])
            return False

        log_activity(
            "YouTube challenge solver and PO-token provider are ready",
            component="youtube-setup"
        )
        return True
    except Exception:
        logger.exception("Automatic YouTube support setup failed")
        return False
