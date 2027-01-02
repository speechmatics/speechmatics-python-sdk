import asyncio
from unittest.mock import patch

import aiohttp
import pytest

from speechmatics.batch import AsyncClient
from speechmatics.batch import ConnectionConfig
from speechmatics.batch import JobError
from speechmatics.batch._common import WAIT_TIMEOUT_BUFFER


@pytest.mark.asyncio
@pytest.mark.parametrize("wait", [None, 5])
async def test_get_job_info_preserves_connection_timeouts(wait):
    config = ConnectionConfig(connect_timeout=2, operation_timeout=17)
    async with AsyncClient(api_key="test", conn_config=config) as client:
        # Inspect the effective timeout after aiohttp resolves session and request options.
        with patch.object(aiohttp.TCPConnector, "connect", side_effect=asyncio.TimeoutError) as connect:
            with pytest.raises(JobError, match="Request timeout"):
                await client.get_job_info("job-id", wait=wait)

    timeout = connect.call_args.kwargs["timeout"]
    assert timeout.connect == config.connect_timeout
    assert timeout.total == config.operation_timeout + (0 if wait is None else wait + WAIT_TIMEOUT_BUFFER)
