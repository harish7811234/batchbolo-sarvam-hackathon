import io, json, uuid, urllib.request, wave
MAX = 5 * 1024 * 1024
URL = "https://api.sarvam.ai/speech-to-text"

def duration(data):
    if not data or len(data) > MAX:
        raise ValueError("Upload a WAV under 5 MiB.")
    try:
        with wave.open(io.BytesIO(data), "rb") as w:
            count = w.getnframes()
            sec = count / w.getframerate()
            if len(w.readframes(count)) != count * w.getsampwidth() * w.getnchannels():
                raise ValueError("Incomplete WAV file.")
    except (wave.Error, EOFError, ZeroDivisionError) as exc:
        raise ValueError("Use an uncompressed PCM WAV file.") from exc
    if not 0 < sec <= 30:
        raise ValueError("Voice note must be 30 seconds or shorter.")
    return sec

def sarvam(data, key, language="gu-IN", opener=None):
    duration(data)
    boundary = uuid.uuid4().hex
    chunks = [f'--{boundary}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
              for n, v in {"model":"saaras:v4","language_code":language,"mode":"transcribe"}.items()]
    chunks += [f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="note.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode(),
               data, f'\r\n--{boundary}--\r\n'.encode()]
    req = urllib.request.Request(URL, b"".join(chunks), headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}", "api-subscription-key":key})
    with (opener or urllib.request.urlopen)(req, timeout=25) as resp:
        transcript = json.loads(resp.read(100000)).get("transcript")
    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("No transcript returned. Try a clearer clip.")
    return transcript.strip()

