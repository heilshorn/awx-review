import json
from pathlib import Path

from awx_review.parser import parse_job_events, parse_job_failures

DATA_DIR = Path(__file__).parent / "data"


def load_events(filename: str) -> list[dict]:
    path = DATA_DIR / filename
    data = json.loads(path.read_text())
    return data["results"]


def test_parse_job_79_package():
    events = load_events("job_79_events.json")

    changes = parse_job_events(events)

    assert len(changes) == 2

    hosts = {change.host for change in changes}

    assert hosts == {"d1", "d2"}

    for change in changes:
        assert change.task == "Testinstallation"
        assert change.module == "ansible.builtin.package"

        assert change.module_args is not None
        assert change.module_args["name"] == "cowsay"
        assert change.module_args["state"] == "present"

        assert change.diff is not None
        assert "prepared" in change.diff


def test_parse_job_85():
    events = load_events("job_85_events.json")

    changes = parse_job_events(events)

    assert len(changes) == 4

    package_changes = [
        change
        for change in changes
        if change.module == "ansible.builtin.package"
    ]

    copy_changes = [
        change
        for change in changes
        if change.module == "ansible.builtin.copy"
    ]

    assert len(package_changes) == 2
    assert len(copy_changes) == 2

    for change in package_changes:
        assert change.module_args is not None
        assert change.module_args["name"] == "cowsay"
        assert change.module_args["state"] == "present"

        assert change.diff is not None
        assert "prepared" in change.diff

    for change in copy_changes:
        assert change.path == "/etc/motd"

        assert isinstance(change.diff, list)
        assert len(change.diff) == 1

        diff = change.diff[0]

        assert diff["before_header"] == "/etc/motd"
        assert diff["before"] == "irgendein Text\n"

        assert diff["after_header"] == "/runner/project/files/motd"
        assert diff["after"] == "Willkommen auf diesem Testserver\n"


def test_unchanged_event_is_ignored():
    events = [
        {
            "event": "runner_on_ok",
            "event_data": {
                "host": "test-host",
                "task": "Already correct",
                "task_action": "file",
                "res": {
                    "changed": False,
                },
            },
        }
    ]

    changes = parse_job_events(events)

    assert changes == []


def test_non_task_event_is_ignored():
    events = [
        {
            "event": "playbook_on_task_start",
            "event_data": {
                "task": "Ensure local cache dir exists",
                "host": "tst-ansible01",
                "res": {
                    "changed": True,
                },
            },
        }
    ]

    changes = parse_job_events(events)

    assert changes == []

def test_parse_job_91_failure():
    events = load_events("job_91_events.json")

    failures = parse_job_failures(events)

    assert len(failures) == 1

    failure = failures[0]

    assert failure.host == "d2"
    assert failure.task == "Gathering Facts"
    assert failure.module == "ansible.builtin.gather_facts"
    assert failure.task_path == "/runner/project/testinst.yml:2"
    assert failure.event == "runner_on_unreachable"
    assert failure.message is not None
    assert "Invalid/incorrect password" in failure.message

def test_parse_job_failures_ignores_failed_non_failure_events():
    events = load_events("job_91_events.json")

    failures = parse_job_failures(events)

    assert all(
        failure.event in {
            "runner_on_failed",
            "runner_on_unreachable",
        }
        for failure in failures
    )
