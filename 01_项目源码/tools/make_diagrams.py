# -*- coding: utf-8 -*-
import math
from PIL import Image, ImageDraw, ImageFont

FONT='C:/Windows/Fonts/msyh.ttc'
FONTB='C:/Windows/Fonts/msyhbd.ttc'
def F(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)

AC  =(176,39,37)
V5  =(214,40,40)
V33 =(245,124,0)
GND =(40,40,40)
SIG =(21,101,192)
I2C =(0,121,107)
BOX =(248,249,250)
EDGE=(90,90,90)
RED=(228,28,28)
BLUE=(25,118,210)
ORANGE=(239,108,0)
HEAD=(227,242,253)

def rounded(dr,x,y,w,h,r=16,fill=BOX,edge=EDGE,width=3):
    dr.rounded_rectangle([x,y,x+w,y+h],radius=r,fill=fill,outline=edge,width=width)

def box_lines(dr,x,y,w,h,lines,size=24,bold_idx=0,fill=BOX,edge=EDGE,width=3,tcolor=(35,35,35)):
    rounded(dr,x,y,w,h,fill=fill,edge=edge,width=width)
    n=len(lines); lh=int(size*1.35); total=n*lh; sy=y+(h-total)/2
    for i,ln in enumerate(lines):
        dr.text((x+w/2, sy+i*lh+lh/2), ln, font=F(size, i==bold_idx), fill=tcolor, anchor='mm')

def wire(dr,pts,color,width=5,arrow=True):
    dr.line(pts,fill=color,width=width,joint='curve')
    if arrow and len(pts)>=2:
        x1,y1=pts[-2]; x2,y2=pts[-1]
        ang=math.atan2(y2-y1,x2-x1); L=18; Wn=9
        a1=(x2-L*math.cos(ang)+Wn*math.sin(ang), y2-L*math.sin(ang)-Wn*math.cos(ang))
        a2=(x2-L*math.cos(ang)-Wn*math.sin(ang), y2-L*math.sin(ang)+Wn*math.cos(ang))
        dr.polygon([(x2,y2),a1,a2],fill=color)

def pin(dr,x,y,color=(80,80,80),r=7):
    dr.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255),outline=color,width=3)

def label(dr,text,x,y,size=19,color=(25,25,25),anchor='lm',bold=False):
    dr.text((x,y),text,font=F(size,bold),fill=color,anchor=anchor)

def boxicon(dr,cx,cy,w=80,h=36,text='',vert=False,size=15):
    if vert:
        dr.rounded_rectangle([cx-h/2,cy-w/2,cx+h/2,cy+w/2],radius=6,fill=(245,245,245),outline=EDGE,width=2)
    else:
        dr.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],radius=6,fill=(245,245,245),outline=EDGE,width=2)
    if text:
        dr.text((cx,cy),text,font=F(size),fill=(20,20,20),anchor='mm')

def vres(dr,x,y1,y2,text='10kΩ',size=13,color=(0,0,0)):
    cy=y1+40
    wire(dr,[(x,y1),(x,y2)],color,width=3,arrow=False)
    dr.rounded_rectangle([x-15,cy-27,x+15,cy+27],radius=6,fill=(245,245,245),outline=EDGE,width=2)
    if text: dr.text((x,cy),text,font=F(size),fill=(20,20,20),anchor='mm')

# ============ DIAGRAM 1 : POWER ============
def diagram1(path):
    W,H=2100,1230
    img=Image.new('RGB',(W,H),(255,255,255)); dr=ImageDraw.Draw(img)
    dr.text((60,40),'图1 电源接线图（USB-C 5V 供电）',font=F(34,True),fill=(35,35,35),anchor='lm')

    # USB-C box
    box_lines(dr,60,150,360,380,['USB Type-C 母座'],size=24,bold_idx=0,edge=SIG,width=4)
    pin(dr,420,240,V5); pin(dr,420,330,GND); pin(dr,420,430,(69,90,100)); pin(dr,420,485,(69,90,100))
    label(dr,'VBUS',440,240,size=19,color=V5)
    label(dr,'GND',440,330,size=19,color=GND)
    label(dr,'CC1',440,430,size=18,color=(69,90,100))
    label(dr,'CC2',440,485,size=18,color=(69,90,100))
    wire(dr,[(420,430),(520,430)],(69,90,100),width=4,arrow=False)
    wire(dr,[(420,485),(600,485)],(69,90,100),width=4,arrow=False)
    vres(dr,520,430,510,'',size=12,color=(69,90,100))
    vres(dr,600,485,548,'',size=12,color=(69,90,100))
    label(dr,'5.1kΩ',520,470,size=12,color=(69,90,100),anchor='mm')
    label(dr,'5.1kΩ',600,517,size=12,color=(69,90,100),anchor='mm')
    label(dr,'CC1/CC2 各经 5.1kΩ 下拉到 GND',520,555,size=14,color=(69,90,100),anchor='mm')

    # rails
    wire(dr,[(420,240),(420,100),(2000,100)],V5,width=6,arrow=False)
    label(dr,'5V 电源轨（USB VBUS）',700,80,size=21,color=V5,anchor='mm',bold=True)
    wire(dr,[(420,330),(420,760),(2000,760)],GND,width=6,arrow=False)
    label(dr,'GND 电源地（公共地）',700,790,size=20,color=GND,anchor='mm',bold=True)

    # device boxes
    devices=[('WT32-ETH01',560,1020,'5V → 板载 3.3V'),
             ('继电器线圈 A1',1120,1540,'+5V→A1；A2→三极管→GND'),
             ('WS2812 彩灯 VCC',1640,2000,'5V；DIN 接 IO5')]
    for title,x0,x1,note in devices:
        box_lines(dr,x0,240,x1-x0,380,[title],size=22,bold_idx=0,edge=(150,50,50),width=4)
        cx=(x0+x1)//2
        pin(dr,cx,240,V5); wire(dr,[(cx,240),(cx,100)],V5,width=4,arrow=False)
        pin(dr,cx,620,GND); wire(dr,[(cx,620),(cx,760)],GND,width=4,arrow=False)
        label(dr,note,cx,645,size=15,color=(60,60,60),anchor='mm')
    label(dr,'ETH01 板载 3.3V → SHT30／I2C 上拉／按键',1100,700,size=16,color=V33,anchor='mm')
    label(dr,'LM1117 为备用 3.3V（5V→3.3V）',1100,735,size=15,color=(60,60,60),anchor='mm')

    # warning
    rounded(dr,60,860,2000-60,160,fill=(255,246,244),edge=AC,width=3)
    label(dr,'注意：继电器触点仍用来切换【220V 交流负载】，详见 图2。负载端子一侧为高压，务必断电操作。',100,915,size=20,color=AC)
    label(dr,'USB-C 只给控制板供 5V；给设备供电的 220V 从负载端子进、经继电器通断。',100,965,size=18,color=AC)

    # legend
    rounded(dr,60,1060,540,140,fill=(250,250,250),edge=(150,150,150),width=2)
    label(dr,'图例',80,1078,size=20,color=(35,35,35),bold=True)
    for i,(txt,c) in enumerate([('5V 电源',V5),('3.3V 电源',V33),('GND／地',GND),('市电/高压',AC)]):
        y=1110+i*22
        wire(dr,[(85,y),(115,y)],c,width=6,arrow=False)
        label(dr,txt,125,y,size=16,color=(35,35,35),anchor='lm')
    label(dr,'面包板：模块/器件插在面包板上，电源轨 5V/GND，信号与电源用杜邦线连接。',60,825,size=17,color=(120,120,120))

    img.save(path); print('saved',path)

# ============ DIAGRAM 2 : RELAY ============
def diagram2(path):
    W,H=2000,1250
    img=Image.new('RGB',(W,H),(255,255,255)); dr=ImageDraw.Draw(img)
    dr.text((60,40),'图2 继电器控制电路',font=F(34,True),fill=(35,35,35),anchor='lm')

    box_lines(dr,60,200,360,200,['WT32-ETH01','IO32 (输出)'],size=23,bold_idx=1,edge=SIG,width=4)
    pin(dr,420,290,SIG); label(dr,'IO32',432,290,size=20,color=SIG)

    wire(dr,[(420,290),(550,290)],SIG,width=5,arrow=False)
    boxicon(dr,600,290,80,36,'1kΩ',size=16)
    wire(dr,[(640,290),(760,290)],SIG,width=5,arrow=False)

    box_lines(dr,760,200,340,230,['S8050','NPN 三极管'],size=23,bold_idx=0,edge=(69,90,100),width=4)
    pin(dr,760,290,(69,90,100)); label(dr,'B 基极',780,290,size=18,color=(69,90,100))
    pin(dr,1100,290,(69,90,100)); label(dr,'C 集电极',1080,290,size=18,color=(69,90,100),anchor='rm')
    pin(dr,930,430,(69,90,100)); label(dr,'E 发射极',930,458,size=18,color=(69,90,100),anchor='mm')
    wire(dr,[(930,430),(930,500),(1200,500)],GND,width=5)
    label(dr,'GND',1215,500,size=18,color=GND)

    # C -> A2 node
    wire(dr,[(1100,290),(1380,290)],(69,90,100),width=5,arrow=False)
    # relay coil box
    box_lines(dr,1380,200,420,260,['继电器线圈'],size=22,bold_idx=0,edge=RED,width=4)
    pin(dr,1380,290,RED); label(dr,'A2',1365,290,size=18,color=RED,anchor='rm')
    pin(dr,1800,290,RED); label(dr,'A1',1785,290,size=18,color=RED,anchor='rm')
    # coil arcs (lower half)
    for i in range(4):
        dr.arc([1460+i*60,300,1510+i*60,375],start=0,end=180,fill=(150,150,150),width=4)
    label(dr,'A2 ← 集电极（左）｜ A1 → +5V（右）',1590,485,size=15,color=RED,anchor='mm')
    # A1 -> +5V
    wire(dr,[(1800,290),(1800,140)],V5,width=5,arrow=False)
    label(dr,'+5V',1800,120,size=18,color=V5,anchor='mm')

    # parallel diode
    wire(dr,[(1280,290),(1280,140),(1420,140)],(69,90,100),width=4,arrow=False)
    dr.polygon([(1420,120),(1420,160),(1490,140)],fill=(255,255,255),outline=GND,width=3)
    dr.line([(1490,120),(1490,160)],fill=GND,width=4)
    label(dr,'1N4007',1455,95,size=15,color=GND,anchor='mm')
    label(dr,'续流二极管',1455,185,size=15,color=GND,anchor='mm')
    wire(dr,[(1490,140),(1800,140)],GND,width=4,arrow=False)
    label(dr,'阴极(带环)→+5V',1815,140,size=14,color=GND)
    label(dr,'阳极→A2(集电极)',1160,140,size=14,color=GND,anchor='rm')

    # contacts
    box_lines(dr,1380,560,420,210,['继电器触点'],size=23,bold_idx=0,edge=RED,width=4)
    pin(dr,1380,620,RED); label(dr,'COM',1365,620,size=18,color=RED,anchor='rm')
    pin(dr,1380,710,RED); label(dr,'NO',1365,710,size=18,color=RED,anchor='rm')
    wire(dr,[(1380,620),(1260,620)],RED,width=5,arrow=False)
    label(dr,'← 负载输入 L（端子①）',1245,620,size=15,color=AC,anchor='rm')
    wire(dr,[(1380,710),(1260,710)],RED,width=5,arrow=False)
    label(dr,'→ 负载输出 L',1245,710,size=15,color=RED,anchor='rm')
    label(dr,'NC 常闭 → 不使用',1820,700,size=14,color=(120,120,120),anchor='lm')

    label(dr,'要点：IO32 为高 → 三极管导通 → 继电器吸合 → 负载得电',70,960,size=20,color=(35,35,35))
    label(dr,'二极管方向：阴极(带白环)朝 +5V、阳极朝三极管；接反会烧管',70,1010,size=20,color=RED)
    label(dr,'面包板：本电路用面包板 + 杜邦线搭建，三极管/电阻/二极管插在面包板上。',70,1090,size=18,color=(120,120,120))
    img.save(path); print('saved',path)

# ============ DIAGRAM 3 : PERIPHERALS ============
def diagram3(path):
    W,H=2000,1400
    img=Image.new('RGB',(W,H),(255,255,255)); dr=ImageDraw.Draw(img)
    dr.text((60,40),'图3 外围设备接线图',font=F(34,True),fill=(35,35,35),anchor='lm')

    # ESP32
    box_lines(dr,60,150,340,1140,['WT32-ETH01'],size=24,fill=HEAD,edge=SIG,width=4)
    esp=[('IO33/SDA',240),('IO4/SCL',310),('IO5/DIN',500),('IO14/按键',780),
         ('IO1/TX',960),('IO3/RX',1020),('EN',1080),('IO0/BOOT',1140),('3.3V',1200),('GND',1260)]
    for txt,y in esp:
        pin(dr,400,y,SIG); label(dr,txt,380,y,size=16,color=SIG,anchor='rm')

    # SHT30
    box_lines(dr,620,180,620,240,['SHT30','温湿度传感器'],size=23,bold_idx=0,edge=I2C,width=4)
    pin(dr,620,240,I2C); pin(dr,620,310,I2C); pin(dr,620,360,V33); pin(dr,620,410,GND)
    label(dr,'SDA',600,240,size=17,color=I2C,anchor='rm'); label(dr,'SCL',600,310,size=17,color=I2C,anchor='rm')
    label(dr,'VCC',600,360,size=16,color=V33,anchor='rm'); label(dr,'GND',600,410,size=16,color=GND,anchor='rm')
    wire(dr,[(400,240),(620,240)],I2C,width=5); wire(dr,[(400,310),(620,310)],I2C,width=5)
    wire(dr,[(620,360),(700,360)],V33,width=4); label(dr,'→3.3V',715,360,size=15,color=V33)
    wire(dr,[(620,410),(700,410)],GND,width=4); label(dr,'→GND',715,410,size=15,color=GND)
    # pullups to 3.3V bar above
    wire(dr,[(440,150),(580,150)],V33,width=4,arrow=False); label(dr,'3.3V 上拉',510,132,size=14,color=V33,anchor='mm')
    vres(dr,470,150,240,'10k',size=13,color=I2C)
    vres(dr,560,150,310,'10k',size=13,color=I2C)
    label(dr,'交叉处不相连',1260,285,size=13,color=(120,120,120))
    label(dr,'SDA/SCL 各接 10kΩ 上拉到 3.3V',1260,325,size=14,color=I2C)

    # WS2812
    box_lines(dr,620,470,620,190,['WS2812 彩灯'],size=23,bold_idx=0,edge=RED,width=4)
    pin(dr,620,500,BLUE); pin(dr,620,560,V5); pin(dr,620,620,GND)
    label(dr,'DIN',600,500,size=17,color=BLUE,anchor='rm'); label(dr,'VCC',600,560,size=16,color=V5,anchor='rm')
    label(dr,'GND',600,620,size=16,color=GND,anchor='rm')
    wire(dr,[(400,500),(560,500)],SIG,width=5,arrow=False)
    boxicon(dr,490,500,80,30,'330Ω',size=14)
    wire(dr,[(560,500),(620,500)],SIG,width=5,arrow=False)
    wire(dr,[(620,560),(700,560)],V5,width=4); label(dr,'→5V',715,560,size=15,color=V5)
    wire(dr,[(620,620),(700,620)],GND,width=4); label(dr,'→GND',715,620,size=15,color=GND)
    label(dr,'VCC 用 5V；DIN 串 330Ω',930,685,size=15,color=(60,60,60),anchor='mm')

    # Button
    box_lines(dr,620,730,620,170,['轻触按键'],size=23,bold_idx=0,edge=(69,90,100),width=4)
    pin(dr,620,780,(69,90,100)); pin(dr,620,840,GND)
    label(dr,'信号',600,780,size=17,color=(69,90,100),anchor='rm'); label(dr,'另一端',600,840,size=15,color=GND,anchor='rm')
    wire(dr,[(400,780),(620,780)],SIG,width=5)
    vres(dr,470,700,780,'10k',size=13,color=(69,90,100))
    wire(dr,[(470,700),(470,690)],V33,width=4,arrow=False); label(dr,'3.3V',470,672,size=13,color=V33,anchor='mm')
    wire(dr,[(620,840),(700,840)],GND,width=4); label(dr,'→GND',715,840,size=15,color=GND)
    label(dr,'按下接 GND；10kΩ 上拉 3.3V',930,925,size=15,color=(60,60,60),anchor='mm')

    # CH340X
    box_lines(dr,1300,900,620,380,['CH340X 烧录器'],size=24,bold_idx=0,edge=(69,90,100),width=4)
    ch=[('RX ← IO1',960),('TX → IO3',1020),('EN/RST ← EN',1080),('DTR ← IO0',1140),('3.3V',1200),('GND',1260)]
    for txt,y in ch:
        pin(dr,1300,y,(69,90,100)); label(dr,txt,1320,y,size=16,color=(69,90,100))
    wire(dr,[(400,960),(1300,960)],SIG,width=5); label(dr,'IO1 TX → RX',680,936,size=14,color=SIG,anchor='mm')
    wire(dr,[(400,1020),(1300,1020)],SIG,width=5); label(dr,'IO3 RX ← TX',680,996,size=14,color=SIG,anchor='mm')
    wire(dr,[(400,1080),(1300,1080)],SIG,width=5); label(dr,'EN → 复位',680,1056,size=14,color=SIG,anchor='mm')
    wire(dr,[(400,1140),(1300,1140)],SIG,width=5); label(dr,'IO0 拉低进入烧录',680,1116,size=14,color=SIG,anchor='mm')
    wire(dr,[(400,1200),(1300,1200)],V33,width=5); label(dr,'3.3V',680,1176,size=14,color=V33,anchor='mm')
    wire(dr,[(400,1260),(1300,1260)],GND,width=5); label(dr,'GND',680,1236,size=14,color=GND,anchor='mm')

    # legend
    rounded(dr,1300,1300,620,90,fill=(250,250,250),edge=(150,150,150),width=2)
    label(dr,'蓝/灰=信号，绿=I2C，橙=3.3V，黑=GND，红=5V',1320,1330,size=15,color=(60,60,60))
    label(dr,'烧录时 TX/RX 交叉对接；交叉线不相连',1320,1362,size=15,color=(60,60,60))
    label(dr,'面包板 + 杜邦线连接：模块插在面包板上，信号/电源用杜邦线连接。',70,1340,size=17,color=(120,120,120))

    img.save(path); print('saved',path)

diagram1(r'C:\Users\20320\Desktop\ESP RainMaker 云智能设备\图1_电源接线图.png')
diagram2(r'C:\Users\20320\Desktop\ESP RainMaker 云智能设备\图2_继电器控制电路图.png')
diagram3(r'C:\Users\20320\Desktop\ESP RainMaker 云智能设备\图3_外围设备接线图.png')
