# -*- coding: utf-8 -*-
"""Generate the GitHub social preview image (1280x640), Claude-inspired warm palette."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONTS = Path(r"C:\Windows\Fonts")
def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)

BG = "#F7F4ED"
INK = "#191919"
INK_SOFT = "#5C5648"
INK_MUTED = "#6B6457"
ORANGE = "#D97757"
ORANGE_DARK = "#C15F3C"
CARD = "#2B2A26"
CARD_HEADER = "#34322C"
CARD_BORDER = "#3D3A33"
CREAM = "#EDE8DC"
GRID = "#EFEADF"

W, H = 1280, 640
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

for x in range(0, W, 40):
    d.line([(x, 0), (x, H)], fill=GRID, width=1)
for y in range(0, H, 40):
    d.line([(0, y), (W, y)], fill=GRID, width=1)

d.rounded_rectangle([56, 52, 1224, 588], radius=24, fill=BG, outline=ORANGE, width=3)

d.text((100, 70), "ESP RainMaker", font=font("msyhbd.ttc", 64), fill=INK)
d.text((100, 152), "云智能设备", font=font("msyhbd.ttc", 44), fill=INK)

sub = font("msyh.ttc", 27)
d.text((102, 236), "ESP32 · WT32-ETH01 云端接入", font=sub, fill=INK_SOFT)
d.text((102, 274), "继电器控制 · DHT11 温湿度上报", font=sub, fill=INK_SOFT)

tag = font("msyh.ttc", 20)
d.text((102, 328), "手机 App 配网 · 远程开关 · OTA 升级", font=tag, fill=INK_MUTED)

badge = font("msyhbd.ttc", 19)
d.rounded_rectangle([100, 400, 238, 442], radius=10, fill="#B55233")
tw1 = d.textlength("ESP-IDF", font=badge)
d.text((100 + (138 - tw1) / 2, 408), "ESP-IDF", font=badge, fill="#FFFFFF")
badge2 = font("msyhbd.ttc", 17)
d.rounded_rectangle([258, 400, 586, 442], radius=10, fill=INK)
tw = d.textlength("ESP RainMaker Cloud", font=badge2)
d.text((258 + (328 - tw) / 2, 409), "ESP RainMaker Cloud", font=badge2, fill=CREAM)

d.text((100, 500), "github.com/klein4861/esp-rainmaker-cloud-device", font=font("msyh.ttc", 20), fill=INK_SOFT)

bx, by, brx, bry = 660, 86, 1188, 556
d.rounded_rectangle([bx, by, brx, bry], radius=14, fill=CARD, outline=CARD_BORDER, width=2)
d.rounded_rectangle([bx, by, brx, by + 44], radius=14, fill=CARD_HEADER)
d.rectangle([bx, by + 30, brx, by + 44], fill=CARD_HEADER)
d.ellipse([bx+18, by+16, bx+30, by+28], fill="#FF5F56")
d.ellipse([bx+36, by+16, bx+48, by+28], fill="#FFBD2E")
d.ellipse([bx+54, by+16, bx+66, by+28], fill="#27C93F")
d.text((bx + 300, by + 14), "esp-rainmaker — serial", font=font("msyh.ttc", 14), fill="#B1BAC4")

mono = font("msyh.ttc", 20)
lines = [
    ("$ idf.py -p COM3 flash monitor", "#E8A87C"),
    ("I (961)  app_wifi: Provisioning started", "#EDE8DC"),
    ("I (1817) app: Ethernet Started", "#EDE8DC"),
    ("I (2213) app: RainMaker node connected", "#7FB069"),
    ("Temperature 26.4°C  Humidity 47%", "#EDE8DC"),
    ("Relay: ON   (App 远程控制)", "#E88A6A"),
    ("OTA: firmware update ready", "#A8A296"),
]
y = by + 76
for text, color in lines:
    d.text((bx + 26, y), text, font=mono, fill=color)
    y += 54

img.save(Path(r"C:\Users\20320\Desktop\ESP RainMaker 云智能设备\docs\assets\social-preview.png"))
print("social preview saved")