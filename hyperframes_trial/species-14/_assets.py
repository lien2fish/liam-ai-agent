import subprocess
from pathlib import Path

here = Path(__file__).parent
raw, out = here / "raw", here / "assets"
out.mkdir(exist_ok=True)

PHOTOS = {
    "fillet": "SalmonFillet.jpg",
    "steaks": "Raw_salmon_fillets.jpg",
    "krill": "Euphausia_superba.jpg",
    "flamingo": "flamingo_us.jpg",
}
for key, name in PHOTOS.items():
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(raw / name),
            "-vf",
            "scale='min(1800,iw)':-2",
            "-q:v",
            "3",
            str(out / f"{key}.jpg"),
        ],
        check=True,
    )

VIDEOS = {
    "vwild": (
        "Sockeye_salmon_(Oncorhynchus_nerka)_in_Alaska.ogv",
        13,
        10,
        "crop=iw:ih*0.86:0:0,",
    ),
    "vfarm": (
        "Salmon_hatchery_pilot_project_(55144730137).webm",
        15,
        10,
        "eq=saturation=0.2:gamma=1.8:contrast=1.15:brightness=0.04,",
    ),
}
for key, (name, ss, t, fx) in VIDEOS.items():
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            str(ss),
            "-t",
            str(t),
            "-i",
            str(raw / name),
            "-vf",
            f"{fx}scale=820:616:force_original_aspect_ratio=increase,crop=820:616,fps=24,format=yuv420p",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-crf",
            "18",
            "-movflags",
            "+faststart",
            str(out / f"{key}.mp4"),
        ],
        check=True,
    )
print(sorted(p.name for p in out.iterdir()))
