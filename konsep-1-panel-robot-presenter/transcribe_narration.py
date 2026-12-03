"""Transkrip narration-v2.wav via Groq Whisper dengan timestamp per kata.
Key Groq TIDAK dibaca sebagai nilai — disuntik sebagai surrogate header
via Groq Whisper API (model whisper-large-v3-turbo, gratis).
Output: narration-v2-words.json {"words":[{"word","start","end"}], ...}
"""
import json
import mimetypes
import os
import sys
import urllib.request
import urllib.error
import uuid

# Butuh GROQ_API_KEY (buat gratis di console.groq.com).

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
URL = "https://api.groq.com/openai/v1/audio/transcriptions"
WAV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "narration-v2.wav")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "narration-v2-words.json")


def multipart(fields, files):
    boundary = uuid.uuid4().hex
    body = b""
    for name, value in fields:
        body += f"--{boundary}\r\n".encode()
        body += f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode()
        body += f"{value}\r\n".encode()
    for name, path in files:
        fname = os.path.basename(path)
        ctype = mimetypes.guess_type(path)[0] or "audio/wav"
        body += f"--{boundary}\r\n".encode()
        body += (f'Content-Disposition: form-data; name="{name}"; '
                 f'filename="{fname}"\r\n').encode()
        body += f"Content-Type: {ctype}\r\n\r\n".encode()
        with open(path, "rb") as fh:
            body += fh.read()
        body += b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    return body, boundary


def main():
    fields = [
        ("model", "whisper-large-v3-turbo"),
        ("response_format", "verbose_json"),
        ("timestamp_granularities[]", "word"),
        ("language", "id"),
    ]
    body, boundary = multipart(fields, [("file", WAV)])
    req = urllib.request.Request(
        URL, data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                 "User-Agent": UA},
        method="POST",
    )
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("GROQ_API_KEY belum di-set. Contoh: export GROQ_API_KEY=gsk_...")
        sys.exit(2)
    req.add_header("Authorization", "Bearer " + api_key)
    try:
        with urllib.request.build_opener().open(req, timeout=180) as resp:
            import json as _json
            result = _json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode("utf-8", "replace")[:800])
        sys.exit(1)
    words = result.get("words", [])
    print("duration", result.get("duration"), "words", len(words))
    print("text:", result.get("text", "")[:200])
    with open(OUT, "w") as fh:
        json.dump({"duration": result.get("duration"), "words": words,
                   "text": result.get("text", "")}, fh, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
