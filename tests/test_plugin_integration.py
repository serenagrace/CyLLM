import asyncio
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock

import discord
import pytest
from cynthia.bot.applications.tree import CommandTree
from cynthia.daemons import dman as dman_module
from cynthia.daemons.daemon import Daemon
from cynthia.plugins import Plugin, PluginManager, read_manifest
from cynthia.utils.plugin_events import NoticeHandlers
from discord.ext import commands


def test_plugin_exports_load_with_twitch(monkeypatch, tmp_path):
    twitch = ModuleType("test_cyllm_twitch")
    twitch.TwitchDaemon = type(
        "TwitchDaemon", (Daemon,), {"__module__": twitch.__name__}
    )
    monkeypatch.setitem(sys.modules, twitch.__name__, twitch)
    monkeypatch.setattr(dman_module, "_core_modules", lambda *_: [])
    plugin = read_manifest(Path(__file__).resolve().parents[1], Plugin("cyllm", ""))
    plugins = PluginManager(tmp_path / "plugins.toml")
    plugins.active = {
        "cynthia-twitch": Plugin(
            "cynthia-twitch", "", daemons=("test_cyllm_twitch:TwitchDaemon",)
        ),
        "cyllm": plugin,
    }
    manager = dman_module.DMan.__new__(dman_module.DMan)
    manager.context = SimpleNamespace(plugins=plugins)
    _, errors = manager.load_daemons()
    assert not errors
    assert manager.loaded_daemons["LLMDaemon"].__module__ == "cyllm.daemon"

    async def run():
        bot = commands.Bot(
            command_prefix="!", intents=discord.Intents.none(), tree_cls=CommandTree
        )
        bot.plugins = plugins
        bot.test_mode = True
        bot.daemon_notice_handlers = NoticeHandlers()
        tree = bot.tree
        try:
            _, errors = await tree.load_commands()
            assert not errors
            assert tree.get_command("llm") is not None
            await bot.load_extension("cyllm.cog")
            assert "llm.filtered" in bot.daemon_notice_handlers
            await bot.unload_extension("cyllm.cog")
            assert not bot.daemon_notice_handlers
        finally:
            await bot.close()

    asyncio.run(run())


def test_llm_start_stop_use_all_switch_and_voice_commands_remain_owner_only(
    monkeypatch,
):
    from discord import app_commands

    from cyllm import applications

    async def run():
        switches = {name: False for name in applications.SWITCHES}
        request = AsyncMock(
            return_value={
                "switches": switches,
                "twitch": {},
                "channel": "",
                "may_talk": False,
            }
        )
        monkeypatch.setattr(applications, "request", request)
        interaction = SimpleNamespace(
            response=SimpleNamespace(defer=AsyncMock()),
            followup=SimpleNamespace(send=AsyncMock()),
        )
        await applications.start.callback(interaction)
        request.assert_awaited_with(
            interaction, "switch", switch_name="all", enabled=True
        )
        await applications.stop.callback(interaction)
        request.assert_awaited_with(
            interaction, "switch", switch_name="all", enabled=False
        )
        assert len(applications.llm.commands) == 25
        voice = applications.llm.get_command("voice")
        unauthorized = SimpleNamespace(
            user=SimpleNamespace(id=2), client=SimpleNamespace(owner="1")
        )
        with pytest.raises(app_commands.CheckFailure):
            await voice.get_command("list")._check_can_run(unauthorized)
        with pytest.raises(app_commands.CheckFailure):
            await voice.get_command("set")._check_can_run(unauthorized)

    asyncio.run(run())
