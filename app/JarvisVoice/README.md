# JARVIS voice profile

Source audio comes from [FlynnCruse's openpeon-jarvis](https://github.com/FlynnCruse/openpeon-jarvis), jarvis-mk2 v1.0.0, copyright 2026 FlynnCruse. The supplied [license notice](LICENSE.txt) specifies [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Keep this notice with the profile. This is an unofficial synthetic adaptation for noncommercial use.

## Voice 3

The same acoustic adapter is used in the desktop update and this archive. Setup fetches one public reference clip, checks its SHA-256 digest and converts it to 24 kHz mono. The original reference audio and training recordings are excluded from the ZIP.

Eleven additional recordings were segmented and transcribed locally. After trimming and filtering, 218 clips remained (904.91 seconds). Of these, 196 clips (813.02 seconds) contributed to training. Twenty-two were reserved for evaluation. New and earlier examples contributed 281 aligned training pairs in total.

The adapter learns timing and spectral corrections from aligned speech. ZipVoice and Vocos are pretrained and frozen. The table reports root mean squared error in decibels for the aligned spectral correction on comparable held-out pairs. One new pair fell outside the duration-ratio filter. Lower is better.

| Evaluation set | Pairs | Previous | Voice 3 |
| --- | ---: | ---: | ---: |
| Additional recordings | 21 | 7.6248 | 7.2398 |
| Earlier recordings | 17 | 7.0963 | 6.9229 |

These are development metrics from clips, not a speaker similarity score or a blind listening study. Related clips can share a source recording. The speech renderer preserves natural pitch and keeps a short silence buffer after “sir”.

See [third-party notices](../../THIRD_PARTY.md). Confirm distribution permissions for your intended use before publication.

