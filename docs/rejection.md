# Rejected utterances

<!-- agent-hint
covers: what occurs when the plugin rejects an utterance, and the languages of the spoken prompt
source: ovos_transcription_validator/__init__.py, ovos_transcription_validator/locale/
generated: no
verify: python3 docs/check_examples.py
see: validation.md
-->

This page tells you what you hear and which bus messages occur when the plugin rejects an utterance.

## What you hear

`ovos-core` sees `canceled` in the context and stops the utterance.
It plays its cancel sound, which `sounds.cancel` in `mycroft.conf` sets.
It emits `ovos.utterance.cancelled` and `ovos.utterance.handled`.

The `mode` and `error_sound` settings add to that:

| `mode` | What the plugin adds |
| :--- | :--- |
| `"ignore"` | Nothing. With `error_sound` set, it plays the error sound. |
| `"reprompt"` | A `speak` message with a request to repeat, and `listen` set to `true`. |
| any other value | Nothing. |

In `reprompt` mode, a language with no spoken prompt gets the error sound, also when `error_sound` is `false`.

With `error_sound` set to `true`, the sound is `sounds.error` of `mycroft.conf`, or `snd/error.mp3` without that key.
With a string, the sound is that URI.

## Bus messages

| Message | Data | When |
| :--- | :--- | :--- |
| `speak` | `utterance`, `listen` set to `true`, `lang` | `reprompt` mode, with a prompt for the language |
| `mycroft.audio.play_sound` | `uri` | The plugin plays the error sound |

The plugin sends the two messages with no context from the utterance.
The bus client of `ovos-core` adds its own session, which is the default session.
The messages do not copy the session or the client of the utterance.

## Languages of the spoken prompt

The plugin picks one line at random from the `say_again.dialog` file of the closest language.
A language code with no region uses its default region, so `pt` uses the `pt-PT` lines.
When no language is close, there is no prompt.
The lines come from the package, and no setting changes them.

The LLM check does not use these files.

| Language | One of the lines |
| :--- | :--- |
| `pt-PT` | Desculpe, pode repetir? |
| `pt-BR` | Desculpe, pode repetir? |
| `es-CO` | No folder of its own. The plugin picks the closest language. |
| `fr-FR` | Désolé, pouvez-vous répéter ? |
| `it-IT` | Potresti ripetere questo? |
| `de-DE` | Das habe ich nicht verstanden. Würden Sie es bitte wiederholen? |
| `nl-NL` | Hmm, ik ben er niet zeker van of ik het goed heb gehoord. Kunt u het herhalen? |
| `da-DK` | Kan du gentage det? |
| `kab` | Not supported. |
| `hi-IN` | Not supported. |
| `bn-IN` | Not supported. |
| `mwr` | Not supported. |
| `ca-ES` | Hmm, no estic segur d'haver-ho escoltat bé. Podeu repetir-ho? |
| `en-US` | Could you repeat that? |
| `es-ES` | Lo siento, ¿puedes repetirlo? |
| `eu-ES` | Barkatu, galdera errepika dezakezu? |
| `gl-ES` | Podería repetir iso? |
| `sv-SE` | Kan du upprepa det? |

---

[← Prev](validation.md) · [Home](index.md)
