"""Vẽ 20 ảnh MINH HỌA (không phải ảnh chụp thật) cho 20 quán mẫu trong scripts/seed_restaurants_q7.py.

Mỗi ảnh 1600x900 JPEG (cùng tỉ lệ 16:9 với ảnh bìa tự vẽ của ứng dụng): nền chuyển màu theo loại món (cùng bảng màu của
giao diện), vài biểu tượng emoji món ăn lớn ở giữa và các biểu tượng nhỏ mờ rải xung quanh. Dùng Chromium của Playwright để vẽ,
nên cần `pip install playwright` + `playwright install chromium` (đã có nếu chạy được tests/ui). Chỉ cần chạy khi muốn vẽ lại;
ảnh đã vẽ nằm sẵn trong scripts/q7_images/ (cùng thứ tự với RESTAURANTS: 01.jpg ... 20.jpg) và được seed_restaurants_q7.py tải lên.

    python scripts/make_q7_images.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "q7_images"

# [nền đậm, nền đậm hơn, màu nhấn] - lấy từ COVER_PALETTES của web/static/assets/covers.js
PALETTES = {
    "blue": ("#15489d", "#0c2f6e", "#dfe8f7"), "wood": ("#8b5e3c", "#4a3627", "#f6ecdd"),
    "terracotta": ("#c2562f", "#7f3519", "#fde7dc"), "mustard": ("#c98a12", "#7a520a", "#fff1d6"),
    "tea": ("#2f7d5b", "#174a35", "#e3f3e9"), "leaf": ("#4f7d2f", "#2c4a17", "#edf6e2"),
    "red": ("#c4161c", "#6e0c10", "#fde4e4"), "plum": ("#7b3f6e", "#3f1f39", "#f5e6f0"),
}

# thứ tự giống RESTAURANTS trong seed_restaurants_q7.py: (bảng màu, biểu tượng chính, hai biểu tượng phụ)
STYLES = [
    ("terracotta", "🍚", "🍖", "🥒"),      # 01 Cơm Tấm Sườn Cây Me
    ("wood", "🍜", "🥩", "🌿"),           # 02 Phở Bắc Hà Nội Xưa
    ("mustard", "🥖", "🥓", "🥬"),        # 03 Bánh Mì Hẻm Nhỏ
    ("leaf", "🥢", "🍤", "🥬"),           # 04 Bún Đậu Mắm Tôm Cô Sen
    ("terracotta", "🍜", "🦐", "🥜"),     # 05 Mì Quảng Bà Nam
    ("blue", "🍲", "🦐", "🥩"),           # 06 Hủ Tiếu Nam Vang Cô Bảy
    ("mustard", "🍗", "🍚", "🥗"),        # 07 Cơm Gà Hội An Chị Hai
    ("wood", "🍖", "🍜", "🌿"),           # 08 Bún Chả Hà Thành 7
    ("blue", "🥣", "🥚", "🌿"),           # 09 Cháo Sườn Sụn Bà Chín
    ("tea", "🥟", "🍄", "🥢"),            # 10 Bánh Cuốn Nóng Dì Tám
    ("red", "🍜", "🌶️", "🥢"),           # 11 Mì Cay Seoul Góc Phố
    ("leaf", "🥗", "🍄", "🥦"),           # 12 Cơm Chay Hoa Sen
    ("red", "🍗", "🍟", "🍔"),            # 13 Gà Rán Giòn Tan 7
    ("terracotta", "🍕", "🍝", "🍅"),     # 14 Pizza Lò Củi Nhà Ý
    ("plum", "🧋", "🍵", "🍑"),           # 15 Trà Sữa Nắng Sài Gòn
    ("wood", "☕", "📚", "🍰"),           # 16 Cà Phê Sách Góc Nhỏ
    ("tea", "🍧", "🥥", "🍮"),            # 17 Chè Khúc Bạch Dì Út
    ("leaf", "🥤", "🍊", "🥑"),           # 18 Sinh Tố & Nước Ép Vườn Xanh
    ("mustard", "🍢", "🥠", "🍡"),        # 19 Ăn Vặt Tụ Điểm Cổng Trường
    ("red", "🦀", "🍜", "🍅"),            # 20 Bún Riêu Cua Đồng Bà Hạnh
]

HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:1600px;height:900px;overflow:hidden}}
body{{position:relative;font-family:'Segoe UI Emoji','Apple Color Emoji','Noto Color Emoji',sans-serif;
  background:linear-gradient(135deg,{a} 0%,{b} 100%)}}
.dots{{position:absolute;inset:0;background-image:radial-gradient({c}22 2px,transparent 2.5px);background-size:46px 46px;
  transform:rotate(-14deg) scale(1.3)}}
.glow{{position:absolute;left:50%;top:50%;width:980px;height:980px;margin:-490px 0 0 -490px;border-radius:50%;
  background:radial-gradient(circle,{c}55 0%,{c}18 45%,transparent 70%)}}
.stripe{{position:absolute;top:-20px;left:150px;width:34px;height:940px;background:#ed252a;transform:skewX(-14deg)}}
.stripe.thin{{left:206px;width:10px;background:{c};opacity:.55}}
.e{{position:absolute;line-height:1;filter:drop-shadow(0 18px 26px #0006)}}
.main{{left:50%;top:50%;font-size:400px;transform:translate(-50%,-52%)}}
.s1{{left:300px;top:130px;font-size:210px;transform:rotate(-12deg)}}
.s2{{right:290px;bottom:110px;font-size:230px;transform:rotate(10deg)}}
.f{{position:absolute;line-height:1;opacity:.16;font-size:84px;filter:grayscale(.2)}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 55%,#0000004d 100%)}}
</style></head><body>
<div class="dots"></div><div class="glow"></div><div class="stripe"></div><div class="stripe thin"></div>
{confetti}
<div class="e s1">{s1}</div><div class="e s2">{s2}</div><div class="e main">{main}</div><div class="vig"></div>
</body></html>"""

CONFETTI_SPOTS = [(90, 90), (1380, 70), (60, 640), (1450, 560), (700, 770), (860, 40), (1210, 780), (520, 70), (1480, 330), (200, 400)]


def render() -> int:
    from playwright.sync_api import sync_playwright
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 900})
        for i, (pal, main, s1, s2) in enumerate(STYLES, start=1):
            a, b, c = PALETTES[pal]
            glyphs = [main, s1, s2]
            confetti = "".join(f'<div class="f" style="left:{x}px;top:{y}px;transform:rotate({(k * 37) % 50 - 25}deg)">'
                               f'{glyphs[k % 3]}</div>' for k, (x, y) in enumerate(CONFETTI_SPOTS))
            page.set_content(HTML.format(a=a, b=b, c=c, main=main, s1=s1, s2=s2, confetti=confetti))
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT / f"{i:02d}.jpg"), type="jpeg", quality=86)
        browser.close()
    return len(STYLES)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    print("Đã vẽ", render(), "ảnh vào", OUT)
