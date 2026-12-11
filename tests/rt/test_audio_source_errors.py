import asyncio
import io
import json

import pytest

from speechmatics.rt import AsyncClient
from speechmatics.rt import AsyncMultiChannelClient
from speechmatics.rt import AudioError
from speechmatics.rt import ClientMessageType

API_KEY = "test-key"


class ServerStubTransport:
    """Starts the session on connect. Records what the client sends."""

    def __init__(self):
        self.sent = []
        self.closed = False
        self._queue = asyncio.Queue()

    async def connect(self, headers=None):
        self._queue.put_nowait({"message": "RecognitionStarted", "id": "session-1"})

    async def send_message(self, payload):
        self.sent.append(payload)

    async def receive_message(self):
        return await self._queue.get()

    async def close(self):
        self.closed = True

    @property
    def message_types(self):
        return [json.loads(p)["message"] for p in self.sent if isinstance(p, str)]


class FailingSource(io.RawIOBase):
    def read(self, n=-1):
        raise OSError("disk read failed")


def make_client(cls, monkeypatch):
    monkeypatch.delenv("SPEECHMATICS_RT_URL", raising=False)
    client = cls(api_key=API_KEY)
    client._transport = ServerStubTransport()
    return client


def assert_cleaned_up(client):
    assert client._transport.closed
    assert client._recv_task.done()


@pytest.mark.asyncio
async def test_failed_read_raises_audio_error_after_cleanup(monkeypatch):
    client = make_client(AsyncClient, monkeypatch)

    with pytest.raises(AudioError, match="Failed to read audio source: disk read failed") as exc_info:
        await asyncio.wait_for(client.transcribe(FailingSource()), timeout=2.0)

    assert isinstance(exc_info.value.__cause__, OSError)
    assert not any(isinstance(p, bytes) for p in client._transport.sent)
    assert ClientMessageType.END_OF_STREAM not in client._transport.message_types
    assert_cleaned_up(client)


@pytest.mark.asyncio
async def test_multi_channel_failed_read_raises_audio_error(monkeypatch):
    client = make_client(AsyncMultiChannelClient, monkeypatch)
    sources = {"left": io.BytesIO(b"\0" * 1024), "right": FailingSource()}

    with pytest.raises(AudioError) as exc_info:
        await asyncio.wait_for(client.transcribe(sources), timeout=2.0)

    assert isinstance(exc_info.value.__cause__, OSError)
    assert ClientMessageType.END_OF_CHANNEL not in client._transport.message_types
    assert_cleaned_up(client)
