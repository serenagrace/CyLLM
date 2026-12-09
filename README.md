# CyLLM

[![Cynthia](https://img.shields.io/github/v/release/serenagrace/cynthia?label=Cynthia)](https://github.com/serenagrace/cynthia)
[![Tests](https://github.com/serenagrace/cyllm/actions/workflows/tests.yml/badge.svg)](https://github.com/serenagrace/cyllm/actions/workflows/tests.yml)

CyLLM provides Cynthia's local Ollama chat model, moderation, memory, owner
conversation, and Piper voice. Inference and speech run in a managed daemon.
The moderation filter stays in the plugin and runs before generated replies
are sent. The plugin does not change existing `llm` configuration, voice
settings, database tables, memories, or drive-backed chat journals.

CyLLM 1.0.1 requires Cynthia 2.0.1, Python 3.11, and cynthia-twitch 1.0.1 or newer
compatible releases. Stage and test the complete compatible plugin set with
Cynthia 2.0.1 in a separate environment; do not mix it with older core or plugin
releases.

## Installation

Install Ollama on the model host using the
[official instructions](https://docs.ollama.com/linux), then pull a model:

```bash
ollama pull llama3.2:3b
curl --fail http://127.0.0.1:11434/api/tags
```

Configure `llm.url` and `llm.model` for your server and chosen model. Piper
is installed with the plugin; the first voice use may download a model. See
[CyCapture](https://github.com/serenagrace/cycapture) and
[Cynthia OBS](https://github.com/serenagrace/cynthia-obs) for their system
dependencies.

List every required plugin in `plugins.toml`:

```toml
plugins = [
    "serenagrace/cycapture",
    "serenagrace/cynthia-obs",
    "serenagrace/cynthia-twitch",
    "serenagrace/cyllm",
]
```

Shorthand requires Cynthia 2.0.3 or later. Merge entries into your existing
`plugins` array. Older hosts require explicitly named `[[plugins]]`
entries with full GitHub URLs.

Cynthia 2.0.4 or later can resolve required plugins from their
`dependency_repositories` metadata. On older hosts, list each required
plugin explicitly as shown above.

Install plugins as the non-root owner of Cynthia's virtual environment and
restart Cynthia. Ollama must be running and reachable at `llm.url`. Twitch
authorization, voice setup, commands, safety behavior, and configuration are
documented in [Cynthia's local chat guide](https://github.com/serenagrace/cynthia/blob/master/docs/local-chat.md).

Removing CyLLM disables its model, filter, commands, and owner conversations;
it does not delete existing data. Stop Cynthia and restore a matching backup
to roll back to the formerly bundled LLM.

When a compatible Canalave installation enables ingest coordination, CyLLM
waits for any active request, unloads its model, and disables model requests
until the archive queue finishes. This temporary pause does not change the
owner's saved switches. After interrupted ingest, it remains disabled until
the archive's recovery procedure confirms its old model server has stopped.

## Development

Install the Python 3.11 development dependencies, then run
`env/bin/pre-commit install --install-hooks` to enable formatting checks on
commits and pushes. Activate `env` before running `bin/black.sh` to format the
project.

Licensed under GPL-3.0-or-later; see [LICENSE](LICENSE).
