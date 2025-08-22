import asyncio
import wave
from pathlib import Path


def _nearest_mp3_bitrate_kbps(pcm_bps: int) -> int:
    candidates = [32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]
    kbps = max(32, min(320, round(pcm_bps / 1000)))
    return min(candidates, key=lambda x: abs(x - kbps))


async def convert_wav_to_mp3(wav_path: Path, mp3_path: Path) -> None:
    with wave.open(str(wav_path), "rb") as w:
        framerate = w.getframerate()
        channels = w.getnchannels()
        sampwidth = w.getsampwidth()
    pcm_bps = framerate * channels * sampwidth * 8
    target_kbps = _nearest_mp3_bitrate_kbps(pcm_bps)

    mp3_tmp = mp3_path.with_name(mp3_path.name + ".part")
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        str(wav_path),
        "-vn",
        "-map_metadata",
        "-1",
        "-ac",
        str(channels),
        "-ar",
        str(framerate),
        "-codec:a",
        "libmp3lame",
        "-b:a",
        f"{target_kbps}k",
        "-f",
        "mp3",
        str(mp3_tmp),
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg error: {stderr.decode('utf-8', 'ignore')}")
    mp3_tmp.rename(mp3_path)
