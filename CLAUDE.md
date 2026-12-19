# kidbot

Offline talking robot for kids, running on a Raspberry Pi. A kid presses a button, the bot says
which topics it knows, the kid says a topic, and the bot tells an interesting story about it.

## Hard requirements (from the owner)
- No API calls. No cloud services. Everything runs locally on the Pi.
- No local chat LLM: too slow on the Pi.
- No keyword/regex matching of what the kid says. Match by meaning (embeddings).
- Content is full short stories (about 1 minute spoken), not one-line facts.
- Language is Russian.
- Every fact must be accurate. Check facts against a real source before they go in the library.

## Design
1. Button press (GPIO 17).
2. Text-to-speech says the available topics and asks the kid to choose (Piper, offline).
3. Mic records, Vosk (`vosk-ru`, small model) turns speech into text.
4. Embedding model (fastembed, `paraphrase-multilingual-MiniLM-L12-v2`) matches the text to a topic
   by meaning. Match on title + short description, not on the story (model reads about 128 tokens).
5. Bot speaks the story. If the best score is low (cutoff about 0.45) or the top two scores are close,
   say it doesn't know or ask which one the kid meant.

Test results on the laptop: right topic won every clear question (0.59-0.72), "football" scored 0.11.

## Hardware (Raspberry Pi)
- Hostname `kidbot`, user `kidbot`, IP was `192.168.50.78` (can change; check the router).
- 3.7 GB RAM, Python 3.13.5, project at `~/kidbot`, virtualenv shown as `(venv)`.
- **The Pi has no git and `~/kidbot` there is not a repo.** Copy files from the laptop with
  `scp file kidbot@192.168.50.78:~/kidbot/` (run from `C:\Users\USER\Documents\kidbot`).
- Button: one leg on physical pin 9 (GND), other on physical pin 11 = GPIO 17.
  Verified working with `button_test.py`.
- Mic: USB sound card named "USB PnP Sound Device" (ALSA id `Device`).
- Speaker: USB device "UACDemoV1.0" (ALSA id `UACDemoV10`). Verified: owner heard the test voice via
  `aplay -D plughw:CARD=UACDemoV10,DEV=0 /usr/share/sounds/alsa/Front_Center.wav`.
  Other outputs: headphone jack (card `Headphones`), two HDMI outputs.
- **ALSA card numbers change between boots** (the mic was card 3, later card 3 was HDMI).
  Always use card names in code, e.g. `plughw:CARD=Device,DEV=0`, never `plughw:3,0`.
- Recording format that works with Vosk: `arecord -D <dev> -f S16_LE -r 16000 -c 1`.
- Measured: a recording at 16 kHz mono 16-bit with peak ~8950 is recognized fine.

## Text-to-speech findings
- Piper 1.8.0 is installed in the Pi's venv and fast. Russian voices: ru_RU-irina/denis/dmitri/ruslan-medium
  (all downloaded into `~/kidbot`). Owner dislikes irina (low, hollow). Others not yet confirmed heard.
  Generate and play: `python -m piper -m ru_RU-<voice>-medium -f /tmp/x.wav -- 'text'` then
  `aplay -D plughw:CARD=UACDemoV10,DEV=0 /tmp/x.wav`.
- `vosk-tts` (model vosk-model-tts-ru-0.9-multi, 747 MB, cached in `~/.cache/vosk`) is a different thing from
  the `vosk-ru` speech-recognition model. It works but is slow on this Pi: real-time factor 3.09
  (37 s to generate 12 s of audio, plus model load time per run, single core at ~90%).
  Too slow for live speech, which does not matter if audio is pre-generated (see below).
- **Design decision: pre-generate all speech.** The bot only says text we write in advance (stories and
  fixed phrases), so render every sentence to a `.wav` once, ahead of time, and just play files on the Pi.
  Generation speed is irrelevant; voice quality is what matters. Audio can be generated on the laptop
  and copied with `scp`.
- Disk: 29 GB card, 17 GB free (checked).

## Laptop vs Pi
- Laptop (Windows): `.venv`, runs `embed_test.py`. Pi is for hardware (button, mic, speaker).
- Pi shutdown: `sudo shutdown -h now`, wait about 30 s, then unplug. Red LED stays on while powered.

## Files
- `stt_test.py`: Vosk speech-to-text on a wav file.
- `embed_test.py`: topic matching test with sample story passages.
- `button_test.py`: GPIO button test (needs `gpiozero` and `lgpio` on the Pi).
- `llm_test.py`: old experiment with a local LLM via Ollama. Abandoned, kept for reference.

## Working with the owner
- Explain what every command does and where to run it (laptop PowerShell or Pi terminal).
- Do not give commands that assume things not checked (git, installed packages, card numbers).
