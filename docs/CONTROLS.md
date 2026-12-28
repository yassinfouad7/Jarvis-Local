# Voice and desktop controls

## First conversation

1. Wait for **Listening**. Say “Hey Jarvis, what time is it?”
2. After the reply, ask another question within about ten seconds. You can skip the wake phrase during this window.
3. Say “Hey Jarvis” while speech is playing to interrupt. Say “Go to sleep” during a follow-up to return to wake-only listening.
4. Press **Ctrl+M** to release the listening inputs. This mute setting persists. Press it again to reconnect microphones. The composer microphone is a separate, explicit one-shot dictation action.

**Settings → Test voice** plays a sample. Jarvis is the default voice after a normal setup. The voice checkbox silences or enables JARVIS. There are no other speech profiles. The listener compares available compatible inputs and selects a source for recognition. A headset helps reduce playback echo.

## Turn on only the controls you want

| Setting | Behavior |
| --- | --- |
| Desktop keyboard, mouse and screen commands | Allows supported foreground app control. Start with a blank Notepad document. |
| Web search, weather and currency data | Enables network lookups. Search with “Search for” or “Look up”. |
| Windows location | Allows weather for the current area when Web is enabled and there is no saved city. Use “Set weather city to Giza” or “Forget weather city”. |

**Desktop commands.** Keep the target in front. Say “Press Control Shift T”, “Press F11”, “Click File”, “Click here”, “Scroll down”, “List screen labels” or “Read my screen”. For a pending action, review its target and say “Confirm action” or “Cancel” within 35 seconds. Some actions require an on-screen decision. Escape cannot undo delivered input.

**YouTube.** With a video visible, say “Pause YouTube”, “Play YouTube”, “Press spacebar” or “Skip ad on YouTube”. Space follows keyboard focus. The dedicated Skip request checks the player for an enabled English or Arabic Skip button for about six seconds. It cannot skip a non-skippable ad. If multiple browser windows show YouTube, bring the intended video to the front before speaking.

**Limits.** The current screen reader uses Windows OCR, not general video understanding. It can miss text. Sensitive fields, unsupported apps and protected Windows shortcuts can be blocked. Risk detection is heuristic. A nearby speaker or recording may issue a command. Mute when unattended.

## Screen tasks

Say “Open Google and search for weather in Giza” to open the results in your default browser. “Search for weather in Giza” alone uses the in-app search. Both browser launch and desktop inputs require Desktop. Searches require Web.

For a sequence, say “Press Control L then press Escape”, “Switch to Notepad then select all” or “Open Notepad and type meeting notes”. Use up to six steps. Make typing or a click the last step. The app checks the target between steps and stops if focus changes unexpectedly. Say “Scroll down twice” or “Press right three times” to repeat common navigation actions.

“Find and click the video settings” asks the local model to pick an index from visible labels. Check the proposed label and confirm. Exact named clicks also check accessible names when OCR misses a toolbar control. These tools cannot reliably interpret unlabeled pictures, icons or all applications.

## Voice settings

- Enhanced wake detection is on by default. It checks short speech openings locally using Whisper when the wake model misses a phrase. Disable the enhanced option in a noisy room if you get extra triggers.
- The only voice is JARVIS. Setup installs its reference separately from the trained weights.
- On a fresh checkout, `Setup.cmd --text-only` skips the speech model downloads. `--voice` installs only listening assets and `--neural` installs only synthesis assets. Run plain `Setup.cmd` for both. These options do not remove existing downloads or reset saved preferences.

## Updating or removing the beta

Use separate extracted folders for releases. Close the old copy before launching a new one. Versions of this beta share `%LOCALAPPDATA%\JarvisLocalBeta`. The original desktop installation uses a different profile. Back up notes before removing a profile. Removing an extracted project folder leaves preferences, notes, local model server files and uv's shared cache in place.


