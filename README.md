# CyLLM

Local Ollama chat, filtering, memory, owner conversations, and Piper voice
for Cynthia. Inference and speech run in a managed daemon.

## Getting started

Use Cynthia 2.3+, compatible plugins, and Python 3.11. Install
[Ollama](https://docs.ollama.com/linux) on the model host:

```bash
ollama pull llama3.2:3b
curl --fail http://127.0.0.1:11434/api/tags
```

Set `llm.url` and `llm.model` in Cynthia's `config.yaml`. Merge into
`plugins.toml` and restart through the non-root environment:

```toml
plugins = ["serenagrace/cyllm"]
```

Cynthia resolves Twitch, OBS, and capture dependencies. Their software and
credentials still need setup.

## FAQ

**How do I enable public replies?** Configure Twitch authorization and test
`/llm` controls privately first. Speaking, event remarks, and voice default off;
use `/llm start` and `/llm stop` for the main switch. Filtering is not a safety
guarantee.

**Where does voice play?** Piper is included; first use may download a model.
Voice goes to OBS, not the WebRTC viewer.

**Does removal delete memory?** No. Existing configuration, database records,
memories, and drive journals remain. Journals can contain personal information.

**Why is inference paused?** Optional Canalave ingest coordination unloads the
model. Interrupted ingest needs explicit recovery before CyLLM resumes.

[Chat and voice guide](https://serenegrace.io/docs/cynthia/plugins/cyllm/).
Licensed under [GPL-3.0-or-later](LICENSE).
