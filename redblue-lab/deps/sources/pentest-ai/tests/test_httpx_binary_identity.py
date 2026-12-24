"""`httpx` on PATH is not always the scanner.

pip installs the `httpx` Python HTTP client as a dependency of ptai, and its
command line tool has the same name as ProjectDiscovery's scanner. In a venv
that file comes first on PATH, so ptai reported the scanner as installed and
then ran the HTTP client with the scanner's flags.
"""
from __future__ import annotations

import asyncio
import os
import stat

import pytest

from tools.registry import ToolRegistry


def _fake(directory, body: str) -> str:
    directory.mkdir()
    path = directory / "httpx"
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return str(path)


@pytest.fixture
def client_cli(tmp_path):
    return _fake(tmp_path / "venv-bin", 'echo "Usage: httpx [OPTIONS] URL" >&2; exit 2')


@pytest.fixture
def scanner(tmp_path):
    return _fake(tmp_path / "go-bin", 'echo "projectdiscovery.io"; echo "Current Version: v1.6.10"')


@pytest.fixture
def httpx_tool(monkeypatch):
    monkeypatch.delenv("PTAI_ASSUME_NO_TOOLS", raising=False)
    return ToolRegistry().get_tool("httpx")


def test_the_python_clients_cli_is_not_the_scanner(httpx_tool, client_cli, monkeypatch):
    monkeypatch.setenv("PATH", os.path.dirname(client_cli))

    assert httpx_tool.is_installed() is False


def test_the_scanner_is_found_behind_the_python_clients_cli(httpx_tool, client_cli, scanner, monkeypatch):
    monkeypatch.setenv("PATH", os.pathsep.join([os.path.dirname(client_cli), os.path.dirname(scanner)]))

    assert httpx_tool.is_installed() is True
    assert httpx_tool.resolve_binary() == scanner


@pytest.mark.asyncio
async def test_the_scan_runs_the_scanner_not_the_first_httpx_on_path(httpx_tool, client_cli, scanner, monkeypatch):
    monkeypatch.setenv("PATH", os.pathsep.join([os.path.dirname(client_cli), os.path.dirname(scanner)]))
    spawned: list[list[str]] = []

    async def _spawn(*argv, **kw):
        spawned.append(list(argv))
        raise FileNotFoundError(argv[0])

    monkeypatch.setattr(asyncio, "create_subprocess_exec", _spawn)

    await httpx_tool.execute("http://127.0.0.1:9")

    assert spawned and spawned[0][0] == scanner
