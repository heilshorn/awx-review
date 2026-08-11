from awx_review.model import Change
from awx_review.summary import summarize


def test_summary_counts_changes_and_hosts():
    changes = [
        Change(
            host="d1",
            task="install",
            module="ansible.builtin.package",
        ),
        Change(
            host="d2",
            task="install",
            module="ansible.builtin.package",
        ),
        Change(
            host="d1",
            task="copy",
            module="ansible.builtin.copy",
        ),
        Change(
            host="d2",
            task="copy",
            module="ansible.builtin.copy",
        ),
    ]

    summary = summarize(changes)

    assert summary.changes == 4
    assert summary.hosts == 2


def test_summary_groups_by_module():
    changes = [
        Change(
            host="d1",
            task="install",
            module="ansible.builtin.package",
        ),
        Change(
            host="d2",
            task="install",
            module="ansible.builtin.package",
        ),
        Change(
            host="d1",
            task="copy",
            module="ansible.builtin.copy",
        ),
    ]

    summary = summarize(changes)

    assert summary.by_module == {
        "ansible.builtin.package": 2,
        "ansible.builtin.copy": 1,
    }


def test_summary_groups_by_host():
    changes = [
        Change(
            host="d1",
            task="install",
            module="ansible.builtin.package",
        ),
        Change(
            host="d1",
            task="copy",
            module="ansible.builtin.copy",
        ),
        Change(
            host="d2",
            task="install",
            module="ansible.builtin.package",
        ),
    ]

    summary = summarize(changes)

    assert summary.by_host == {
        "d1": 2,
        "d2": 1,
    }


def test_summary_for_no_changes():
    summary = summarize([])

    assert summary.changes == 0
    assert summary.hosts == 0
    assert summary.by_module == {}
    assert summary.by_host == {}
