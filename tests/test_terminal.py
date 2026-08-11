from io import StringIO

from rich.console import Console

from awx_review.model import Change
from awx_review.render.terminal import render


def make_console() -> tuple[Console, StringIO]:
    output = StringIO()

    console = Console(
        file=output,
        force_terminal=False,
        color_system=None,
    )

    return console, output


def test_render_package_change(monkeypatch):
    change = Change(
        host="d1",
        task="Testinstallation",
        module="ansible.builtin.package",
        module_args={
            "name": "cowsay",
            "state": "present",
        },
        diff={
            "prepared": (
                "The following NEW packages will be installed:\n"
                "  cowsay\n"
            )
        },
    )

    console, output = make_console()

    monkeypatch.setattr(
        "awx_review.render.terminal.console",
        console,
    )

    render([change])

    text = output.getvalue()

    assert "Testinstallation" in text
    assert "d1" in text
    assert "ansible.builtin.package" in text
    assert "The following NEW packages will be installed:" in text
    assert "cowsay" in text


def test_render_copy_change(monkeypatch):
    change = Change(
        host="d1",
        task="test",
        module="ansible.builtin.copy",
        path="/etc/motd",
        module_args={
            "src": "motd",
            "dest": "/etc",
        },
        diff=[
            {
                "before_header": "/etc/motd",
                "before": "irgendein Text\n",
                "after_header": "/runner/project/files/motd",
                "after": "Willkommen auf diesem Testserver\n",
            }
        ],
    )

    console, output = make_console()

    monkeypatch.setattr(
        "awx_review.render.terminal.console",
        console,
    )

    render([change])

    text = output.getvalue()

    assert "test" in text
    assert "d1" in text
    assert "ansible.builtin.copy" in text
    assert "/etc/motd" in text
    assert "irgendein Text" in text
    assert "Willkommen auf diesem Testserver" in text

from awx_review.render.terminal import _display_task_path


def test_display_task_path_removes_runner_project():
    assert (
        _display_task_path("/runner/project/testinst.yml:9")
        == "testinst.yml:9"
    )


def test_display_task_path_keeps_other_paths():
    path = "/runner/requirements_roles/ansible-nodeexporter/tasks/main.yml:78"

    assert _display_task_path(path) == path


def test_display_task_path_handles_missing_path():
    assert _display_task_path(None) == "-"
