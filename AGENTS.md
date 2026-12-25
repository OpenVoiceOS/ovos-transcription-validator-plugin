# AGENTS.md

This repository is an OpenVoiceOS utterance transformer.
It asks an LLM on an OpenAI-compatible server if a transcription is valid.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_transcription_validator/__init__.py` | The plugin class, the default prompts and the request. |
| `ovos_transcription_validator/locale/<lang>/say_again.dialog` | Spoken requests to repeat. |
| `ovos_transcription_validator/version.py` | Version block that the release workflow writes. |
| `pyproject.toml` | Dependencies and the `neon.plugin.text` entry point. |
| `test/` | Tests. |
| `docs/` | Documentation and `check_examples.py`. |
| `.github/workflows/` | CI and release workflows. |

## Tests

`.github/workflows/build_tests.yml` calls `OpenVoiceOS/gh-automations` `build-tests.yml`.
That workflow builds the wheel, installs it, and runs `pytest test -v`.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest
.venv/bin/pytest test
```

The repository has no lint workflow.
Run `python3 docs/check_examples.py` after a change to the source or the docs.

## Rules that the tests enforce

- The package holds 13 locale folders with a `say_again.dialog` file. A new language changes this count in `test/test_packaging.py`.
- No two paths under `locale/` differ only in letter case.
- Each `es-ES` line is Spanish and each `eu-ES` line is Basque, by the word lists in `test/test_locale_language.py`.
- A language code with no region uses its default region (`test/test_default_region.py`).
- `MAX_LANG_DISTANCE` is inclusive (`test/test_lang_distance_boundary.py`).
- The entry point `ovos-transcription-validator-plugin` loads `TranscriptionValidatorPlugin`.

## Facts that the code does not show at first sight

- The entry point name loads the plugin, but the plugin reads its settings from `utterance_transformers.ovos-transcription-validator`.
- The workflows write `version.py` and `CHANGELOG.md`, so do not edit them.
- Pull requests go to `dev`.
