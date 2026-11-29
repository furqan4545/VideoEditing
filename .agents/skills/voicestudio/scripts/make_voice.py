#!/usr/bin/env python3
"""Ali's standard voice workflow (approved 29 Nov 2026): every new generated audio goes through these steps.

  1. Generate N takes (default 4) with Fish Audio Drama 3 and Ali's clone profile 2e476f7b ("Ali (Fish Drama 3)"),
     VoiceStudio's default effect preset, long text kept in one chunk.
  2. Transcribe every take (VoiceStudio Whisper) and compare with the script with the tags removed:
     reject takes with missing / wrong words ("Ollie" for "Ali", a dropped first word) or a tag read aloud.
  3. Finish every passing take with studio_voice.sh (de-reverb + tight chain + -16 LUFS), the standard sound
     (reference: downloads/voices/ali-fish-drama3/STANDARD_take3_final_tight.wav).
  4. Write report.txt; then check the emotions with earshot `match` (see SKILL.md) and let Ali pick by ear.

Tags (Drama 3, free natural language, keep them SHORT): point tags at a spot `[pause]` `[laughs]` `[sighs]`
`[creepy, slow horror laugh]`; scoped tags around words `<whisper>..</whisper>` `<shouting>..</shouting>`; a short
style prefix for the line `[low, hushed storyteller voice, slow]`. Round brackets are SPOKEN. A long prefix made the
model replay the reference sentence first.

Usage: make_voice.py SCRIPT.txt OUT_DIR [--takes 4] [--profile 2e476f7b] [--no-finish]
"""
import argparse, difflib, functools, json, re, subprocess, sys, urllib.request
print = functools.partial(print, flush=True)
from pathlib import Path

API = "http://localhost:3900"
HERE = Path(__file__).resolve().parent


NUM = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
      "seventeen eighteen nineteen twenty".split()


def words(s):
    s = s.lower().replace("’", "'")
    s = re.sub(r"\b([ap])\.?\s?m\b\.?", r" \1m ", s)          # a.m. / 3am / 3 a.m. -> am
    out = []
    for w in re.findall(r"[a-z0-9']+", s):
        out += [NUM[int(p)] if p.isdigit() and int(p) <= 20 else p for p in re.findall(r"\d+|[a-z']+", w)]
    return out


def strip_tags(s):
    return re.sub(r"<[^>]*>|\[[^\]]*\]", " ", s)


def tag_words(s):
    return set(words(" ".join(a or b for a, b in re.findall(r"\[([^\]]*)\]|</?([^>]*)>", s))))


def curl(args):
    return subprocess.run(["curl", "-s", *args], capture_output=True, text=True, check=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--takes", type=int, default=4)
    ap.add_argument("--profile", default="2e476f7b")
    ap.add_argument("--engine", default="audiocpp-drama3")
    ap.add_argument("--no-finish", action="store_true")
    a = ap.parse_args()

    text = Path(a.script).read_text().strip()
    out = Path(a.out); (out / "takes").mkdir(parents=True, exist_ok=True); (out / "final").mkdir(exist_ok=True)
    health = json.loads(urllib.request.urlopen(f"{API}/health", timeout=5).read())
    print("VoiceStudio", health.get("version"), "| profile", a.profile, "| engine", a.engine)

    want = words(strip_tags(text))
    spoken_tag_risk = tag_words(text) - set(want)
    rows = []
    for i in range(1, a.takes + 1):
        wav = out / "takes" / f"take{i}.wav"
        code = curl(["-o", str(wav), "-w", "%{http_code}", f"{API}/generate", "-F", f"engine={a.engine}",
                     "-F", "language=English", "-F", f"profile_id={a.profile}", "-F", "max_chunk_chars=3000",
                     "--form-string", f"text={text}"])
        if code != "200":
            print(f"take{i}: HTTP {code}", wav.read_text(errors="ignore")[:300]); rows.append((i, False, "http " + code, "")); continue
        got = curl([f"{API}/v1/audio/transcriptions", "-F", f"file=@{wav}", "-F", "model=whisper-1",
                    "-F", "response_format=text"]).strip()
        g = words(got)
        sm = difflib.SequenceMatcher(None, want, g)
        diffs = [f"{' '.join(want[i1:i2]) or '-'} -> {' '.join(g[j1:j2]) or '-'}"
                 for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
        leaked = sorted(spoken_tag_risk & (set(g) - set(want)))
        ok = not diffs and not leaked
        note = "OK" if ok else "; ".join(diffs + [f"tag spoken: {w}" for w in leaked])
        print(f"take{i}: {'PASS' if ok else 'REJECT'}  {note}")
        rows.append((i, ok, note, got))
        if ok and not a.no_finish:
            subprocess.run([str(HERE / "studio_voice.sh"), str(wav), str(out / "final" / f"take{i}_studio.wav")], check=True)

    with open(out / "report.txt", "w") as f:
        f.write(f"script: {a.script}\nprofile {a.profile}, engine {a.engine}, {a.takes} takes\n\n")
        for i, ok, note, got in rows:
            f.write(f"take{i}: {'PASS' if ok else 'REJECT'} | {note}\n   heard: {got}\n")
        f.write("\nNext: earshot match each passing final for its emotions, then Ali picks by ear.\n")
    passed = [r[0] for r in rows if r[1]]
    print(f"\n{len(passed)} of {a.takes} takes passed: {passed}. Finals in {out/'final'}, report in {out/'report.txt'}")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
