"""Isolated chat model service and its private implementation."""

# Older 2.0.0 builds bundled the LLM and cannot safely load this plugin.
try:
    from cynthia.utils.plugin_events import NoticeHandlers as _NoticeHandlers
except ImportError as error:
    raise ImportError(
        "CyLLM needs a Cynthia build with external LLM plugin support."
    ) from error
