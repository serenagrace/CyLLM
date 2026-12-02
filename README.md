# CyLLM

[![Cynthia](https://img.shields.io/github/v/release/serenagrace/cynthia?label=Cynthia)](https://github.com/serenagrace/cynthia)
[![Tests](https://github.com/serenagrace/cyllm/actions/workflows/tests.yml/badge.svg)](https://github.com/serenagrace/cyllm/actions/workflows/tests.yml)

CyLLM provides Cynthia's local Ollama chat model, moderation, memory, owner
conversation, and Piper voice. Inference and speech run in a managed daemon.
The moderation filter stays in the plugin and runs before generated replies
are sent. The plugin does not change existing `llm` configuration, voice
settings, database tables, memories, or drive-backed chat journals.

CyLLM requires the Cynthia 2.0.0 build with external LLM support, Python 3.11,
and the cynthia-twitch plugin. Older builds labeled 2.0.0 that bundle the LLM
cannot load CyLLM; update Cynthia first. List every required plugin in
`plugins.toml`:

```toml
[[plugins]]
name = "cycapture"
repository = "https://github.com/serenagrace/cycapture.git"

[[plugins]]
name = "cynthia-obs"
repository = "https://github.com/serenagrace/cynthia-obs.git"

[[plugins]]
name = "cynthia-twitch"
repository = "https://github.com/serenagrace/cynthia-twitch.git"

[[plugins]]
name = "cyllm"
repository = "https://github.com/serenagrace/cyllm.git"
```

Install plugins as the non-root owner of Cynthia's virtual environment and
restart Cynthia. Ollama must be running and reachable at `llm.url`. Twitch
authorization, voice setup, commands, safety behavior, and configuration are
documented in [Cynthia's local chat guide](https://github.com/serenagrace/cynthia/blob/master/docs/local-chat.md).
Piper is installed with this plugin; the first voice use may download a model.

Removing CyLLM disables its model, filter, commands, and owner conversations;
it does not delete existing data. Stop Cynthia and restore a matching backup
to roll back to the formerly bundled LLM.

For development, install Cynthia and required plugins in a Python 3.11
environment, install `.[dev]`, run `pre-commit install`, and run
`python -m pytest`. The offline suite does not require Twitch or Ollama.

To bump the package version, run `python bin/bump_version.py patch` (or
`minor`, `major`, or an explicit `X.Y.Z`); add `--dry-run` to preview it.

Licensed under GPL-3.0-or-later; see [LICENSE](LICENSE).
