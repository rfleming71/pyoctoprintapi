"""Tests for local file thumbnails."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from pyoctoprintapi import ApiError, OctoprintClient
from pyoctoprintapi.exceptions import UnauthorizedException
from pyoctoprintapi.job import OctoprintJobFile


def test_thumbnail():
    session = MagicMock()
    client = OctoprintClient("printer", session, path="/octo")
    client.set_api_key("key")
    response = session.get.return_value.__aenter__.return_value
    response.status = 200
    response.content_type = "image/png"
    response.read = AsyncMock(return_value=b"png")
    file = OctoprintJobFile({"path": "folder/æg #1.gcode", "date": 123})
    assert file.date == 123
    assert asyncio.run(client.get_thumbnail(file.path)) == (b"png", "image/png")
    session.get.assert_called_once_with(
        "http://printer:80/octo/downloads/thumbs/local/folder/%C3%A6g%20%231.gcode",
        headers={"X-Api-Key": "key"},
        allow_redirects=False,
        timeout=10,
    )
    response.content_type = "text/html"
    assert asyncio.run(client.get_thumbnail(file.path)) is None
    response.status = 404
    assert asyncio.run(client.get_thumbnail(file.path)) is None
    response.status = 403
    with pytest.raises(UnauthorizedException):
        asyncio.run(client.get_thumbnail(file.path))
    response.status = 500
    with pytest.raises(ApiError):
        asyncio.run(client.get_thumbnail(file.path))
    session.get.reset_mock()
    assert asyncio.run(client.get_thumbnail("../file")) is None
    session.get.assert_not_called()
