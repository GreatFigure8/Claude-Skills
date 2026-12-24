"""Tests for bmn-issue-watch.py: it waits without Claude and exits only when there is work."""
import argparse
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "bmn-issue-watch.py"
spec = importlib.util.spec_from_file_location("bmn_issue_watch", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class FakeGitHub:
    """Answers each poll from a list (the last one repeats) and moves the clock on sleep."""

    def __init__(self, polls):
        self.polls, self.calls, self.now = polls, [], 0.0

    def run(self, command, **_kwargs):
        answer = self.polls[min(len(self.calls), len(self.polls) - 1)]
        self.calls.append(command)
        if isinstance(answer, Exception):
            raise answer
        if isinstance(answer, str):
            return subprocess.CompletedProcess(command, 1, "", answer)
        rows = [{"number": n, "title": f"t{n}", "url": f"u{n}"} for n in answer]
        return subprocess.CompletedProcess(command, 0, json.dumps(rows), "")

    def sleep(self, seconds):
        assert len(self.calls) < 50, "the watcher never stopped"
        self.now += seconds


@pytest.fixture
def github(monkeypatch):
    def install(*polls):
        fake = FakeGitHub(list(polls))
        monkeypatch.setattr(mod.subprocess, "run", fake.run)
        monkeypatch.setattr(mod.time, "sleep", fake.sleep)
        monkeypatch.setattr(mod.time, "monotonic", lambda: fake.now)
        return fake
    return install


def numbers(capsys, key):
    return [issue["number"] for issue in json.loads(capsys.readouterr().out)[key]]


def test_waits_until_an_unknown_issue_appears(github, capsys):
    fake = github([1, 2], [1, 2], [1, 2, 3])
    assert mod.main(["--repo", "o/r", "--known", "1,#2", "--interval", "5"]) == 0
    assert numbers(capsys, "new") == [3]
    assert len(fake.calls) == 3 and fake.now == 600


def test_held_issue_is_rechecked_only_after_the_wait(github, capsys):
    fake = github([7])
    assert mod.main(["--repo", "o/r", "--held", "7", "--interval", "10"]) == 0
    assert numbers(capsys, "recheck") == [7]
    assert fake.now == 3600


def test_once_reports_an_empty_poll(github, capsys):
    github([1])
    assert mod.main(["--repo", "o/r", "--known", "1", "--once"]) == 0
    assert numbers(capsys, "new") == []


def test_three_failures_in_a_row_stop_it(github, capsys):
    fake = github("HTTP 401")
    assert mod.main(["--repo", "o/r"]) == 1
    assert len(fake.calls) == 3
    captured = capsys.readouterr()
    assert captured.out == "" and "HTTP 401" in captured.err


def test_a_good_poll_resets_the_failure_count(github, capsys):
    timeout = subprocess.TimeoutExpired("gh", 60)
    github("down", timeout, [1], "down", OSError("no gh"), [1, 2])
    assert mod.main(["--repo", "o/r", "--known", "1"]) == 0
    assert numbers(capsys, "new") == [2]


def test_its_only_command_reads_issues(github):
    fake = github([1])
    mod.main(["--repo", "o/r"])
    assert fake.calls[0][1:3] == ["issue", "list"]


@pytest.mark.parametrize("args", [
    ["--repo", "nope"], ["--repo", "o/r", "--known", "a"], ["--repo", "o/r", "--interval", "0"],
    ["--repo", "o/r", "--interval", "nan"], [],
])
def test_bad_arguments_exit_2(args):
    with pytest.raises(SystemExit) as stopped:
        mod.main(args)
    assert stopped.value.code == 2


def test_issue_numbers_rejects_text():
    with pytest.raises(argparse.ArgumentTypeError):
        mod.issue_numbers("12,x")
