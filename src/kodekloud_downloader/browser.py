"""
Optional browser-based API authentication via Playwright.

This module captures the authorization header used by the signed-in KodeKloud
app via the Chrome DevTools Protocol (CDP).

Usage
-----
Run with ``--browser`` to auto-launch Chrome, sign in to KodeKloud, and
reuse the app's API authorization:

    kodekloud dl --browser -o . "https://kodekloud.com/courses/..."

Or start Chrome manually with remote debugging, sign in, then run:

    google-chrome --remote-debugging-port=9222
    kodekloud dl --browser -o . "https://..."
"""

from __future__ import annotations

import logging
import os
import platform
import subprocess
import time
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

BROWSER_AUTH_ENABLED = os.environ.get("KODEKLOUD_USE_BROWSER", "").lower() in (
    "1",
    "true",
    "yes",
)

CDP_PORT = int(os.environ.get("KODEKLOUD_CDP_PORT", "9222"))


def _import_playwright():
    """Lazy-import Playwright; return None if not installed."""
    try:
        from playwright.sync_api import sync_playwright as _sp

        return _sp
    except ImportError:
        return None


def _chrome_default_path() -> Optional[Path]:
    """Return the default Chrome executable path for the current platform."""
    system = platform.system()
    if system == "Windows":
        candidates = [
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Google"
            / "Chrome"
            / "Application"
            / "chrome.exe",
            Path(os.environ.get("PROGRAMFILES", ""))
            / "Google"
            / "Chrome"
            / "Application"
            / "chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", ""))
            / "Google"
            / "Chrome"
            / "Application"
            / "chrome.exe",
        ]
    elif system == "Darwin":
        candidates = [
            Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        ]
    elif system == "Linux":
        candidates = [
            Path("/usr/bin/google-chrome"),
            Path("/usr/bin/chromium"),
            Path("/usr/bin/chromium-browser"),
        ]
    else:
        return None

    for path in candidates:
        if path.exists():
            return path
    return None


def _launch_chrome_with_debugging(port: int) -> Optional[subprocess.Popen]:
    """Launch Chrome with remote debugging enabled and a temporary profile.

    Returns the process handle or None on failure.
    """
    chrome_path = _chrome_default_path()
    if chrome_path is None:
        return None

    if platform.system() == "Windows":
        user_data_dir = (
            Path(os.environ.get("LOCALAPPDATA", Path.home()))
            / "Temp"
            / "kodekloud-chrome-profile"
        )
    else:
        user_data_dir = (
            Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
            / "kodekloud-downloader"
            / "chrome-profile"
        )
    user_data_dir.mkdir(parents=True, exist_ok=True)

    try:
        proc = subprocess.Popen(
            [
                str(chrome_path),
                f"--remote-debugging-port={port}",
                f"--user-data-dir={user_data_dir}",
                "--no-first-run",
                "--no-default-browser-check",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return proc
    except (OSError, subprocess.SubprocessError):
        return None


def _extract_authorization_header(request) -> Optional[str]:
    """Get the API authorization header from an authenticated KodeKloud request."""
    url = urlparse(request.url)
    if url.netloc != "lms-api.kodekloud.com" or not url.path.startswith("/api/v1/"):
        return None
    return request.headers.get("authorization")


def get_session_token_from_browser(
    port: int = CDP_PORT,
    auto_launch: bool = False,
) -> Optional[str]:
    """Extract the authorization header from an authenticated KodeKloud API request.

    Tries connecting to a running Chrome instance first. If that fails
    and ``auto_launch`` is enabled, starts a new Chrome with remote
    debugging and guides the user through sign-in.

    Parameters
    ----------
    port:
        The CDP port to connect to.
    auto_launch:
        If True, launch Chrome with remote debugging if no running
        instance is detected.

    Returns
    -------
    The authorization header value, or None.
    """
    sp = _import_playwright()
    if sp is None:
        print(
            "Playwright is not installed. To use browser-based auth:\n"
            "  pip install kodekloud-downloader[browser]"
        )
        return None

    chrome_proc = None
    browser = None

    with sp() as pw:
        # --- Step 1: try connecting to a running Chrome ---
        try:
            browser = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
            logger.info("Connected to running Chrome on port %d", port)
        except Exception:
            pass

        # --- Step 2: auto-launch if needed ---
        if browser is None and auto_launch:
            logger.info("Launching Chrome with remote debugging on port %d...", port)
            chrome_proc = _launch_chrome_with_debugging(port)
            if chrome_proc is not None:
                for _ in range(5):  # retry up to 5 times (~10s)
                    time.sleep(2)
                    try:
                        browser = pw.chromium.connect_over_cdp(
                            f"http://127.0.0.1:{port}"
                        )
                        logger.info("Chrome launched and connected")
                        break
                    except Exception:
                        logger.debug("Waiting for Chrome CDP on port %d...", port)
                        continue

        if browser is None:
            print(
                        "Could not connect to Chrome. Start it with "
                        f"--remote-debugging-port={port}, sign in to "
                        "https://app.kodekloud.com, and try again."
            )
            return None

        # --- Step 3: capture the authorization header used by the app ---
        try:
            context = browser.contexts[0]
        except IndexError:
            return None

        page = context.pages[0] if context.pages else context.new_page()
        authorization_headers: list[str] = []

        def _capture_authorization(request):
            authorization_header = _extract_authorization_header(request)
            if authorization_header and not authorization_headers:
                authorization_headers.append(authorization_header)

        page.on("request", _capture_authorization)

        def _load_app_and_wait() -> Optional[str]:
            try:
                page.goto(
                    "https://app.kodekloud.com/learn/dashboard/courses",
                    wait_until="domcontentloaded",
                    timeout=30000,
                )
            except Exception:
                logger.debug("Could not navigate Chrome to KodeKloud")
            for _ in range(15):
                if authorization_headers:
                    return authorization_headers[0]
                page.wait_for_timeout(1000)
            return authorization_headers[0] if authorization_headers else None

        logger.info("Refreshing KodeKloud authentication...")
        authorization_header = _load_app_and_wait()
        if authorization_header:
            logger.info("Authorization obtained from KodeKloud")
            return authorization_header

        print(
            "Please sign in to KodeKloud in the opened browser window, "
            "then press Enter here..."
        )
        try:
            input()
        except (EOFError, KeyboardInterrupt):
            return None

        logger.info("Waiting for authenticated KodeKloud API request...")
        authorization_header = _load_app_and_wait()
        if authorization_header:
            logger.info("Authorization obtained from KodeKloud")
        else:
            print(
                "Could not obtain API authorization. Ensure you are signed in "
                "to https://app.kodekloud.com and try again."
            )
        return authorization_header
