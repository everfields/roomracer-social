"""grid: one buyer's question, answered by the page's own ranked list run as a timing tower.

The first second is the question, over five start lights. Lights out: the page's list forms as a grid, in the page's own
order, with the page's own prices, drops and specs. Then the buyer's rules run as sessions ("Works on PS5", "Under $500"):
each part that fails is knocked OUT with its reason, the rest close up and take new places. The last part standing is P1,
shown as a card with the numbers that page shows that day, and the video ends on that page's path. Everything is drawn
by code in the site's own look (scene.html, a headless Chrome frame by frame, like `answer`); the voice is Kokoro's stock
voice. No GPU, no LLM, no image from outside, no brand photo or logo: names are written. Nothing is AI-generated imagery.

post["prompts"]: {"spec": {...}, "voice": "af_heart", "speed": 1.05}. spec =
  tag      short label top right ("Wheel bases · Nov 30")
  tone     optional session colour (hex), default the brand accent
  fine     the fine print on the end card
  hook     {kicker?, title, say}                      the buyer's question; title <= 80 characters
  rows     [{id, brand?, name, value, note?, noteTone?, tone?}]   3 to 12 rows, in the page's order; value is what the
           page shows ("$450"), note one short fact from it ("8 Nm", "▼ $80", "84")
  grid     {label, sub?, say}                          the first session: how the page ranks them
  rounds   [{label, sub?, say, out: [{id, why}], order?: [ids], outro?}]   each rule; `why` <= 14 characters;
           `order` re-ranks the survivors (all of them) when the rule changes what ranks first
  winner   {id, price, say, facts?: [{k, v, tone?}], line?, badge?, keep?}   must be P1 after the last round; price must
           be its row's value; keep = how many places stay on the podium (1-3)
  end      {title, sub?, site, cta?, say}              site = the page's path that has the list
  field    optional label for the field chart (default "The field · N"): every row's value as a bar, in the page's order,
           large under the start lights, at the foot during the race and large again under the end card
tone: green | yellow | purple | red. Every number must be the one roomracer.com shows on the linked page that day:
prices are our estimates of typical US prices, never a store's.
"""

import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAD = 0.35    # breath after each line
TAIL = 1.4    # the end card stays a moment after its line
TONES = {"green", "yellow", "purple", "red", None}


def check(spec: dict) -> None:
    """Refuses a spec the scene would draw wrong: the story of the knockouts must add up to the winner."""
    def need(ok, why):
        if not ok:
            raise ValueError(f"grid spec: {why}")
    for k in ("hook", "rows", "grid", "rounds", "winner", "end"):
        need(k in spec, f"missing {k}")
    need(spec["hook"].get("title") and spec["hook"].get("say"), "the hook needs a title and a say")
    need(len(spec["hook"]["title"]) <= 80, "the hook title is over 80 characters")
    rows = spec["rows"]
    need(3 <= len(rows) <= 12, "3 to 12 rows")
    ids = [r["id"] for r in rows]
    need(len(set(ids)) == len(ids), "row ids repeat")
    for r in rows:
        need(r.get("name") and r.get("value"), f"row {r.get('id')} needs a name and a value")
        need(r.get("tone") in TONES and r.get("noteTone") in TONES, f"row {r['id']}: unknown tone")
    need(spec["grid"].get("label") and spec["grid"].get("say"), "the grid needs a label and a say")
    need(len(spec["rounds"]) >= 1, "at least one round: a rule the buyer cares about")
    alive = list(ids)
    for i, rd in enumerate(spec["rounds"]):
        need(rd.get("label") and rd.get("say"), f"round {i + 1} needs a label and a say")
        out = [k["id"] for k in rd.get("out", [])]
        need(out, f"round {i + 1} knocks nothing out")
        for k in rd["out"]:
            need(k["id"] in alive, f"round {i + 1}: {k['id']} is not on the grid any more")
            need(0 < len(k.get("why", "")) <= 14, f"round {i + 1}: {k['id']} needs a why of 1-14 characters")
        alive = [x for x in alive if x not in out]
        need(alive, f"round {i + 1} knocks everyone out")
        if rd.get("order"):
            need(sorted(rd["order"]) == sorted(alive), f"round {i + 1}: order must list exactly the survivors")
            alive = list(rd["order"])
    w = spec["winner"]
    need(w.get("id") == alive[0], f"the winner must be P1 after the last round ({alive[0]}), not {w.get('id')}")
    row = next(r for r in rows if r["id"] == w["id"])
    need(w.get("price") == row["value"], "the winner's price must be its row's value, as the page shows it")
    need(w.get("say"), "the winner needs a say")
    need(1 <= int(w.get("keep", 3)) <= 3, "keep is 1 to 3")
    for f in w.get("facts", []):
        need(f.get("tone") in TONES, "a winner fact has an unknown tone")
    need(spec["end"].get("site") and spec["end"].get("say") and spec["end"].get("title"), "the end needs a title, a site and a say")


def timeline(spec: dict, say) -> list[tuple[str | None, float]]:
    """Places every line and every knockout in time. `say(text)` returns the line's seconds. Returns (text or None for a
    hold, seconds of timeline) in order, for the voice track, and writes the times into the spec."""
    track: list[tuple[str | None, float]] = []
    t = 0.0

    def line(text: str, minimum: float = 0.0) -> float:
        secs = say(text) + PAD
        took = max(secs, minimum)
        track.append((text, secs))
        if took > secs:
            track.append((None, took - secs))
        return took

    def hold(secs: float) -> float:
        if secs > 0:
            track.append((None, secs))
        return max(0.0, secs)

    h = spec["hook"]
    h["start"] = t
    t += line(h["say"], 1.8)
    g = spec["grid"]
    g["start"] = g["at"] = t
    t += line(g["say"], 0.12 * len(spec["rows"]) + 0.8)
    for rd in spec["rounds"]:
        rd["start"] = t
        secs = say(rd["say"]) + PAD
        track.append((rd["say"], secs))
        n = len(rd["out"])
        step = min(0.3, 1.6 / max(1, n))
        for i, k in enumerate(rd["out"]):
            k["at"] = t + 0.5 + i * step
        settle = max(rd["out"][-1]["at"] + 0.7, t + secs)
        rd["settleAt"] = settle
        t += secs + hold(settle + 0.6 - (t + secs))
        if rd.get("outro"):
            t += line(rd["outro"])
    w = spec["winner"]
    w["start"] = t
    t += line(w["say"], 2.6)
    e = spec["end"]
    e["start"] = t
    t += line(e["say"]) + hold(TAIL)
    spec["total"] = t
    return track


def make(post, out_dir, kit):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    p = post["prompts"]
    spec = json.loads(json.dumps(p["spec"]))
    check(spec)
    wavs: dict[str, tuple[Path, float]] = {}

    def say(text: str) -> float:
        if text not in wavs:
            wavs[text] = kit.voice(text, out_dir / f"say{len(wavs):02d}.wav", voice=p.get("voice", "af_heart"),
                                   speed=float(p.get("speed", 1.05)))
        return wavs[text][1]

    track = timeline(spec, say)
    total = spec["total"]

    # the voice track: each line at its place in the timeline
    parts = []
    for i, (text, secs) in enumerate(track):
        seg = out_dir / f"seg{i:02d}.wav"
        if text is None:
            kit.run("-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{secs:.3f}", "-c:a", "pcm_s16le", str(seg))
        else:
            kit.run("-i", str(wavs[text][0]), "-af", f"apad=whole_dur={secs:.3f}", "-t", f"{secs:.3f}", "-ar", "24000", "-ac", "1",
                    "-c:a", "pcm_s16le", str(seg))
        parts.append(seg)
    lst = out_dir / "voice.txt"
    lst.write_text("".join(f"file '{x.resolve().as_posix()}'\n" for x in parts), encoding="utf-8")
    voice = out_dir / "voice.wav"
    kit.run("-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(voice))

    (out_dir / "spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    font = next((kit.folder / "tools" / "inter").rglob("InterVariable.ttf"))
    frames = out_dir / "frames"
    cmd = ["node", str(HERE / "frames.mjs"), "--spec", str(out_dir / "spec.json"), "--font", str(font), "--out", str(frames)]
    if os.environ.get("CHROME"):
        cmd += ["--chrome", os.environ["CHROME"]]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=max(1800, int(total * 30 * 0.4)))
    if r.returncode != 0:
        raise RuntimeError(f"frames failed: {r.stderr[-600:]}")
    video = out_dir / "video.mp4"
    kit.run("-framerate", "30", "-i", str(frames / "f%05d.jpg"), "-t", f"{total:.3f}", "-vf", "format=yuv420p", "-c:v", "libx264",
            "-preset", "medium", "-crf", "18", "-an", str(video))
    bed = kit.bed(total, out_dir / "bed.wav", root_hz=110.0, volume=0.035)
    final = kit.finish(video, out_dir / "final.mp4", voice=voice, bed=bed)
    return {"file": final, "ai": {"generated": False}}
