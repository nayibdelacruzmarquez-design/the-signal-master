import pytest
import asyncio
from src.signals import SignalManager


@pytest.mark.asyncio
async def test_successful_connection_and_emission():
    dispatcher = SignalManager()
    received_data = {}

    async def mock_callback(payload):
        nonlocal received_data
        received_data = payload.data

    dispatcher.connect("test_event", mock_callback)
    await dispatcher.emit("test_event", {"status": "ok"})

    assert received_data == {"status": "ok"}


@pytest.mark.asyncio
async def test_disconnection_prevents_execution():
    dispatcher = SignalManager()
    call_count = 0

    async def mock_callback(payload):
        nonlocal call_count
        call_count += 1

    dispatcher.connect("test_event", mock_callback)
    dispatcher.disconnect("test_event", mock_callback)
    await dispatcher.emit("test_event", {"status": "ok"})

    assert call_count == 0


@pytest.mark.asyncio
async def test_dead_letter_queue_captures_exceptions():
    dispatcher = SignalManager()

    async def faulty_callback(payload):
        raise ValueError("Oops!")

    dispatcher.connect("fail_event", faulty_callback)
    await dispatcher.emit("fail_event", {"data": 123})

    assert len(dispatcher.dead_letter_queue) == 1
    assert isinstance(dispatcher.dead_letter_queue[0][1], ValueError)