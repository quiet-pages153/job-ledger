"""python src/icons.py -> src/icon-source.png 로 맨 위 아이콘 4개와 src/logo.png(투명 글씨 로고)를 만든다. 아이콘을 바꿀 때만 돌린다(Pillow, numpy 필요)."""
import pathlib
import numpy as np
from PIL import Image

R = pathlib.Path(__file__).resolve().parent; D = R.parent
src = Image.open(R / 'icon-source.png').convert('RGB')
bg = src.getpixel((20, 20))
side = max(src.size)
sq = Image.new('RGB', (side, side), bg); sq.paste(src, (0, 0))

def save(img, n, name):
    img.resize((n, n), Image.LANCZOS).save(D / name, optimize=True)

save(sq, 192, 'icon-192.png'); save(sq, 512, 'icon-512.png'); save(sq, 180, 'apple-touch-icon.png')
# 둥근 자르기용: 안전 원(지름 80%) 안에 들어가게 78%로 줄여 가운데에
m = Image.new('RGB', (1024, 1024), bg); k = int(1024 * .78)
inner = sq.resize((k, k), Image.LANCZOS); m.paste(inner, ((1024 - k) // 2, (1024 - k) // 2))
o = (1024 - k) // 2; m.paste(m.crop((0, o + 20, 1024, o + 21)).resize((1024, o + 20)), (0, 0))  # 노란 줄을 원본처럼 맨 위까지
save(m, 512, 'icon-maskable-512.png')

# 글씨 로고: 바탕을 투명하게, 흰 글씨 + 노란 줄. 줄은 글씨 높이에 맞춰 자른다
a = np.asarray(src).astype(float); K = np.array(bg, float)
W = np.array([255, 255, 255.]); Y = np.array(src.getpixel((568, 300)), float)
A = np.stack([W - K, Y - K], 1)
wl, *_ = np.linalg.lstsq(A, (a.reshape(-1, 3) - K).T, rcond=None)
wl = np.clip(wl.T, 0, 1); s = wl.sum(1, keepdims=True); wl = wl / np.maximum(s, 1)
al = wl.sum(1); col = np.where(al[:, None] > 0, (wl[:, :1] * W + wl[:, 1:] * Y) / np.maximum(al, 1e-6)[:, None], 0)
rgba = np.concatenate([col, al[:, None] * 255], 1).reshape(a.shape[0], a.shape[1], 4).clip(0, 255).astype('uint8')
h, w = a.shape[:2]
txt = wl[:, 0].reshape(h, w) > .5
ys, xs = np.where(txt); top, bot = ys.min(), ys.max()
x0 = xs.min(); x1 = np.where(wl[:, 1].reshape(h, w)[top:bot].max(0) > .5)[0].max()
logo = Image.fromarray(rgba, 'RGBA').crop((x0, top, x1 + 1, bot + 1))
logo = logo.resize((round(logo.width * 240 / logo.height), 240), Image.LANCZOS)
logo.save(R / 'logo.png', optimize=True)
print('아이콘 4개와 로고', logo.size, '만들었습니다')
