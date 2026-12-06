from click.testing import CliRunner

from kodekloud_downloader import __version__
from kodekloud_downloader import browser as browser_module
from kodekloud_downloader import cli as cli_module


def test_version():
    assert __version__ == "0.1.0"


def test_dashboard_courses_url_opens_course_selection(monkeypatch):
    collected = []

    monkeypatch.setattr(
        browser_module, "get_session_token_from_browser", lambda **kwargs: "token"
    )
    monkeypatch.setattr(
        cli_module, "collect_all_courses", lambda: collected.append(True) or []
    )
    monkeypatch.setattr(cli_module, "select_courses", lambda courses: [])

    result = CliRunner().invoke(
        cli_module.kodekloud,
        [
            "dl",
            "--browser",
            "-o",
            ".",
            "https://app.kodekloud.com/learn/dashboard/courses",
        ],
    )

    assert result.exit_code == 0, result.output
    assert collected == [True]
