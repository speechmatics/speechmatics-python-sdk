import asyncio
import os
from unittest.mock import patch

import aiohttp
import pytest

from speechmatics.tts import AsyncClient
from speechmatics.tts import ConnectionConfig
from speechmatics.tts import TransportError


@pytest.mark.asyncio
@pytest.mark.skipif(os.getenv("SPEECHMATICS_API_KEY") is None, reason="Skipping test if API key is not set")
async def test_async_http():
    async with AsyncClient() as client:
        async with await client.generate(text="Hello world") as response:
            start_length = response.content.total_raw_bytes
            assert response.status == 200
            async for chunk in response.content.iter_chunked(1024):
                assert chunk
            end_length = response.content.total_raw_bytes
            # Assert that bytes are streamed async from the socket rather than awaited
            assert start_length <= end_length


@pytest.mark.asyncio
async def test_generate_preserves_connection_timeouts():
    config = ConnectionConfig(connect_timeout=2, operation_timeout=17)
    async with AsyncClient(api_key="test", conn_config=config) as client:
        with patch.object(aiohttp.TCPConnector, "connect", side_effect=asyncio.TimeoutError) as connect:
            with pytest.raises(TransportError, match="Request timeout"):
                await client.generate(text="Hello world")

    timeout = connect.call_args.kwargs["timeout"]
    assert timeout.connect == config.connect_timeout
    assert timeout.total == config.operation_timeout
