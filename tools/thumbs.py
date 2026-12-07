# 목록에 보이는 작은 썸네일(webp)을 만들어 assets/thumb/ 에 저장
# 새 이미지를 넣은 뒤 한 번 실행:  python3 tools/thumbs.py
# 크게 보기에서는 원본을 그대로 씀
import io, os, sys
from PIL import Image, ImageCms

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, DST = os.path.join(ROOT, "assets/work"), os.path.join(ROOT, "assets/thumb")
SRGB = ImageCms.createProfile("sRGB")
made = 0
for d, _, files in os.walk(SRC):
    for f in files:
        if not f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        src = os.path.join(d, f)
        dst = os.path.join(DST, os.path.relpath(src, SRC)) + ".webp"
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            continue
        im = Image.open(src)
        icc = im.info.get("icc_profile")
        alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        im = im.convert("RGBA" if alpha else "RGB")
        if icc:   # 색 정보(P3 등)는 일반 웹 색상으로 변환해서 탁해지지 않게
            try:
                a = im.getchannel("A") if alpha else None
                im = ImageCms.profileToProfile(im.convert("RGB"), ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
                if a: im.putalpha(a)
            except Exception:
                pass
        im.thumbnail((640, 1280), Image.LANCZOS)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im.save(dst, "WEBP", quality=80, method=6)
        made += 1
# 영상: 목록용 가벼운 미리보기(.prev.mp4, 소리 없음·작은 크기)와 첫 장면 사진(.webp)
import subprocess
for d, _, files in os.walk(SRC):
    for f in files:
        if not f.lower().endswith((".mp4", ".mov", ".webm")):
            continue
        src = os.path.join(d, f)
        out = os.path.join(DST, os.path.relpath(src, SRC))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if not (os.path.exists(out + ".prev.mp4") and os.path.getmtime(out + ".prev.mp4") >= os.path.getmtime(src)):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", "scale='min(540,iw)':-2",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-maxrate", "900k", "-bufsize", "1800k", "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart", out + ".prev.mp4"], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", "1", "-vf", "scale='min(640,iw)':-2",
                            "-q:v", "80", out + ".webp"], check=True)
            made += 1
# 원본이 지워진 썸네일 정리
for d, _, files in os.walk(DST):
    for f in files:
        orig = os.path.relpath(os.path.join(d, f), DST)
        orig = orig[:-9] if orig.endswith(".prev.mp4") else orig[:-5]
        if not os.path.exists(os.path.join(SRC, orig)):
            os.remove(os.path.join(d, f))
print("thumbs made:", made)
