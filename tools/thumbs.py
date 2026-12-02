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
# 원본이 지워진 썸네일 정리
for d, _, files in os.walk(DST):
    for f in files:
        if not os.path.exists(os.path.join(SRC, os.path.relpath(os.path.join(d, f), DST))[:-5]):
            os.remove(os.path.join(d, f))
print("thumbs made:", made)
