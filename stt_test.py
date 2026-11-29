import wave, json
from vosk import Model, KaldiRecognizer
wf = wave.open("test_ru.wav", "rb")
rec = KaldiRecognizer(Model("vosk-ru"), wf.getframerate())
while True:
    data = wf.readframes(4000)
    if not data:
        break
    rec.AcceptWaveform(data)
print("Heard:", json.loads(rec.FinalResult())["text"])
