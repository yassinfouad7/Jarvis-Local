<div align="center">

# Jarvis Local

**A Windows voice assistant that runs on your PC and talks to the model you choose.**

`v0.9.0-beta.2` &nbsp; · &nbsp; `Windows x64` &nbsp; · &nbsp; `English voice` &nbsp; · &nbsp; `Personal, noncommercial use`

[Quick start](#quick-start) · [Connect a model](docs/MODELS.md) · [Voice and controls](docs/CONTROLS.md) · [Troubleshooting](#troubleshooting)

<img src="docs/home.png" alt="Jarvis Local showing its listening indicator, command library, YouTube controls and connected local model" width="880">

</div>

Say **“Hey Jarvis, pause YouTube.”** Leave your browser in front. Jarvis finds the player, presses Pause and stays quiet. Ask a follow-up, or interrupt a spoken answer by saying “Hey Jarvis” again.

**Voice 3** is the only speech profile. This release includes the new trained adapter, no audio recordings. Setup downloads and verifies a short public reference for the local synthesizer. [Training and evaluation](app/JarvisVoice/README.md)

The default installation includes **the JARVIS voice and hands-free wake detection**. Keyboard commands, calculations and timers run directly. Longer questions go to a local chat model through the OpenAI-compatible API on your PC.

## Quick start

You need a 64-bit Windows PC, a microphone for hands-free use, [uv](https://docs.astral.sh/uv/getting-started/installation/) and a local model server. The first installation needs internet access for dependencies and about 380 MB of speech model downloads. Allow several GB of free space plus whatever your chat model needs.

1. **Extract the full ZIP** into a writable folder such as `Documents\Jarvis Local`. Open the folder that contains `Setup.cmd`. If you cloned the repository, start there.
2. **Prepare the model.** Open [LM Studio](https://lmstudio.ai/), load a local chat or instruct model and start the local API server. Note its port. [Ollama and custom ports](docs/MODELS.md) work through the same connection screen.
3. **Install.** Double-click `Setup.cmd` and wait for the completion message. If uv is missing, run `winget install --id astral-sh.uv -e` in PowerShell, reopen the folder and retry. Setup creates two isolated Python environments under `work\`. No manual Python installation is needed with uv's default settings.
4. **Pair.** Double-click `Connect Model.cmd`. Enter the port, choose the number beside your chat model and wait for **Connection passed**. Jarvis tests a short streamed reply before saving the selection.
5. **Launch.** Run `Start Jarvis.cmd`. Look for **Listening** and **Model connected**. Say **“Hey Jarvis, what time is it?”** Then ask **“What is a solar eclipse?”** to check the language model.

**First launch** starts wake listening and JARVIS speech. Press **Ctrl+M** to mute. Desktop control, web services and location start off in a new profile. Enable each one separately in **Settings**. If you already run another copy, close it first to prevent duplicate wake responses.

| File | When to use it |
| --- | --- |
| `Setup.cmd` | First installation or repair. Existing model downloads are checked by SHA-256. |
| `Connect Model.cmd` | Pick another local model or change the port, then restart Jarvis. |
| `Check Setup.cmd` | Load speech models, synthesize a test line silently and check local chat. |
| `Start Jarvis.cmd` | Normal launch. Keep the local model server running. |
| `Create Shortcut.cmd` | Add an optional **Jarvis Local Beta** desktop shortcut. |

## What can I ask?

| Say or type | What happens | Needs |
| --- | --- | --- |
| “15% of 360” or “Focus timer” | Calculate locally or start a 25-minute timer | App only |
| “Explain gravity in two sentences” | Stream an answer using the model you selected | Local model |
| “Press spacebar” or “Switch tabs” | Send keys to the supported app in front | Desktop |
| “Skip ad on YouTube” | Wait briefly for an enabled Skip button in the video player | Desktop and an open video |
| “Open Google and search for lunar eclipses” | Open results in your default browser | Desktop and Web |
| “Scroll down twice” or “Snap window left” | Repeat navigation or rearrange the foreground window | Desktop |
| “Open Notepad and type meeting notes” | Open the editor and preview the typing action | Desktop |
| “Find and click the video settings” | Match your request to a visible label and ask before clicking | Desktop, OCR and local model |
| “List screen labels” then “Click item two” | Recognize visible text and target a matching control | Desktop and Windows OCR |
| “Summarize my screen” | Send recognized text to your local model | Desktop, OCR and local model |
| “Weather in Giza” then “What about tomorrow?” | Get the forecast and reuse the city | Web |
| “Common conversion rates today” | Show dated reference rates in Egyptian pounds. Try “Rates in USD” for another base | Web |
| “Search for lunar eclipses” | Fetch search snippets and summarize them locally | Web and local model |

**Ctrl+K** opens the command library. **Ctrl+N** starts a conversation. **Ctrl+,** opens Settings. **Esc** stops speech or cancels a pending action. [More controls and examples](docs/CONTROLS.md)

## Choose your model

| Server | Example base URL | Selection |
| --- | --- | --- |
| LM Studio | `http://127.0.0.1:1234/v1` | Use the port shown by your server. The reference PC uses **1235**. |
| Ollama | `http://127.0.0.1:11434/v1` | Choose an installed local chat tag. |
| Other compatible runtime | `http://127.0.0.1:PORT/v1` | Must list models and stream Chat Completions. |

The beta was tested with **Qwen3 4B Instruct 2507** on a Windows PC with an RTX 2050 and 24 GB RAM. This is a tested configuration, not a minimum. Start with a small quantized instruct model if memory is tight. Your server controls GPU offload, parallelism and context size. Changing chat models leaves speech recognition and voice selection intact.

## What stays on your device?

- Enhanced wake detection can also transcribe the opening seconds of speech locally to catch missed wake phrases. Turn this off in Settings for detector-only listening. Audio is buffered for wake detection and English transcription. The listener does not save recordings. Voice synthesis uses local files.
- The client only accepts a loopback model address. Choose an actual local model. A server can itself forward requests to a cloud provider or log them.
- Notes, facts and preferences live in `%LOCALAPPDATA%\JarvisLocalBeta`. They are separate from the source folder. The four most recent earlier chats stay in memory until exit.
- With Web enabled, explicit Google browser commands send the query to Google via your default browser. Other searches send search terms to the configured search services, weather sends a named place or coordinates, and currency lookups send currency codes. Location uses Windows permission and rounds device coordinates to 0.1°. A saved weather city takes priority.
- Common supported shortcuts and identified clicks can happen immediately. Riskier actions can prompt for confirmation or be blocked. Recognition and risk classification can make mistakes. A wake word does not establish who is speaking. Disable desktop control around sensitive work or untrusted audio.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| Model offline | Start the server, verify its port and run `Connect Model.cmd` again. Restart the app after changing the selection. |
| No wake response | Check **Listening**, Windows microphone access and the input list. Toggle Ctrl+M twice after changing devices. |
| No speech | Run `Check Setup.cmd`, repair with `Setup.cmd`, and enable spoken replies in Settings. The app stays silent if the neural voice is unavailable. |
| A click or shortcut fails | Enable desktop controls and keep one supported, non-elevated target in front. Avoid password fields and ambiguous labels. |
| Downloads stop | Retry setup from the same folder. Verified downloads are reused. Check the connection to GitHub Releases and the Python package index. |
| Slow or empty chat replies | Try a smaller local instruct model, reduce context in the server and check the streaming test. |

## Inside the repository

```text
app/
  Jarvis.pyw          Windows app, conversation and action dispatch
  connection.py       Loopback client and model picker
  core.py             Chat, memory and optional structured planning
  studio.py           PySide6 interface
  ears.py, inputs.py  Wake detection, input selection and transcription
  speech.py           Queued, interruptible local playback
  voice_*.py          Voice rendering and acoustic adaptation
  tasks.py            Browser search, action sequences and label selection
  desktop.py          Foreground and control checks
  keymap.py           Spoken shortcuts and virtual keys
  player.py           YouTube accessibility controls
  daily.py, intent.py Weather, rates and local command parsing
tools/                Installation, diagnostics and shortcut creation
tests/                Offline routing and safety checks
docs/                 Setup walkthroughs and screenshot
```

After installation, run the offline tests from the project folder in PowerShell.

```powershell
.\work\runtime\Scripts\python.exe -m unittest discover -s tests -v
```

### Release status and credits

**0.9.0-beta.2** is a feature-complete preview on the reference PC. Other audio drivers, UI languages and model servers still need broader testing. [Release notes](CHANGELOG.md) · [Third-party notices and usage terms](THIRD_PARTY.md)

This is an unofficial personal project. It has no affiliation with Marvel, Disney, an actor or a model provider. The voice profile uses a noncommercial source pack. Review the component terms before redistributing any build.

