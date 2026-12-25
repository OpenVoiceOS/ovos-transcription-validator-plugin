# Validation

<!-- agent-hint
covers: what the plugin checks, the request to the LLM, the prompts and the return values
source: ovos_transcription_validator/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: rejection.md
-->

This page tells you which text the plugin checks and how it reads the reply of the model.

## The steps

```mermaid
flowchart TD
    A[Utterances from speech-to-text] --> B{Is the first one empty?}
    B -- yes --> K[Keep]
    B -- no --> C[Send the first one and its language to the LLM]
    C -- request fails --> K
    C --> D{Is the reply True?}
    D -- yes --> K
    D -- no --> R[Reject]
```

- The plugin sends only the first utterance of the list. A rejection removes the full list.
- An empty list, or a first utterance with only spaces, goes through with no request.
- The plugin takes the language from the `lang` value of the message context. Without it, the plugin takes the language of the session.
- Each utterance waits for the reply of the server.

## The request

The plugin sends a `POST` request to `api_url` plus `/chat/completions`.
The body holds `model`, `messages`, `max_tokens`, `temperature`, `top_p`, `frequency_penalty`, `presence_penalty`, `stop` and `n` with the value 1.
`messages` holds one system message and one user message.

## The reply

The plugin removes the spaces around the reply and compares it with `true`, in any letter case.
Only `True` keeps the utterance.
`True.`, `Yes` and an empty reply all reject it.
With the default `stop_token` and `max_tokens`, the reply is short.
Test your model before you use it: a model that does not answer with the word `True` makes the plugin reject each utterance.

The plugin keeps the utterance and logs an error in these conditions:

- The request reaches the timeout.
- The server does not accept a connection.
- The server returns an HTTP error status.
- The reply holds an `error` object.
- The reply has no `choices` entry with a message.

## The default prompts

The system prompt names these languages: en, pt, es, ca, gl, eus, it, fr, de, nl, da.
The plugin sends other language codes to the model too.

The system prompt gives these examples to the model:

| Language | Sentence | Answer |
| :--- | :--- | :--- |
| `en` | `Play the next song.` | `True` |
| `en` | `Potato stop green light now yes.` | `False` |
| `pt` | `Liga as luzes da sala.` | `True` |
| `pt` | `Céu laranja vai cadeira não som.` | `False` |

The user prompt is:

```text
Language: {lang}
Sentence: "{transcribed_text}"
Answer:
```

## Your own prompts

Set `prompt_template_system` to the path of a text file.
The plugin sends the content of the file as the system message.

Set `prompt_template_user` to the path of a text file.
The plugin fills `{lang}` and `{transcribed_text}` in the content.
Write each literal brace twice.

The plugin reads the files for each utterance.
When it cannot read a file, it logs an error and uses the default prompt.

## Return values

`transform()` returns a list of utterances and a context dictionary.

| Result | Utterances | Context |
| :--- | :--- | :--- |
| Kept | the input list | `{}` |
| Rejected | `[]` | `{"canceled": True, "cancel_word": "[MISTRANSCRIPTION]"}` |

The class is `TranscriptionValidatorPlugin` in the `ovos_transcription_validator` module.
It registers in the `neon.plugin.text` entry point group.
The plugin sets its priority to 1 and does not read a `priority` setting.
`ovos-core` runs utterance transformers after speech-to-text and before intent matching.
The plugin is not a pipeline stage, so do not add it to the `pipeline` list.

---

[← Prev](index.md) · [Home](index.md) · [Next →](rejection.md)
