from types import SimpleNamespace

from click.testing import CliRunner

from kodekloud_downloader import __version__
from kodekloud_downloader import browser as browser_module
from kodekloud_downloader import cli as cli_module
from kodekloud_downloader import helpers as helpers_module
from kodekloud_downloader import main as main_module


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


def test_download_retries_lesson_after_refreshing_auth(monkeypatch, tmp_path):
    class Response:
        def __init__(self, status_code):
            self.status_code = status_code

        def raise_for_status(self):
            if self.status_code == 401:
                raise main_module.requests.HTTPError("401")

        def json(self):
            return {"video_url": "https://vimeo.com/123"}

    class Session:
        def __init__(self):
            self.authorization_headers = []
            self.responses = [Response(401), Response(200)]

        def get(self, url, headers, params):
            self.authorization_headers.append(headers["authorization"])
            return self.responses.pop(0)

    session = Session()
    monkeypatch.setattr(main_module.requests, "Session", lambda: session)
    monkeypatch.setattr(main_module, "download_video_lesson", lambda *args: None)
    course = SimpleNamespace(
        id="course-id",
        slug="course",
        title="Course",
        modules=[
            SimpleNamespace(
                title="Module",
                lessons=[
                    SimpleNamespace(
                        position=1,
                        title="Lesson",
                        id="lesson-id",
                        type="video",
                    )
                ],
            )
        ],
    )
    old_authorization = "expired-authorization"
    refreshed = []

    def refresh_authorization():
        refreshed.append(True)
        return "new-authorization"

    main_module.download_course(
        course=course,
        quality="720p",
        output_dir=tmp_path,
        max_duplicate_count=3,
        session_token=old_authorization,
        refresh_authorization=refresh_authorization,
    )

    assert session.authorization_headers == [
        "expired-authorization",
        "new-authorization",
    ]
    assert refreshed == [True]


def test_select_courses_renders_table_and_returns_selection(monkeypatch, capsys):
    course = SimpleNamespace(
        title="Modern Python",
        plan="Pro",
        categories=[SimpleNamespace(name="Programming")],
    )
    inputs = iter(["", "1"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    selected_courses = helpers_module.select_courses([course])
    output = capsys.readouterr().out

    assert selected_courses == [course]
    assert "KodeKloud courses (1 of 1)" in output
    assert "Modern Python" in output


def test_select_courses_filters_before_numbering(monkeypatch, capsys):
    aws_pro = SimpleNamespace(
        title="AWS Security",
        plan="Pro",
        categories=[SimpleNamespace(name="AWS")],
    )
    kubernetes_pro = SimpleNamespace(
        title="Kubernetes Security",
        plan="Pro",
        categories=[SimpleNamespace(name="Kubernetes")],
    )
    kubernetes_free = SimpleNamespace(
        title="Kubernetes Basics",
        plan="Free",
        categories=[SimpleNamespace(name="Kubernetes")],
    )
    inputs = iter(["category:kubernetes plan:pro", "1"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    selected_courses = helpers_module.select_courses(
        [aws_pro, kubernetes_pro, kubernetes_free]
    )
    output = capsys.readouterr().out

    assert selected_courses == [kubernetes_pro]
    assert "KodeKloud courses (1 of 3)" in output
    assert "Kubernetes Security" in output
    assert "AWS Security" not in output
    assert "Kubernetes Basics" not in output


def test_select_courses_defaults_to_alphabetical_order(monkeypatch):
    pro_course = SimpleNamespace(title="Zen", plan="Pro", categories=[])
    beta_course = SimpleNamespace(title="Beta", plan="Free", categories=[])
    alpha_course = SimpleNamespace(title="Alpha", plan="Standard", categories=[])
    inputs = iter(["", "1"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    selected_courses = helpers_module.select_courses(
        [pro_course, beta_course, alpha_course]
    )

    assert selected_courses == [alpha_course]
