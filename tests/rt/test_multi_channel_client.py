import asyncio
import io
import json

import pytest

from speechmatics.rt import AsyncMultiChannelClient
from speechmatics.rt import ServerMessageType
from speechmatics.rt import TimeoutError as RTTimeoutError
from speechmatics.rt._exceptions import TransportError


class LateReplyTransport:
    """Sends `replies` a moment after the last EndOfChannel, like the real service does."""

    def __init__(self, replies):
        self._replies = replies
        self._open_channels = 2
        self._queue = asyncio.Queue()

    async def connect(self, headers=None):
        self._queue.put_nowait({"message": "RecognitionStarted", "id": "session-1"})

    async def send_message(self, payload):
        if json.loads(payload)["message"] == "EndOfChannel":
            self._open_channels -= 1
            if self._open_channels == 0:
                asyncio.get_running_loop().call_later(0.05, self._reply)

    def _reply(self):
        for reply in self._replies:
            self._queue.put_nowait(reply)

    async def receive_message(self):
        message = await self._queue.get()
        if isinstance(message, Exception):
            raise message
        return message

    async def close(self):
        pass


def two_channels():
    return {"left": io.BytesIO(b"\0" * 1024), "right": io.BytesIO(b"\0" * 1024)}


@pytest.mark.asyncio
async def test_transcribe_waits_for_the_last_transcript():
    """transcribe() used to return right after the last EndOfChannel, so `async with` closed the
    connection before the final transcripts arrived."""
    transcripts = []

    async with AsyncMultiChannelClient(api_key="test-key") as client:
        client._transport = LateReplyTransport(
            [
                {"message": "AddTranscript", "channel": "left", "metadata": {"transcript": "last words"}},
                {"message": "EndOfTranscript"},
            ]
        )
        client.on(ServerMessageType.ADD_TRANSCRIPT, lambda msg: transcripts.append(msg["metadata"]["transcript"]))
        await asyncio.wait_for(client.transcribe(two_channels()), timeout=2.0)

    assert transcripts == ["last words"]


@pytest.mark.asyncio
@pytest.mark.parametrize("reply", [{"message": "Error", "reason": "Internal error"}, TransportError("reset")])
async def test_transcribe_stops_waiting_when_the_session_fails(reply):
    async with AsyncMultiChannelClient(api_key="test-key") as client:
        client._transport = LateReplyTransport([reply])
        await asyncio.wait_for(client.transcribe(two_channels()), timeout=2.0)


@pytest.mark.asyncio
async def test_timeout_covers_the_wait_for_the_last_transcript():
    async with AsyncMultiChannelClient(api_key="test-key") as client:
        client._transport = LateReplyTransport([])
        with pytest.raises(RTTimeoutError):
            await client.transcribe(two_channels(), timeout=0.2)
