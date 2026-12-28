# Connect Jarvis to a local model

Jarvis runs the UI and voice pipeline. A second application on the same PC serves the chat model. These communicate through a local HTTP port. No account linking, cloud key or model copied into the Jarvis folder is required for a local server without authentication.

## LM Studio or Bionic

1. Download a chat or instruct model that fits the device. Load it in the server app. An embeddings model cannot answer questions.
2. Start the local server from the developer or API view. Keep it bound to this PC. Read the port from the displayed server URL.
3. In the extracted Jarvis folder, open **Connect Model.cmd**. Enter the port alone, for example `1235`, or the full address such as `http://127.0.0.1:1235/v1`.
4. Find the loaded model in the numbered list. Type the number and press Enter. This list may include downloaded but unloaded models. The test request can trigger loading if your runtime allows it.
5. Wait for **Connection passed**. Launch or restart Jarvis. The sidebar shows JARVIS. Hover over its on-device label to verify the connected model identifier.

The reference setup used port **1235** and `qwen3-4b-instruct-2507`. If your server displays **1234**, enter **1234**. Use the identifier your server reports.

[LM Studio server documentation](https://lmstudio.ai/docs/developer/lmstudio-server) · [OpenAI-compatible endpoints](https://lmstudio.ai/docs/developer/openai-compat)

## Ollama

Start Ollama on the same PC. Choose an installed **local** chat model. Check the installed tags in PowerShell with `ollama list`. If nothing is installed, download a suitable chat model first. An example for a smaller machine is `ollama pull llama3.2:3b`.

Run **Connect Model.cmd**, enter `11434`, choose the tag, and restart Jarvis after the connection test. Select a local tag if the data must remain on this PC. A local endpoint cannot guarantee what its server does upstream.

[Ollama compatibility reference](https://docs.ollama.com/api/openai-compatibility)

## Other runtimes and automation

The picker expects both of these operations on a local HTTP address.

| Request | Expected response |
| --- | --- |
| `GET /v1/models` | A JSON object with a `data` array of entries containing `id` |
| `POST /v1/chat/completions` | A stream of `data:` events containing `choices[0].delta.content` |

Only plain HTTP on `127.0.0.1` or `localhost` with a port is accepted. Jarvis connects to IPv4 loopback. A nonstandard URL prefix, a remote server, an embeddings-only model or a non-streaming endpoint will not work.

For a scripted setup, replace the model and port in this example with the values shown by your server.

```powershell
& ".\Connect Model.cmd" --url 1235 --model "qwen3-4b-instruct-2507"
& ".\Connect Model.cmd" --check
& ".\Start Jarvis.cmd"
```

On success the picker saves `%LOCALAPPDATA%\JarvisLocalBeta\connection.json`. No saved selection is replaced if the test fails. For a server that requires a bearer token, provide it through the process environment variable `JARVIS_API_KEY` to both the picker and launcher. Keep tokens out of the repository. A desktop shortcut does not inherit temporary variables from a PowerShell window.

**Optional planner.** Deterministic commands work without JSON Schema support. For a model and runtime that support structured output, add `--planner` to the connection command to enable multi-step requests. Schema compliance is separate from the streaming check. Jarvis previews model-planned changes. Reconnect without the flag and restart to disable the planner.

## Match the PC

Start with one model and one request at a time. A 3B–4B quantized instruct model and about 4,096 tokens of context are a reasonable starting experiment for a laptop with limited graphics memory. Measure speed on the target machine. Reduce context or GPU offload if the runtime reports insufficient VRAM. CPU inference can work with a suitable server. Speech recognition and synthesis also need CPU time.

The **Reconnect model** button retries the configuration loaded at launch. To switch ports or models, close Jarvis, run the picker and start Jarvis again.


