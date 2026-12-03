import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from cynthia.utils.ipc import DaemonUnavailable
from cynthia.utils.plugin_events import NoticeHandlers
from host_support import cynthia_host

from cyllm.cog import LLMAdapter


def test_owner_model_timeout_is_contained_and_worker_is_cancellable():
    class Typing:
        async def __aenter__(self):
            pass

        async def __aexit__(self, *_):
            pass

    async def run():
        message = SimpleNamespace(
            channel=SimpleNamespace(typing=Typing),
            author=SimpleNamespace(display_name="owner"),
            content="hello",
            reply=AsyncMock(),
        )
        bot = SimpleNamespace(
            wait_until_ready=AsyncMock(),
            dman=SimpleNamespace(
                request=AsyncMock(side_effect=DaemonUnavailable("unavailable"))
            ),
        )
        cog = LLMAdapter(bot)
        cog.queue.put_nowait(message)
        task = asyncio.create_task(cog.owner_conversations())
        await asyncio.wait_for(cog.queue.join(), 1)
        message.reply.assert_awaited_once()
        assert "unavailable" in message.reply.await_args.args[0]
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    asyncio.run(run())


def test_cog_registers_and_removes_notice_handler():
    async def run():
        bot = SimpleNamespace(daemon_notice_handlers=NoticeHandlers(), test_mode=True)
        cog = LLMAdapter(bot)
        await cog.cog_load()
        assert bot.daemon_notice_handlers["llm.filtered"] == cog.filtered_notice
        with pytest.raises(ValueError):
            await LLMAdapter(bot).cog_load()
        await cog.cog_unload()
        assert not bot.daemon_notice_handlers

    asyncio.run(run())


def test_owner_listener_requires_enabled_owner_dm(cynthia_host):
    async def run():
        async with cynthia_host(
            {"bot": {"owner": "42"}, "llm": {"enabled": True, "owner_talk": True}}
        ) as bot:
            bot.test_mode = False
            cog = LLMAdapter(bot)
            message = SimpleNamespace(
                guild=None,
                author=SimpleNamespace(id=42, bot=False),
                content="hello",
                reply=AsyncMock(),
            )
            await cog.on_message(message)
            assert cog.queue.get_nowait() is message
            message.author.id = 7
            await cog.on_message(message)
            message.author.id = 42
            message.content = "/status"
            await cog.on_message(message)
            message.content = "hello"
            bot.config["llm_owner_talk"] = False
            await cog.on_message(message)
            assert cog.queue.empty()
            bot.test_mode = True

    asyncio.run(run())
