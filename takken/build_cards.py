"""宅建カード画像を既存カード（takken_card_001〜093）と同じ様式で生成する。

使い方: python takken/build_cards.py <問題バンク RealEstateSpecialExam.json のパス> <問題ID> <出力PNG>
色・レイアウトは既存カードの実測値（背景 #142036／ボックス #1E304E／タイトル金 #F5C84C）。"""
import json
import sys
from PIL import Image, ImageDraw, ImageFont

W = H = 1080
BG = (20, 32, 54)
BOX = (30, 48, 78)
BORDER = (50, 75, 115)
GOLD = (245, 200, 76)
CAT = (150, 175, 205)
RULE = (45, 65, 95)
FOOT = (160, 180, 205)
WHITE = (255, 255, 255)

BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, maxw):
    lines = []
    text = text.replace("\\n", "\n")
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if draw.textlength(cur + ch, font=fnt) <= maxw:
                cur += ch
            else:
                lines.append(cur)
                cur = ch
        lines.append(cur)
    return lines


def render(q, out):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    ft = font(BOLD, 58)
    title = "【今日の宅建1問】"
    tw = d.textlength(title, font=ft)
    d.text(((W - tw) / 2, 50), title, font=ft, fill=GOLD)
    fc = font(REG, 27)
    cat = "／ " + q["category_name"] + " ／"
    cw = d.textlength(cat, font=fc)
    d.text(((W - cw) / 2, 142), cat, font=fc, fill=CAT)
    d.line([(40, 200), (1040, 200)], fill=RULE, width=2)

    chosen = None
    for qsize, csize in ((40, 30), (37, 28), (34, 26), (31, 24), (28, 22), (25, 20)):
        fq = font(BOLD, qsize)
        fch = font(REG, csize)
        qlines = wrap(d, q["question"], fq, 1000)
        qlh = int(qsize * 1.45)
        boxes = []
        for c in q["choices"]:
            cl = wrap(d, c, fch, 830)
            boxes.append((cl, len(cl) * int(csize * 1.42) + 46))
        total = 222 + len(qlines) * qlh + 46 + sum(b[1] for b in boxes) + 22 * 3
        chosen = (fq, fch, qlines, qlh, boxes)
        if total <= 925:
            break
    fq, fch, qlines, qlh, boxes = chosen
    csize = fch.size
    y = 222
    for ln in qlines:
        d.text((40, y), ln, font=fq, fill=WHITE)
        y += qlh
    y += 46
    fn = font(BOLD, 34)
    nums = "①②③④"
    for i, (cl, bh) in enumerate(boxes):
        d.rounded_rectangle([40, y, 1040, y + bh], radius=16, fill=BOX, outline=BORDER, width=2)
        d.text((78, y + bh / 2 - 26), nums[i], font=fn, fill=GOLD)
        ty = y + 23
        for ln in cl:
            d.text((150, ty), ln, font=fch, fill=WHITE)
            ty += int(csize * 1.42)
        y += bh + 22
    f1 = font(REG, 27)
    f2 = font(REG, 20)
    footer = (("ミルグラン @Millegrains", f1, 952),
              ("Produced by Millegrains Co.,Ltd.", f2, 998),
              ("Copyright © Millegrains Co.,Ltd. All Rights Reserved.", f2, 1030))
    for txt, fnt, fy in footer:
        tw = d.textlength(txt, font=fnt)
        d.text(((W - tw) / 2, fy), txt, font=fnt, fill=FOOT)
    img.save(out)


if __name__ == "__main__":
    bank = json.load(open(sys.argv[1]))
    qs = {q["id"]: q for q in bank["questions"]}
    render(qs[int(sys.argv[2])], sys.argv[3])
    print("done")
