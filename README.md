# OVOS Transcription Validator Plugin

<!-- agent-hint
covers: what the plugin does, how to install it and how to configure it
source: ovos_transcription_validator/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) utterance transformer asks a large language model (LLM) if a speech-to-text (STT) transcription is valid.
OpenVoiceOS stops an utterance that the plugin rejects, before intent matching.
The LLM must be on a server with an OpenAI-compatible API.

**With no settings, the plugin sends each transcription to `https://llama.smartgic.io/v1`.**
Set `api_url` to select your own server.

## Install

```bash
uv pip install --prerelease=allow ovos-transcription-validator-plugin
```

Use `--prerelease=allow`.
The stable release 0.1.0 does not match these pages: for example, it has no `da-DK` and no `sv-SE` prompts.
Install the plugin in the environment that runs `ovos-core`, add the configuration, and restart OpenVoiceOS.

## Configuration

Add the two blocks to `mycroft.conf`.
Replace the URL and the key with the values of your server.

```json
{
  "utterance_transformers": {
    "ovos-transcription-validator-plugin": {},
    "ovos-transcription-validator": {
      "api_url": "https://llm.example.org/v1",
      "api_key": "YOUR_KEY",
      "mode": "reprompt"
    }
  }
}
```

The two names have different functions:

- `ovos-transcription-validator-plugin` is the entry point name. This block loads the plugin. `"active": false` in this block turns the plugin off.
- `ovos-transcription-validator` holds the settings. The plugin does not read its settings from the other block.

ovos-core can log a warning that `ovos-transcription-validator` is not installed.
The plugin reads the settings from that block all the same.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `api_url` | `"https://llama.smartgic.io/v1"` | Base URL of the API. The plugin adds `/chat/completions`. |
| `api_key` | `"sk-xxxx"` | Key that the plugin sends as a `Bearer` token. Set `null` or `""` to send no key. |
| `model` | `"qwen2.5:7b"` | Model name. The server must have this model. |
| `mode` | `"ignore"` | `"reprompt"` speaks a request to repeat. `"ignore"` speaks nothing. |
| `error_sound` | `false` | In `ignore` mode, `true` plays the error sound. A string is the URI of a different sound. |
| `prompt_template_system` | not set | Path of a file that replaces the system prompt. |
| `prompt_template_user` | not set | Path of a file that replaces the user prompt. |
| `max_tokens` | `3` | Sent to the API as `max_tokens`. |
| `temperature` | `0.0` | Sent to the API as `temperature`. |
| `top_p` | `0.2` | Sent to the API as `top_p`. |
| `frequency_penalty` | `0` | Sent to the API as `frequency_penalty`. |
| `presence_penalty` | `0` | Sent to the API as `presence_penalty`. |
| `stop_token` | `["\n", " "]` | Sent to the API as `stop`. |
| `api_timeout` | `10` | Timeout of the request, in seconds. |

## What happens

The plugin keeps the utterance when the reply of the model is `True`, in any letter case.
It rejects the utterance for any other reply.
It keeps the utterance when the request fails.

For example, the default prompt tells the model that `Play the next song.` is valid.
It tells the model that `Potato stop green light now yes.` is not valid.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The pages in reading order. |
| [Validation](docs/validation.md) | What the plugin checks, the prompts and the return values. |
| [Rejected utterances](docs/rejection.md) | Modes, sounds, bus messages and the languages of the spoken prompt. |
| [Utterance transformers, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/utterance-transformers/) | How OpenVoiceOS loads and runs transformers. |

## Credits

[TigreGotico](https://github.com/TigreGotico) is the author of this plugin.

## License

[Apache-2.0](LICENSE)
