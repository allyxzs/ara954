"""Gera assets/print.png e assets/demo.gif (PIL): placa de circuito de cima."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VERDE, VERDE2, COBRE, OURO, CREME = (14, 61, 36), (7, 40, 26), (201, 111, 46), (201, 162, 75), (242, 232, 201)
CHIPS = [("Bolso NPU-4", "26 TOPS", "68 GB/s", "não cabe", (224, 138, 138)),
         ("Brasa X2", "312 TOPS", "1008 GB/s", "126 tok/s", (125, 216, 125)),
         ("Vetor Pro 80", "989 TOPS", "3350 GB/s", "418 tok/s · 1º", (125, 216, 125)),
         ("Fóton-1", "2000 TOPS", "512 GB/s", "64 tok/s", (232, 179, 75))]


def fonte(tam, negrito=False):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if negrito
                    else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tam)
    return ImageFont.load_default()


def placa(d, W, H):
    d.rectangle([0, 0, W, H], fill=VERDE)
    for x in range(46, W, 46):
        d.line([x, 0, x, H], fill=(24, 82, 50), width=2)
    for y in range(46, H, 46):
        d.line([0, y, W, y], fill=(24, 82, 50), width=2)
    # trilhas de cobre com vias
    for i, y in enumerate((150, 330, 510, 650)):
        d.line([40, y, W // 2, y, W // 2, y + 60, W - 40, y + 60], fill=COBRE, width=4)
        for x in (40, W // 2, W - 40):
            d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=OURO, width=3)
    d.rounded_rectangle([14, 14, W - 14, H - 14], 18, outline=COBRE, width=4)
    for cx, cy in ((40, 40), (W - 40, 40), (40, H - 40), (W - 40, H - 40)):
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=VERDE2, outline=OURO, width=4)


def chip(d, x, y, w, h, nome, l1, l2, veredito, cor, brilho=0):
    for py in range(y + 12, y + h - 8, 18):
        d.rectangle([x - 12, py, x, py + 7], fill=(201, 201, 201))
        d.rectangle([x + w, py, x + w + 12, py + 7], fill=(201, 201, 201))
    d.rounded_rectangle([x, y, x + w, y + h], 9, fill=(21 + brilho, 24 + brilho, 28 + brilho),
                        outline=(90, 98, 108), width=2)
    d.ellipse([x + 12, y + 12, x + 26, y + 26], outline=(150, 158, 168), width=2)
    d.text((x + 18, y + 38), nome, font=fonte(21, True), fill=CREME)
    d.text((x + 18, y + 72), l1, font=fonte(18), fill=(200, 205, 212))
    d.text((x + 18, y + 98), l2, font=fonte(18), fill=(200, 205, 212))
    d.text((x + 18, y + h - 34), veredito, font=fonte(18, True), fill=cor)


def cena(pulso=None):
    W, H = 1200, 760
    img = Image.new("RGB", (W, H), VERDE)
    d = ImageDraw.Draw(img)
    placa(d, W, H)
    d.text((70, 52), "ARA-954 · HARDWARE DE IA", font=fonte(34, True), fill=CREME)
    d.text((70, 96), "chips fictícios · roofline de brinquedo · Ara-Médio 8B INT8",
           font=fonte(19), fill=(188, 216, 194))
    pos = [(80, 190), (640, 190), (80, 440), (640, 440)]
    for i, (c, (x, y)) in enumerate(zip(CHIPS, pos)):
        chip(d, x, y, 470, 180, *c, brilho=26 if pulso == i else 0)
    if pulso is not None:
        x, y = pos[pulso]
        d.rounded_rectangle([x - 18, y - 8, x + 488, y + 188], 12, outline=OURO, width=4)
    d.text((70, H - 48), "SIMULAÇÃO ROTULADA — não mede hardware real · 127.0.0.1:9540",
           font=fonte(17), fill=(143, 184, 155))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena().save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(i % 4) for i in range(8)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
