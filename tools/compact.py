"""Run python tools/compact.py from a V1C clone with FFmpeg on PATH.
Creates a staging folder outside the clone. Never overwrites source videos.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description="V1C 웹 영상 사본 만들기")
parser.add_argument("--out", type=Path, default=root.parent / "V1C-web-copies")
parser.add_argument("--limit", type=int, help="처음 몇 개만 시험 변환")
args = parser.parse_args()
out = args.out.resolve()
if root == out or root in out.parents:
    parser.error("저장소 밖의 출력 폴더를 지정하세요.")
if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):
    parser.error("FFmpeg와 ffprobe가 필요합니다.")

def duration(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration","-of","csv=p=0",str(path)],text=True).strip())

rows = json.loads((root/"data/lineups.json").read_text(encoding="utf-8"))["lineups"]
videos = list(dict.fromkeys(a["video"] for a in rows if a.get("video","").lower().endswith(".mp4")
                            and "://" not in a["video"]))[:args.limit]
before = after = 0
for num, name in enumerate(videos,1):
    src = (root/name).resolve()
    dst = (out/name).resolve()
    if root not in src.parents or out not in dst.parents or not src.is_file():
        raise ValueError(name)
    dst.parent.mkdir(exist_ok=True, parents=True)
    temp = dst.with_suffix(".partial.mp4")
    print(f"{num}/{len(videos)} {name}", flush=True)
    if not dst.exists():
        subprocess.run(["ffmpeg","-nostdin","-n","-loglevel","error","-i",str(src),
            "-vf","fps=30,scale=-2:min(720\\,ih)","-c:v","libx264","-preset","veryfast",
            "-crf","24","-maxrate","1350k","-bufsize","2500k","-pix_fmt","yuv420p",
            "-c:a","aac","-b:a","64k","-movflags","+faststart",str(temp)],check=True)
        if abs(duration(temp)-duration(src)) > 0.25:
            raise ValueError("재생 시간 확인 필요: "+name)
        if temp.stat().st_size >= src.stat().st_size:
            temp.unlink()
            shutil.copy2(src,temp)
        temp.rename(dst)
    elif dst.stat().st_mtime < src.stat().st_mtime or abs(duration(dst)-duration(src))>0.25:
        raise ValueError("기존 출력 파일을 확인하고 새 출력 경로를 선택하세요: "+name)
    before += src.stat().st_size
    after += dst.stat().st_size
print(f"영상만 {before/1e6:.1f} MB → {after/1e6:.1f} MB · {out}")
print("업로드 전 조준점과 음질을 확인하세요. 원본과 압축본을 함께 배포하면 크기가 증가합니다.")
