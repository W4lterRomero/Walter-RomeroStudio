"""Edita narraciones independientes con B-roll de grabaciones anteriores.

El plan vincula rangos completos de la voz con tomas visuales. Las pausas se
recortan por nivel real de audio (silenceremove) y el mismo EDL se aplica al
video para conservar sincronía. No se cortan palabras por marcas de Whisper.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for candidate in base.rglob(f"{name}.exe"):
        return str(candidate)
    raise FileNotFoundError(f"No se encontró {name}.exe")


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def media_duration(ffprobe: str, file: Path) -> float:
    s = subprocess.check_output([
        ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(file)
    ], text=True).strip()
    return float(s)


def absolute(root: Path, item: str) -> Path:
    p = Path(item)
    return p if p.is_absolute() else (root / p).resolve()


def filter_path(path: Path) -> str:
    return str(path).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def detect_silence(ffmpeg: str, audio: Path, duration: float, work: Path) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    model = absolute(ROOT, "brand/rnnoise_voz.rnnn")
    chain = (
        "aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,adeclick,"
        f"arnndn=m='{filter_path(model)}':mix=0.68,afftdn=nf=-26:tn=1,"
        "silencedetect=noise=-36dB:d=0.38"
    )
    p = subprocess.run([
        ffmpeg, "-hide_banner", "-loglevel", "info", "-i", str(audio),
        "-af", chain, "-f", "null", "NUL"
    ], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-3000:])
    text = p.stderr
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", text)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", text)]
    silences = []
    for i, start in enumerate(starts):
        end = ends[i] if i < len(ends) else duration
        if end - start >= 0.375:
            silences.append((max(0.0, start), min(duration, end)))
    # Match FFmpeg 9.1 stop_silence behavior observed in the rendered audio:
    # it retains about 280 ms before and 140 ms after each detected pause.
    removed = [(min(e, s + 0.28), max(s + 0.28, e - 0.14))
               for s, e in silences if e - s > 0.42]
    kept = []
    cursor = 0.0
    for start, end in removed:
        if start > cursor:
            kept.append((cursor, start))
        cursor = max(cursor, end)
    if cursor < duration:
        kept.append((cursor, duration))
    return removed, kept


def map_time_to_final(t: float, removed: list[tuple[float, float]]) -> float:
    gone = sum(max(0.0, min(t, b) - a) for a, b in removed if t > a)
    return max(0.0, t - gone)


def ass_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02}:{s:05.2f}"


def srt_time(t: float) -> str:
    ms = round(t * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def clean_word(raw: str) -> str:
    w = raw.strip()
    replacements = {
        "IKA": "IK", "IKA.": "IK.", "IKA,": "IK,", "overshot": "overshoot",
        "emotes": "emotes", "emotees": "emotes", "dobrazos": "dos brazos",
        "Superdijero.": "", "Superdijero": "", "frames": "cuadros",
    }
    for a, b in replacements.items():
        if w.lower() == a.lower():
            return b
    return w


def make_subtitles(trans: dict, segments: list[dict], pre_starts: list[float], removed: list[tuple[float, float]], srt_path: Path) -> list[dict]:
    words = []
    for idx, seg in enumerate(segments):
        a, b = seg["audio"]
        for part in trans.get("segmentos", []):
            for w in part.get("words", []):
                mid = (float(w["start"]) + float(w["end"])) / 2
                if a <= mid <= b:
                    start = pre_starts[idx] + float(w["start"]) - a
                    end = pre_starts[idx] + float(w["end"]) - a
                    words.append({"start": map_time_to_final(start, removed),
                                  "end": map_time_to_final(end, removed),
                                  "text": clean_word(w["w"])})
    words = [w for w in sorted(words, key=lambda x: x["start"]) if w["text"]]
    groups = []
    current = []
    for word in words:
        current.append(word)
        text = word["text"]
        sentence_end = bool(re.search(r"[.!?…]$", text))
        if len(current) >= 6 or sentence_end:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    blocks = []
    for g in groups:
        start, end = g[0]["start"], g[-1]["end"]
        if end - start < 0.35:
            end = start + 0.35
        text = " ".join(w["text"] for w in g)
        text = re.sub(r"\s+([,.;:!?])", r"\1", text)
        blocks.append((start, end, text))
    with srt_path.open("w", encoding="utf-8-sig", newline="\n") as f:
        for i, (a, b, text) in enumerate(blocks, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{text}\n\n")
    return [{"start": a, "end": b, "text": text} for a, b, text in blocks]


def make_ass(blocks: list[dict], segments: list[dict], pre_starts: list[float], removed: list[tuple[float, float]], out: Path) -> None:
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Subs,Segoe UI,48,&H00FCFAF8,&H00FFE500,&H00120A0B,&HCC120A0B,1,0,0,0,100,100,0,0,3,1,0,2,90,90,88,1
Style: Card,Arial,54,&H004AB5E5,&H00FFE500,&H00120A0B,&HCC120A0B,1,0,0,0,100,100,1,0,3,1,0,8,70,70,76,1
Style: Tag,Segoe UI,43,&H00FCFAF8,&H00FFE500,&H00120A0B,&HCC120A0B,1,0,0,0,100,100,1,0,3,1,0,7,52,52,200,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    # Burn captions only for the opening hook; the full corrected SRT is a separate deliverable.
    for b in blocks:
        if b["start"] < 12.0:
            events.append((b["start"], min(12.0, b["end"]), "Subs", b["text"]))

    def src_to_final(source_time: float) -> float | None:
        for i, seg in enumerate(segments):
            a, b = seg["audio"]
            if a <= source_time <= b:
                pre = pre_starts[i] + source_time - a
                return map_time_to_final(pre, removed)
        return None

    cards = [
        (66.41, "PUNTO 1  ·  CINEMÁTICA INVERSA"),
        (196.25, "PUNTO 2  ·  CURVAS DE MOVIMIENTO"),
        (279.80, "SUAVE"), (297.34, "CARICATURA"),
        (326.30, "ELÁSTICO"), (350.59, "PESADO"),
        (363.55, "STOP-MOTION"),
    ]
    for source, text in cards:
        t = src_to_final(source)
        if t is not None:
            events.append((t, t + (3.0 if text.startswith("PUNTO") else 1.7), "Card", text))
    for a, b, style, text in events:
        text = text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")
        yield_line = f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{style},,0,0,0,,{text}"
        header += yield_line + "\n"
    out.write_text(header, encoding="utf-8-sig")


def main() -> None:
    plan_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "grabaciones/nuevas/Video8_edicion.json"
    if not plan_path.is_absolute():
        plan_path = ROOT / plan_path
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    ffmpeg, ffprobe = find_bin("ffmpeg"), find_bin("ffprobe")
    audio = absolute(ROOT, plan["audio"])
    outdir = Path(plan["salida"])
    outdir.mkdir(parents=True, exist_ok=True)
    segments = plan["segments"]
    pre_starts, acc = [], 0.0
    for seg in segments:
        pre_starts.append(acc)
        acc += seg["audio"][1] - seg["audio"][0]

    if True:
        work = ROOT / "videos_finales" / "_video8_work"
        work.mkdir(parents=True, exist_ok=True)
        # Concatenate only complete narration takes; leave 150 ms around each cut.
        fcs = []
        labels = []
        for i, seg in enumerate(segments):
            a, b = seg["audio"]
            dur = b - a
            fade = min(0.025, dur / 4)
            fcs.append(
                f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,"
                f"afade=t=in:st=0:d={fade:.3f},afade=t=out:st={max(0.0,dur-fade):.3f}:d={fade:.3f}[a{i}]"
            )
            labels.append(f"[a{i}]")
        fcs.append(f"{''.join(labels)}concat=n={len(labels)}:v=0:a=1[voice]")
        audio_pre = work / "voice_pre.wav"
        if not audio_pre.exists():
            run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio),
                 "-filter_complex", ";".join(fcs), "-map", "[voice]", "-ar", "48000", "-ac", "1",
                 "-c:a", "pcm_s16le", str(audio_pre)])
        pre_duration = media_duration(ffprobe, audio_pre)

        # Build a 1080p30 screen-capture timeline using the best earlier Emote Studio footage.
        video_parts = []
        for i, seg in enumerate(segments):
            source = absolute(ROOT, seg["video"])
            vstart = float(seg["video_start"])
            duration = float(seg["audio"][1] - seg["audio"][0])
            part = work / f"video_{i:03d}.mp4"
            vf = (
                "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,"
                "crop=1920:1080,fps=30,setsar=1,eq=contrast=1.04:saturation=1.06,"
                "unsharp=3:3:0.25:3:3:0.0"
            )
            if not part.exists() or part.stat().st_size < 1000:
                run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{vstart:.3f}",
                     "-i", str(source), "-t", f"{duration:.3f}", "-an", "-vf", vf,
                     "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
                     "-r", "30", "-video_track_timescale", "90000", str(part)])
            video_parts.append(part)
        concat = work / "video_parts.txt"
        concat.write_text("\n".join(f"file '{p.as_posix()}'" for p in video_parts), encoding="utf-8")
        video_pre = work / "video_pre.mp4"
        if not video_pre.exists():
            run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                 "-i", str(concat), "-c", "copy", str(video_pre)])

        removed, kept = detect_silence(ffmpeg, audio_pre, pre_duration, work)
        audio_clean = work / "voice_clean.wav"
        rnnoise = absolute(ROOT, "brand/rnnoise_voz.rnnn")
        chain = (
            "aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,adeclick,"
            f"arnndn=m='{filter_path(rnnoise)}':mix=0.68,afftdn=nf=-26:tn=1,"
            "silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14,"
            "equalizer=f=150:t=q:w=1.1:g=2.4,equalizer=f=3400:t=q:w=1.3:g=2.6,"
            "equalizer=f=7500:t=q:w=1.6:g=-1.8,speechnorm=e=6:r=0.0001:l=1,"
            "acompressor=threshold=-16dB:ratio=3.0:attack=8:release=100:makeup=2,"
            "loudnorm=I=-15:TP=-1.2:LRA=9"
        )
        if not audio_clean.exists():
            run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio_pre),
                 "-af", chain, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(audio_clean)])

        # Cut the visual timeline using the same waveform EDL as silenceremove.
        video_clean = work / "video_clean.mp4"
        split = f"[0:v]fps=30,split={len(kept)}" + "".join(f"[v{i}]" for i in range(len(kept)))
        trim_filters = [split]
        inputs = []
        for i, (start, end) in enumerate(kept):
            trim_filters.append(f"[v{i}]trim=start={start:.5f}:end={end:.5f},setpts=PTS-STARTPTS[t{i}]")
            inputs.append(f"[t{i}]")
        trim_filters.append(f"{''.join(inputs)}concat=n={len(inputs)}:v=1:a=0[vout]")
        run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(video_pre),
             "-filter_complex", ";".join(trim_filters), "-map", "[vout]", "-an",
             "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
             "-r", "30", str(video_clean)])

        srt_path = outdir / "07_subtitulos.srt"
        trans = json.loads(Path(str(audio.with_suffix("")) + ".transcripcion.json").read_text(encoding="utf-8"))
        blocks = make_subtitles(trans, segments, pre_starts, removed, srt_path)
        ass_path = work / "graphics.ass"
        make_ass(blocks, segments, pre_starts, removed, ass_path)

        final_dur = media_duration(ffprobe, audio_clean)
        video_dur = media_duration(ffprobe, video_clean)
        ratio = final_dur / video_dur if video_dur else 1.0
        video_aligned = video_clean
        if abs(ratio - 1.0) > 0.005:
            video_aligned = work / "video_aligned.mp4"
            run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(video_clean),
                 "-vf", f"setpts=PTS*{ratio:.9f},fps=30", "-an", "-t", f"{final_dur:.3f}",
                 "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
                 "-r", "30", str(video_aligned)])
        video_dur = media_duration(ffprobe, video_aligned)
        bgm = absolute(ROOT, "brand/bgm_energetico.mp3")
        out_video = outdir / "07_video_pro.mp4"
        fc = (
            f"[2:a]atrim=0:{final_dur:.3f},asetpts=PTS-STARTPTS,aresample=48000,"
            "volume=-24dB,afade=t=in:st=0:d=1.0,"
            f"afade=t=out:st={max(0.0,final_dur-2.5):.3f}:d=2.5[bgm];"
            "[1:a][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            "alimiter=limit=0.92[aout]"
        )
        ass_escaped = str(ass_path).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(video_aligned),
             "-i", str(audio_clean), "-stream_loop", "-1", "-i", str(bgm),
             "-filter_complex", fc, "-vf", f"ass='{ass_escaped}'", "-map", "0:v", "-map", "[aout]",
             "-t", f"{min(final_dur, video_dur):.3f}", "-c:v", "libx264", "-preset", "fast",
             "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k",
             "-ar", "48000", "-movflags", "+faststart", str(out_video)])
        report = {
            "title": plan["titulo"], "video": str(out_video), "srt": str(srt_path),
            "source_audio_seconds": round(media_duration(ffprobe, audio), 2),
            "retake_edited_seconds": round(pre_duration, 2), "final_audio_seconds": round(final_dur, 2),
            "video_seconds": round(video_dur, 2), "video_sync_adjustment": round(ratio, 5),
            "silence_intervals_removed": len(removed),
            "silence_seconds_removed": round(sum(b-a for a, b in removed), 2),
            "source_broll_clips": len(segments)
        }
        (outdir / "07_edicion_resumen.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
