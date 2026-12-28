# Release notes

## 0.9.0-beta.2 · Voice 3

- Retrained the acoustic adapter with 11 additional recordings. Kept JARVIS as the only speech profile and extended the end of “sir”.
- Added a second local wake check for missed or quiet phrases.
- Added browser search, repeatable navigation, window layouts, multi-step desktop commands and assisted label selection.
- Updated assistant identity and kept the selected inference model separate.

## 0.9.0-beta.1 · First shareable Windows beta

- Use the latest 85-pair voice adapter without bundling any training audio.
- Pair a local chat server by port and verified model identifier. The model picker tests a streamed response before saving.
- Start with the JARVIS voice, “Hey Jarvis”, follow-up listening, interruption and automatic microphone selection.
- Use local desktop controls, guarded actions, Windows OCR and a YouTube player controller.
- Check forecasts, world time and dated exchange rates on request. Web and Windows location are optional.
- Run chat, timers, calculations, notes and memory from a PySide6 interface with a searchable command library.

### Scope of validation

The first beta was exercised on one Windows x64 PC with a local Qwen3 4B model. A fresh installation loaded both microphones, the wake detector, Whisper, the speech generator and the model connection. The desktop build was checked against a live YouTube player. The offline command tests use no real computer input.

Other model servers, languages and audio hardware need additional validation. The release does not include a chat model, a signed installer or automatic startup. Applications with custom accessibility controls may behave differently.

