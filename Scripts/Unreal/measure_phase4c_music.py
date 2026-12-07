"""Measure the Suno delivery and prepare its PCM WAVs for Unreal import."""
import csv
import hashlib
import json
from pathlib import Path
import re
import statistics
import subprocess
import wave


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ArtSource/Audio/Music/Suno"
OUTPUT = ROOT / "Saved/Phase4C"
IMPORT = OUTPUT / "Import"
PREVIEW_SECONDS = 7.0
MIN_SILENCE_SECONDS = 0.2
SILENCE_DBFS = -50


def run(*args):
    return subprocess.run(
        args, check=True, capture_output=True, text=True, encoding="utf-8"
    )


def pcm_evidence(path):
    digest = hashlib.sha256()
    pcm_bytes = 0
    with wave.open(str(path), "rb") as recording:
        channels, width, rate, frames = recording.getparams()[:4]
        while block := recording.readframes(rate):
            digest.update(block)
            pcm_bytes += len(block)
    if pcm_bytes != channels * width * frames:
        raise ValueError(f"Truncated PCM payload: {path}")
    with path.open("rb") as stream:
        file_sha = hashlib.file_digest(stream, "sha256").hexdigest()
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": file_sha,
        "pcm_sha256": digest.hexdigest(),
        "duration_seconds": frames / rate,
        "frames": frames,
        "sample_rate_hz": rate,
        "channels": channels,
        "bits_per_sample": width * 8,
    }


def audit(path):
    recording = pcm_evidence(path)
    probe = json.loads(run(
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)
    ).stdout)
    stream, = probe["streams"]
    expected = (2, 16, 48000)
    if (
        (recording["channels"], recording["bits_per_sample"], recording["sample_rate_hz"]) != expected
        or stream["codec_name"] != "pcm_s16le"
        or float(stream["duration"]) != recording["duration_seconds"]
    ):
        raise ValueError(f"Expected 48 kHz stereo PCM16 WAV with consistent duration: {path}")
    tags = probe["format"].get("tags", {})
    analysis = run(
        "ffmpeg", "-nostdin", "-hide_banner", "-xerror", "-i", str(path), "-af",
        "astats=measure_perchannel=none:measure_overall=Peak_level+Number_of_samples,"
        f"ebur128=peak=true,silencedetect=n={SILENCE_DBFS}dB:d={MIN_SILENCE_SECONDS}",
        "-f", "null", "-"
    ).stderr
    if int(re.search(r"Number of samples: (\d+)", analysis)[1]) != recording["frames"]:
        raise ValueError(f"Decoded frame count differs from WAV header: {path}")
    summary = analysis.rsplit("Summary:", 1)[1]
    peak_dbfs = float(re.search(r"Peak level dB: ([-.\d]+)", analysis)[1])
    true_peak_dbtp = float(re.search(r"Peak:\s+([-.\d]+) dBFS", summary)[1])
    if peak_dbfs >= -0.001 or true_peak_dbtp > -1.0:
        raise ValueError(f"Expected full-scale headroom and no samples at the PCM rails: {path}")
    starts = re.findall(r"silence_start: ([.\d]+)", analysis)
    ends = re.findall(r"silence_end: ([.\d]+) \| silence_duration: ([.\d]+)", analysis)
    silences = [
        {"start_seconds": float(start), "end_seconds": float(end), "duration_seconds": float(duration)}
        for start, (end, duration) in zip(starts, ends, strict=True)
    ]
    recording.update(
        codec=stream["codec_name"],
        tags=tags,
        peak_dbfs=peak_dbfs,
        true_peak_dbtp=true_peak_dbtp,
        integrated_lufs=float(re.search(r"I:\s+([-.\d]+) LUFS", summary)[1]),
        lra_lu=float(re.search(r"LRA:\s+([-.\d]+) LU", summary)[1]),
        full_scale_samples=0,
        silences=silences,
        full_decode_valid=True,
    )
    moments = {
        round(float(timestamp) * 10): float(loudness)
        for timestamp, loudness in re.findall(r"\bt:\s*([.\d]+)\s+TARGET:.*? M:\s*([-.\d]+)", analysis)
    }
    return recording, moments


def choose_preview(recording, moments):
    candidates = []
    for start in range(8, min(48, int(recording["duration_seconds"] / 2) - 7) + 1):
        end = start + PREVIEW_SECONDS
        if any(s["start_seconds"] < end and s["end_seconds"] > start for s in recording["silences"]):
            continue
        levels = sorted(moments[step] for step in range(start * 10 + 4, int(end * 10) + 1))
        middle = statistics.median(levels)
        lower = levels[len(levels) // 10]
        upper = levels[-1 - len(levels) // 10]
        if lower < -29:
            continue
        score = abs(middle - recording["integrated_lufs"]) + 0.5 * max(0, -22 - lower)
        candidates.append((score, start, middle, lower, upper))
    _, start, middle, lower, upper = min(candidates)
    return float(start), {
        "momentary_median_lufs": round(middle, 2),
        "momentary_p10_lufs": lower,
        "momentary_p90_lufs": upper,
        "detected_silence_seconds": 0.0,
    }


def main():
    ids = [f"RS{index:03}" for index in range(1, 13)]
    sources = sorted(SOURCE.glob("*.wav"))
    if [path.stem.split(" — ", 1)[0] for path in sources] != ids:
        raise ValueError("Expected one Suno WAV for each RS001 through RS012")
    IMPORT.mkdir(parents=True, exist_ok=True)
    tracks = []
    for identity, path in zip(ids, sources, strict=True):
        source, moments = audit(path)
        start, preview = choose_preview(source, moments)
        destination = IMPORT / f"SW_{identity}_Suno.wav"
        run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-y", "-i", str(path),
            "-map", "0:a:0", "-map_metadata", "0", "-c:a", "copy", str(destination))
        imported, _ = audit(destination)
        if (
            source["pcm_sha256"] != imported["pcm_sha256"]
            or source["sha256"] != pcm_evidence(path)["sha256"]
            or source["tags"].get("comment") != imported["tags"].get("comment")
        ):
            raise ValueError(f"PCM, original file, or provenance changed for {identity}")
        tags = source["tags"]
        provenance = re.search(r"made with suno; created=([^;]+); id=([\w-]+)", tags.get("comment", ""))
        suno_id = provenance[2] if provenance else None
        tracks.append({
            "record_id": identity,
            "title": path.stem.split(" — ", 1)[1],
            "embedded_title": tags.get("title"),
            "source_url": tags.get("url"),
            "inferred_source_url": f"https://suno.com/song/{suno_id}" if suno_id else None,
            "inferred_source_url_verified": False,
            "created_at_utc": provenance[1] if provenance else None,
            "suno_id": suno_id,
            "source": source,
            "import": imported,
            "gain_db": 0.0,
            "preview_start": start,
            "preview_duration": PREVIEW_SECONDS,
            "preview": preview,
        })
        print(identity, source["duration_seconds"], source["integrated_lufs"], start, preview, flush=True)

    report = {
        "ffmpeg_version": run("ffmpeg", "-version").stdout.splitlines()[0],
        "silence_threshold_dbfs": SILENCE_DBFS,
        "minimum_silence_seconds": MIN_SILENCE_SECONDS,
        "import_processing": "FFmpeg WAV rewrap with identical PCM samples and 0 dB gain",
        "provenance_method": (
            "Titles come from filenames. Suno creation times and IDs come from embedded WAV comments."
            " The UUID-derived URLs are unverified. The source folder contains the twelve WAVs only."
        ),
        "preview_method": (
            "Seven seconds on whole-second boundaries from 8 s to the earlier of 48 s and the first half of the track."
            " Rank by distance of the window median 400 ms momentary LUFS to track integrated LUFS, with a"
            " soft penalty for p10 below -22 LUFS. Reject p10 below -29 LUFS and any detected silence."
            " Audio signal analysis only."
        ),
        "tracks": tracks,
    }
    (OUTPUT / "music-audit.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    rows = []
    for track in tracks:
        row = {key: value for key, value in track.items() if key not in ("source", "import", "preview")}
        row.update(track["preview"])
        for kind in ("source", "import"):
            row.update({f"{kind}_{key}": json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value
                        for key, value in track[kind].items()})
        rows.append(row)
    with (OUTPUT / "music-audit.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
