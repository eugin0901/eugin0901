#!/usr/bin/env python3
"""Generate AI assets for a reel: TTS narration (gpt-4o-mini-tts), word timings
(whisper-1), background images (gpt-image-2), then write src/data/<id>.json.

Usage: python3 scripts/generate.py scenes/day01.json [--force-tts] [--force-img] [--only s8]
Auth is injected by the environment's proxy; no API key is needed here.
"""
import json, os, re, subprocess, sys, base64, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.openai.com/v1"

IMAGES = {
    "desk": (
        "Minimal flat illustration, vertical 9:16. A quiet pre-dawn home desk: an open laptop "
        "with a soft glowing screen, a ceramic coffee mug, a small notebook. Through the window a thin "
        "warm-yellow crescent moon and a few tiny ivory stars. Deep midnight navy (#111D36) palette with "
        "dawn blue (#24334F) shapes, moonlight yellow (#F5D78A) accents, warm ivory highlights. "
        "Calm, warm, premium, generous empty space in the upper half. No people, no text, no logos, "
        "no gradients-heavy neon, no robots."
    ),
    "moon": (
        "Minimal flat illustration, vertical 9:16. Deep midnight navy (#111D36) night sky with lots of "
        "empty space. A thin warm moonlight-yellow (#F5D78A) crescent moon in the upper third and a few "
        "small ivory stars. At the bottom, a small gift box with a ribbon in dawn blue and moonlight yellow. "
        "Simple soft curves, calm and warm, premium. No text, no logos, no people."
    ),
}


def curl_json(args):
    out = subprocess.run(["curl", "-sS", "--fail-with-body", *args], capture_output=True)
    if out.returncode != 0:
        sys.exit(f"API error: {out.stdout.decode()[:500]} {out.stderr.decode()[:300]}")
    return out.stdout


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def tts(text, voice, instructions, path, tempo=1.0):
    body = json.dumps({"model": "gpt-4o-mini-tts", "voice": voice, "input": text,
                       "instructions": instructions, "response_format": "wav"})
    raw = curl_json([f"{API}/audio/speech", "-H", "Authorization: Bearer x",
                     "-H", "Content-Type: application/json", "-d", body])
    tmp = path + ".raw.wav"
    open(tmp, "wb").write(raw)
    # trim leading/trailing silence, normalise level, store as 48k mono wav
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,"
                    "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    f"atempo={tempo},loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", path], check=True)
    os.remove(tmp)


def whisper_words(path):
    raw = curl_json([f"{API}/audio/transcriptions", "-H", "Authorization: Bearer x",
                     "-F", f"file=@{path}", "-F", "model=whisper-1", "-F", "language=ko",
                     "-F", "response_format=verbose_json", "-F", "timestamp_granularities[]=word"])
    return json.loads(raw).get("words", [])


def chunk_text(text, max_chars=15):
    """Split display text into subtitle chunks: first at punctuation (clauses),
    then split long clauses into balanced word groups."""
    clauses = [c.strip() for c in re.split(r"(?<=[,.?!])\s+", text) if c.strip()]
    chunks = []
    for c in clauses:
        words = c.split()
        n = max(1, -(-len(c.replace(" ", "")) // max_chars))  # ceil
        if n == 1:
            chunks.append(c); continue
        target = len(c.replace(" ", "")) / n
        cur, acc = [], 0
        for w in words:
            cur.append(w); acc += len(w)
            if acc >= target * (len(chunks) + 1 - len(chunks)) and len(cur) < len(words) and acc >= target:
                chunks.append(" ".join(cur)); cur, acc = [], 0
        if cur:
            chunks.append(" ".join(cur))
    # merge short leftovers into the previous chunk
    merged = []
    for c in chunks:
        if merged and len(c.replace(" ", "")) <= 3 and len(merged[-1]) + len(c) <= 20:
            merged[-1] += " " + c
        else:
            merged.append(c)
    return merged


def align(chunks, words, total):
    """Map each chunk to [start,end] by character proportion over whisper word timings."""
    def strip(s):
        return re.sub(r"[^\w]", "", s)
    if not words:
        words = [{"word": "x", "start": 0.0, "end": total}]
    wl = [max(1, len(strip(w["word"]))) for w in words]
    wtot = sum(wl)
    cum, marks = 0, []  # (char_fraction_end, start, end)
    for w, l in zip(words, wl):
        marks.append((cum / wtot, (cum + l) / wtot, w["start"], w["end"]))
        cum += l

    def time_at(f):
        for a, b, s, e in marks:
            if f <= b + 1e-9:
                return s + (e - s) * ((f - a) / (b - a) if b > a else 0)
        return marks[-1][3]

    cl = [max(1, len(strip(c))) for c in chunks]
    ctot, cum, out = sum(cl), 0, []
    for c, l in zip(chunks, cl):
        s, e = time_at(cum / ctot), time_at((cum + l) / ctot)
        out.append({"text": c, "start": round(s, 3), "end": round(e, 3)})
        cum += l
    for i in range(len(out) - 1):  # close gaps so subtitles don't flicker
        out[i]["end"] = out[i + 1]["start"]
    out[-1]["end"] = round(total, 3)
    return out


def image(name, prompt, path):
    body = json.dumps({"model": "gpt-image-2", "prompt": prompt, "size": "1024x1536", "n": 1})
    raw = json.loads(curl_json([f"{API}/images/generations", "-H", "Authorization: Bearer x",
                                "-H", "Content-Type: application/json", "-d", body]))
    open(path, "wb").write(base64.b64decode(raw["data"][0]["b64_json"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--force-tts", action="store_true")
    ap.add_argument("--force-img", action="store_true")
    ap.add_argument("--only")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    rid = spec["id"]
    pub = os.path.join(ROOT, "public", rid)
    os.makedirs(f"{pub}/audio", exist_ok=True)
    os.makedirs(f"{pub}/img", exist_ok=True)
    os.makedirs(f"{pub}/footage", exist_ok=True)
    data_path = os.path.join(ROOT, "src", "data", f"{rid}.json")
    prev = json.load(open(data_path)) if os.path.exists(data_path) else {"scenes": []}
    prev_by_id = {s["id"]: s for s in prev["scenes"]}

    scenes = []
    for sc in spec["scenes"]:
        audio = f"{pub}/audio/{sc['id']}.wav"
        redo = a.force_tts and (not a.only or a.only == sc["id"])
        if redo or not os.path.exists(audio):
            print(f"[tts] {sc['id']}")
            tts(sc.get("tts", sc["narration"]), spec["voice"], spec["voiceInstructions"], audio, spec.get("tempo", 1.0))
            words = whisper_words(audio)
        else:
            words = prev_by_id.get(sc["id"], {}).get("words")
            if words is None:
                words = whisper_words(audio)
        d = duration(audio)
        subs = align(chunk_text(sc["narration"]), words, d)
        scenes.append({**sc, "audio": f"{rid}/audio/{sc['id']}.wav", "audioDuration": round(d, 3),
                       "words": words, "subtitles": subs})
        print(f"  {sc['id']}: {d:.2f}s, {len(subs)} subtitle chunks")

    for name, prompt in IMAGES.items():
        p = f"{pub}/img/{name}.png"
        if a.force_img or not os.path.exists(p):
            print(f"[img] {name}")
            image(name, prompt, p)

    os.makedirs(os.path.dirname(data_path), exist_ok=True)
    json.dump({"id": rid, "scenes": scenes}, open(data_path, "w"), ensure_ascii=False, indent=1)
    print("wrote", data_path, "total audio", round(sum(s["audioDuration"] for s in scenes), 2), "s")


if __name__ == "__main__":
    main()
