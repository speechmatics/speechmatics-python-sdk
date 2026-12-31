import asyncio
from unittest.mock import AsyncMock
from unittest.mock import Mock

import pytest

from speechmatics.voice import AgentServerMessageType
from speechmatics.voice import EndOfTurnConfig
from speechmatics.voice import EndOfUtteranceMode
from speechmatics.voice import VoiceAgentClient
from speechmatics.voice import VoiceAgentConfig
from speechmatics.voice._turn import TurnTaskProcessor


async def _expire_timer(processor):
    timer = asyncio.create_task(asyncio.sleep(0))
    processor.add_task(timer, "timer")
    # Register the processor's waiter first. On expiry it queues the callback
    # before this coroutine resumes, but the callback has not yet run.
    await asyncio.sleep(0)
    await timer


@pytest.mark.asyncio
@pytest.mark.parametrize("next_turn", [False, True])
async def test_expired_timer_cannot_finalize_after_reset(next_turn):
    done = Mock()
    processor = TurnTaskProcessor("turn", done_callback=done)
    await _expire_timer(processor)

    if next_turn:
        processor.complete_handler()
    else:
        processor.reset()  # Speech resumed within the same turn.
    await asyncio.sleep(0)

    done.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("name", ["timer", "additional"])
async def test_expired_timer_waits_for_new_work(name):
    done = Mock()
    processor = TurnTaskProcessor("turn", done_callback=done)
    await _expire_timer(processor)

    release = asyncio.Event()
    task = asyncio.create_task(release.wait())
    processor.add_task(task, name)
    try:
        await asyncio.sleep(0)
        done.assert_not_called()
    finally:
        release.set()
        await task
        await asyncio.sleep(0)

    done.assert_called_once_with()


@pytest.mark.asyncio
async def test_tasks_finishing_together_finalize_once():
    done = AsyncMock()
    processor = TurnTaskProcessor("turn", done_callback=done)
    tasks = [asyncio.create_task(asyncio.sleep(0)) for _ in range(2)]
    for i, task in enumerate(tasks):
        processor.add_task(task, str(i))

    await asyncio.gather(*tasks)
    await asyncio.sleep(0)

    done.assert_awaited_once_with()


def _client(forced=False):
    config = VoiceAgentConfig(
        end_of_utterance_mode=EndOfUtteranceMode.ADAPTIVE,
        end_of_turn_config=EndOfTurnConfig(use_forced_eou=forced),
    )
    return VoiceAgentClient(api_key="NONE", config=config)


@pytest.mark.asyncio
@pytest.mark.parametrize("manual", [False, True])
async def test_speaker_resuming_before_queue_delivery_invalidates_only_automatic_finalize(manual):
    client = _client()
    client._emit_segments = AsyncMock()
    if manual:
        client.finalize()
    else:
        await _expire_timer(client._turn_handler)

    emit = await asyncio.wait_for(client._stt_message_queue.get(), timeout=1)
    await client._handle_speaker_started("S1", 0.5)
    await emit()

    if manual:
        client._emit_segments.assert_awaited_once_with(finalize=True, is_eou=True)
    else:
        client._emit_segments.assert_not_awaited()


@pytest.mark.asyncio
async def test_speaker_resuming_before_force_request_cancels_it():
    client = _client(forced=True)
    client.force_end_of_utterance = AsyncMock()
    await _expire_timer(client._turn_handler)
    await asyncio.sleep(0)  # Timer callback ran, but the force request hasn't started yet.
    await client._handle_speaker_started("S1", 0.5)
    await asyncio.sleep(0)
    client.force_end_of_utterance.assert_not_awaited()


@pytest.mark.asyncio
async def test_forced_final_without_previous_partial_still_finishes():
    client = _client(forced=True)
    ended = Mock()
    client.on(AgentServerMessageType.END_OF_TURN, ended)

    async def force():
        # A forced final can be the first recognition of speech, resetting the timer itself.
        word = {"start_time": 0.1, "end_time": 0.2, "alternatives": [{"content": "hello"}]}
        await client._handle_transcript({"results": [word]}, is_final=True)
        await client._handle_transcript({"results": []}, is_final=False)
        client.emit(AgentServerMessageType.END_OF_UTTERANCE, {})

    client.force_end_of_utterance = force
    await _expire_timer(client._turn_handler)
    emit = await asyncio.wait_for(client._stt_message_queue.get(), timeout=1)
    await emit()

    ended.assert_called_once()
