"""Tests for print head and job commands."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from pyoctoprintapi import ApiError, OctoprintClient


@pytest.mark.parametrize("axes", [None, ["x"], ["x", "y"]])
def test_home(axes):
    session = MagicMock()
    client = OctoprintClient("printer", session, path="/octo")
    client.set_api_key("key")
    response = session.post.return_value.__aenter__.return_value
    response.status = 204
    asyncio.run(client.home(axes))
    session.post.assert_called_once_with(
        "http://printer:80/octo/api/printer/printhead",
        json={"command": "home", "axes": axes or ["x", "y", "z"]},
        headers={"X-Api-Key": "key"},
    )


@pytest.mark.parametrize("axes", [[], ["x", "e"]])
def test_invalid_axes(axes):
    session = MagicMock()
    client = OctoprintClient("printer", session)
    with pytest.raises(ValueError):
        asyncio.run(client.home(axes))
    session.post.assert_not_called()


def test_home_conflict():
    session = MagicMock()
    session.post.return_value.__aenter__.return_value.status = 409
    with pytest.raises(ApiError):
        asyncio.run(OctoprintClient("printer", session).home())


@pytest.mark.parametrize("command", ["start", "restart"])
def test_job_command(command):
    session = AsyncMock()
    client = OctoprintClient("printer", session, path="/octo")
    client.set_api_key("key")
    method = client.start_job if command == "start" else client.restart_job
    session.post.return_value.status = 204
    asyncio.run(method())
    session.post.assert_awaited_once_with(
        "http://printer:80/octo/api/job",
        json={"command": command},
        headers={"X-Api-Key": "key"},
    )
    session.post.return_value.status = 409
    with pytest.raises(ApiError):
        asyncio.run(method())
