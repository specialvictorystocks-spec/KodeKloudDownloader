import pytest

from kodekloud_downloader import browser as browser_module
from kodekloud_downloader.browser import _extract_authorization_header


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://lms-api.kodekloud.com/api/v1/users/profile", "Bearer token"),
        ("https://learn-api.kodekloud.com/api/lessons/1", None),
        ("https://lms-api.kodekloud.com/api/other", None),
    ],
)
def test_extract_authorization_header_only_accepts_lms_api_requests(url, expected):
    class Request:
        def __init__(self):
            self.headers = {"authorization": "Bearer token"}

    request = Request()
    request.url = url

    assert _extract_authorization_header(request) == expected


def test_auto_launched_browser_stays_open_and_captures_app_authorization(monkeypatch):
    class Process:
        terminated = False

    class Request:
        def __init__(self):
            self.url = "https://lms-api.kodekloud.com/api/v1/users/profile"
            self.headers = {"authorization": "Bearer token"}

    class Page:
        def __init__(self):
            self.visited = []
            self.handlers = {}

        def on(self, event, handler):
            self.handlers.setdefault(event, []).append(handler)

        def goto(self, url, **kwargs):
            self.visited.append(url)
            for handler in self.handlers.get("request", []):
                handler(Request())

        def wait_for_timeout(self, _):
            return None

    page = Page()

    class Context:
        def __init__(self):
            self.pages = [page]

        def new_page(self):
            return page

    context = Context()

    class Browser:
        def __init__(self):
            self.contexts = [context]

    browser = Browser()

    class Chromium:
        def __init__(self):
            self.calls = []

        def connect_over_cdp(self, endpoint):
            self.calls.append(endpoint)
            if len(self.calls) == 1:
                raise OSError("no browser listening")
            return browser

    chromium = Chromium()

    class Playwright:
        def __enter__(self):
            self.chromium = chromium
            return self

        def __exit__(self, *args):
            return None

    process = Process()
    launched_ports = []
    monkeypatch.setattr(browser_module, "_import_playwright", lambda: Playwright)
    monkeypatch.setattr(
        browser_module,
        "_launch_chrome_with_debugging",
        lambda port: launched_ports.append(port) or process,
    )
    monkeypatch.setattr(browser_module.time, "sleep", lambda _: None)

    assert (
        browser_module.get_session_token_from_browser(port=9444, auto_launch=True)
        == "Bearer token"
    )
    assert launched_ports == [9444]
    assert chromium.calls == ["http://127.0.0.1:9444"] * 2
    assert page.visited == ["https://app.kodekloud.com/learn/dashboard/courses"]
    assert process.terminated is False
