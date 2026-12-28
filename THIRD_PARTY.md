# Credits and distribution notes

This project is an unofficial Windows assistant for personal, noncommercial use. The repository does not grant rights to a brand, an actor's voice or third-party recordings. A license for original application code has not been selected. Retain upstream notices and review permissions before republishing.

## Included in the GitHub archive

- [FlynnCruse · openpeon-jarvis](https://github.com/FlynnCruse/openpeon-jarvis), jarvis-mk2 v1.0.0, copyright 2026 FlynnCruse. The source pack supplies a [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) notice. Setup downloads the public reference, then filters, trims, normalizes and resamples it. The adapter was trained on matched source and generated speech. See the [profile notes](app/JarvisVoice/README.md) and [included license notice](app/JarvisVoice/LICENSE.txt).
- The standard interface uses a drawn animated mark. The screenshot in the README shows this build. Local settings, notes, web history, personal reference recordings and model server files are excluded.

## Voice 3 and local artwork

The adapter also uses 11 additional recordings supplied for local training. No private audio or transcripts are included. The repository carries no independent license grant for those recordings. Check rights to share the trained weights before publishing them. The installed app keeps its local HUD artwork. This source archive uses a drawn mark.

## Installed separately

| Component | Purpose and upstream terms |
| --- | --- |
| [openWakeWord](https://github.com/dscripka/openWakeWord#license) | Wake detector and audio feature models. Upstream lists the pretrained models under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Local inference, [Whisper](https://github.com/openai/whisper) Base English and [Silero VAD](https://github.com/snakers4/silero-vad). |
| [ZipVoice](https://github.com/k2-fsa/ZipVoice) and [Vocos](https://github.com/gemelo-ai/vocos) | Neural speech model and vocoder. [Runtime and asset documentation](https://k2-fsa.github.io/sherpa/onnx/tts/zipvoice.html). |
| [Qt for Python](https://doc.qt.io/qtforpython-6/) | PySide6 interface. The setup installs wheels into a local environment. |
| [uv](https://docs.astral.sh/uv/) and [Python](https://www.python.org/) | Installation and isolated environments. See the two requirements files for the direct runtime dependencies. |

The model URLs and expected SHA-256 digests are in [tools/setup.py](tools/setup.py). The ZIP excludes downloaded inference models, runtimes and environments. Each provider's terms apply separately. The chat model is selected by the operator and has its own license.

## Optional services

Weather uses [Open-Meteo](https://open-meteo.com/) and [GeoNames](https://www.geonames.org/). Reference rates come from [Frankfurter](https://frankfurter.dev/) with [ExchangeRate-API](https://www.exchangerate-api.com/) as a fallback. Search uses DDGS with Yahoo, Startpage and Wikipedia, plus Bing as a fallback. Rates are dated reference values and may differ from a bank quote. Online services are disabled on a fresh profile until enabled.

