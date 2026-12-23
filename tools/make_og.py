#!/usr/bin/env python3
"""🏪 사장톡 — og-image.png (1200×630) 생성."""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "og-image.png"
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, size)


def main() -> None:
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#faf5ee")
    d = ImageDraw.Draw(img)

    # 배경: 따뜻한 크림 → 연한 주황 그라데이션
    c0, c1 = (0xFA, 0xF5, 0xEE), (0xFF, 0xE4, 0xC8)
    for y in range(H):
        for x in range(0, W, 6):
            k = min(1.0, max(0.0, (x / W) * 0.55 + (y / H) * 0.45))
            r = int(c0[0] + (c1[0] - c0[0]) * k)
            g = int(c0[1] + (c1[1] - c0[1]) * k)
            b = int(c0[2] + (c1[2] - c0[2]) * k)
            d.rectangle([x, y, x + 6, y], fill=(r, g, b))

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([W - 320, -190, W + 170, 300], fill=(232, 89, 12, 26))
    od.ellipse([-190, H - 250, 240, H + 140], fill=(232, 89, 12, 18))
    # 오른쪽 게시판 카드 목업
    od.rounded_rectangle([628, 92, 1148, 548], radius=28, fill=(255, 255, 255, 240), outline=(230, 217, 200, 255), width=2)
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(img)

    # 로고 배지
    od2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(od2)
    d2.rounded_rectangle([58, 58, 118, 118], radius=16, fill=(0xE8, 0x59, 0x0C, 255))
    img = Image.alpha_composite(img.convert("RGBA"), od2).convert("RGB")
    d = ImageDraw.Draw(img)
    d.text((88, 88), "사", font=font(30), fill="#ffffff", anchor="mm")
    d.text((130, 66), "자영업자 익명 커뮤니티 · sajang.1yeol.com", font=font(24), fill="#a4520f")

    # 왼쪽 타이틀
    d.text((52, 150), "사장톡", font=font(116), fill="#2a2119")
    d.text((58, 300), "가입 없이 익명으로, 사장님끼리", font=font(40), fill="#4f4337")
    d.text((58, 354), "장사 고민을 털어놓는 곳", font=font(40), fill="#c2410c")

    chips = ["배달 수수료", "매출·정산", "세무·지원금", "손님 썰"]
    x = 58
    for c in chips:
        tw = d.textlength(c, font=font(24))
        d.rounded_rectangle([x, 440, x + tw + 36, 492], radius=26, fill=(255, 255, 255), outline=(230, 200, 170), width=2)
        d.text((x + 18, 452), c, font=font(24), fill="#7a3e0c")
        x += tw + 48

    d.text((58, 530), "공감 5+ 개념글 · 실시간 베스트 · 신고 3회 자동 가림", font=font(23), fill="#84725f")
    d.text((58, 574), "sajang.1yeol.com", font=font(30), fill="#c2410c")

    # 오른쪽 목업: 게시글 목록 4줄
    rows = [
        ("오늘 장사 한탄", "배달앱 수수료 30% 찍히는 거 보고 현타 왔습니다", "[8]", "1,840"),
        ("매출·정산·수수료", "배달앱 정산서 이번 달 내역 그대로 공유합니다", "[6]", "2,310"),
        ("세무·대출·지원금", "연말 카드매출 부가세 준비 어떻게들 하세요?", "[2]", "1,260"),
        ("알바·손님·진상", "진상 손님 썰 — 문 닫고 싶었습니다", "[5]", "3,420"),
    ]
    y = 124
    for cat, title, cmt, views in rows:
        d.rounded_rectangle([656, y, 1120, y + 92], radius=14, fill=(255, 248, 240), outline=(236, 222, 204), width=1)
        d.rounded_rectangle([670, y + 12, 670 + d.textlength(cat, font=font(17)) + 20, y + 42], radius=8, fill=(255, 233, 214))
        d.text((680, y + 16), cat, font=font(17), fill="#b45309")
        d.text((672, y + 50), title, font=font(20), fill="#2a2119")
        d.text((1104, y + 16), f"{cmt} 조회 {views}", font=font(16), fill="#84725f", anchor="ra")
        y += 102
    d.text((656, 534), "지금 바로 사장톡에서 이야기해 보세요", font=font(20), fill="#84725f")

    img.save(OUT, "PNG", optimize=True)
    print("og-image.png saved:", OUT, img.size)


if __name__ == "__main__":
    main()
