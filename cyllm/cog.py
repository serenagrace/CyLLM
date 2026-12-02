"""Discord-side adapters for the local model worker."""

import asyncio
import logging

from cynthia.utils.ipc import IPCError
from discord.ext import commands

from .applications import format_filtered_notice

logger = logging.getLogger(__name__)


class LLMAdapter(commands.Cog):
    """Deliver model notices and serialize owner DM conversations."""

    def __init__(self, bot):
        self.bot = bot
        self.queue = asyncio.Queue(maxsize=10)
        self.task = None

    async def cog_load(self):
        self.bot.daemon_notice_handlers.register("llm.filtered", self.filtered_notice)
        if not self.bot.test_mode:
            self.task = asyncio.create_task(self.owner_conversations())

    async def cog_unload(self):
        self.bot.daemon_notice_handlers.unregister("llm.filtered", self.filtered_notice)
        if self.task is not None:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)

    async def filtered_notice(self, content):
        async with asyncio.timeout(10):
            owner = await self.bot.fetch_user(int(self.bot.owner))
            await owner.send(**format_filtered_notice(content))

    @commands.Cog.listener()
    async def on_message(self, message):
        bot = self.bot
        if (
            not bot.test_mode
            and message.guild is None
            and not message.author.bot
            and str(message.author.id) == str(bot.owner)
            and bot.config.get("llm_enabled", True)
            and bot.config.get("llm_owner_talk", False)
            and message.content.strip()
            and not message.content.startswith(("/", "!"))
        ):
            try:
                self.queue.put_nowait(message)
            except asyncio.QueueFull:
                await message.reply(
                    "Owner conversation queue is full.", mention_author=False
                )

    async def owner_conversations(self):
        await self.bot.wait_until_ready()
        while True:
            message = await self.queue.get()
            try:
                async with message.channel.typing():
                    result = await self.bot.dman.request(
                        "LLMDaemon",
                        "owner_conversation",
                        owner=message.author.display_name,
                        text=message.content,
                        timeout=300,
                    )
                text = result["text"] if isinstance(result, dict) else result
                async with asyncio.timeout(10):
                    await message.reply(text, mention_author=False)
            except asyncio.CancelledError:
                raise
            except (IPCError, TimeoutError) as exc:
                logger.warning("Owner model conversation failed: %s", exc)
                try:
                    async with asyncio.timeout(10):
                        await message.reply(
                            "The model service is unavailable or did not finish in time.",
                            mention_author=False,
                        )
                except Exception:
                    logger.exception("Could not deliver model failure.")
            except Exception:
                logger.exception("Owner model conversation failed.")
            finally:
                self.queue.task_done()


async def setup(bot):
    await bot.add_cog(LLMAdapter(bot))
