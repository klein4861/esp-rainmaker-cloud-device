# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn

EA = '微软雅黑'
ASCII_FONT = 'Consolas'

def set_run(run, ea=EA, name='Calibri', size=11, bold=None, color=None, ascii_font=None):
    run.font.name = ascii_font or name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), ea)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color

def add_para(doc, text='', size=11, bold=False, color=None, italic=False, align=None,
             space_after=6, ea=EA, ascii_font=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    set_run(r, ea=ea, size=size, bold=bold, color=color, ascii_font=ascii_font)
    r.font.italic = italic
    return p

def add_bullet(doc, text, size=11, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    if level:
        p.paragraph_format.left_indent = Cm(0.75 + 0.6 * level)
    r = p.add_run(text)
    set_run(r, size=size)
    return p

def add_number(doc, text, size=11):
    p = doc.add_paragraph(style='List Number')
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run(r, size=size)
    return p

def add_heading(doc, text, level=1, color=None):
    p = doc.add_heading('', level=level)
    r = p.add_run(text)
    if color is None:
        color = RGBColor(0x1F, 0x4E, 0x79) if level <= 2 else RGBColor(0x2E, 0x74, 0xB5)
    set_run(r, ea=EA, size=(16 if level == 1 else 13 if level == 2 else 12), bold=True, color=color)
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(4)
    return p

def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.3)
    r = p.add_run(text)
    set_run(r, ea=EA, size=10, ascii_font=ASCII_FONT)
    return p

def add_table(doc, headers, rows, col_widths=None):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = 1
    # header
    for j, h in enumerate(headers):
        cell = t.cell(0, j)
        cell.text = ''
        p = cell.paragraphs[0]
        r = p.add_run(h)
        set_run(r, size=10, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        # shading
        tcPr = cell._tc.get_or_add_tcPr()
        shd = tcPr.makeelement(qn('w:shd'), {qn('w:val'): 'clear', qn('w:color'): 'auto', qn('w:fill'): 'D9E2F3'})
        tcPr.append(shd)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i + 1, j)
            cell.text = ''
            p = cell.paragraphs[0]
            r = p.add_run(str(val))
            set_run(r, size=10)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if col_widths:
        for j, w in enumerate(col_widths):
            for i in range(len(rows) + 1):
                t.cell(i, j).width = Cm(w)
    return t

def add_note(doc, text, title='提示'):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Cm(0.3)
    r = p.add_run('【' + title + '】' + text)
    set_run(r, size=10, bold=(title == '注意'))
    r.font.color.rgb = RGBColor(0xB0, 0x40, 0x00) if title == '注意' else RGBColor(0x1F, 0x4E, 0x79)
    return p

def add_pic(doc, path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    r.add_picture(path, width=Cm(16))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr = c.add_run(caption)
    set_run(cr, size=10, color=RGBColor(0x60, 0x60, 0x60))
    c.paragraph_format.space_before = Pt(2)
    c.paragraph_format.space_after = Pt(12)
    return p

def add_checkbox(doc, text):
    return add_bullet(doc, '□ ' + text)

doc = Document()

# page margins
for sec in doc.sections:
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

# ---------- Title ----------
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('面包板各接口详细接线方式')
set_run(r, size=22, bold=True, color=RGBColor(0x1F, 0x4E, 0x79))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('（手把手面包板插接指南 · 附接线检查表）')
set_run(r, size=14, color=RGBColor(0x40, 0x40, 0x40))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('适用方案：ESP RainMaker 智能开关 + 温度监测 ｜ 主控：WT32-ETH01（ESP32）｜ 供电：USB Type-C 5V')
set_run(r, size=11)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('2026-09-09')
set_run(r, size=10, color=RGBColor(0x80, 0x80, 0x80))

doc.add_paragraph()

# ================= 一 =================
add_heading(doc, '一、这份文档是做什么的？', 1)
add_para(doc, '这是一份“照着插就行”的面包板接线说明。它把面包板上每一个接口、每一个器件的引脚，从头到尾讲清楚：从哪里来、到哪里去、插在哪、要注意什么。')
add_para(doc, '阅读前请先记住 3 点约定：')
add_bullet(doc, '本文说的“连接”，指用杜邦线（或面包板内部铜片）把两个面包板孔位/引脚连通，无需焊接。')
add_bullet(doc, '文中“端子”指用来接外部线缆的螺丝接线端子（面包板建议用 2.54mm 端子块；BOM 说明按 5.08mm 2P），高压一侧务必做好绝缘。')
add_bullet(doc, 'BOM 里很多器件数量写的是 2（如继电器 2 个、传感器 2 个），那是备件/替换用的，面包板上每种只装 1 个。')

add_note(doc, '本文针对“面包板 + 杜邦线”的原型编写。器件引脚编号以数据手册为准，插接前请对一下丝印和引脚顺序，本文的编号是通用标准。', '提示')

doc.add_paragraph()
# ================= 二 =================
add_heading(doc, '二、先看整体：系统是怎么串起来的？', 1)
add_para(doc, '把整台设备拆开，其实只有三件事：', )
add_bullet(doc, '① 供电：USB-C 进来 5V → 再降成 3.3V，喂给控制芯片；继电器仍切换外部市电负载。')
add_bullet(doc, '② 控制：主控 ESP32 通过 GPIO 引脚，控制继电器开关、读温湿度、点灯、检测按键。')
add_bullet(doc, '③ 输出：继电器像“电闸”，接通/断开大功率负载（如电灯、风扇）。')

add_heading(doc, '整体接线框图', 2)
add_code(doc, '''
  【控制电源（USB-C 5V，安全）】
   USB-C VBUS ──► 5V 电源轨 ──► ETH01(VIN) ──► 板载3.3V ──► SHT30 / 上拉
                               ├─► 继电器线圈 A1 (+5V) ──► (续流二极管) ──► S8050 ──► GND
                               └─► WS2812 彩灯 VCC
   USB-C GND ──► 公共地 GND

  【负载电源（220V 高压，注意安全）】
   负载输入端子 L ──► 继电器 COM； 继电器 NO ──► 负载输出端子 L
   负载输入端子 N ──► 负载输出端子 N（零线直通）

  GPIO 信号：
   IO32 ──► 继电器驱动      IO33/IO4 ──► SHT30(I2C)
   IO5  ──► WS2812 彩灯       IO14 ──► 轻触按键
   IO1/IO3/IO0/EN ──► 烧录排针(接 CH340X)
''')
add_heading(doc, '直观接线总览图（彩色版）', 2)
add_para(doc, '下面三张图是“看图说话”版：图1 讲电源怎么来，图2 讲继电器怎么控制，图3 讲温湿度/彩灯/按键/烧录口怎么接。建议先看一遍，建立整体印象，再进入后面的逐节详解。')
add_pic(doc, '图1_电源接线图.png', '图1  电源接线图（USB-C 5V → 主控、继电器、彩灯；继电器切换交流负载）')
add_pic(doc, '图2_继电器控制电路图.png', '图2  继电器控制电路（IO32 → 1kΩ → 三极管 → 继电器线圈 + 续流二极管 → 负载）')
add_pic(doc, '图3_外围设备接线图.png', '图3  外围设备接线（SHT30 温湿度、WS2812 彩灯、轻触按键、CH340X 烧录口）')

add_para(doc, '看着复杂没关系，接下来一节一节插，每节只关注一个接口。')

doc.add_paragraph()
# ================= 三 =================
add_heading(doc, '三、器件“身份卡”——每个零件是干什么的', 1)
add_table(doc,
    ['器件', '作用', '接到哪里'], [
        ['面包板 MB-102（830 孔）', '实验底座，所有器件/模块插在上面', '红轨=5V 电源轨，蓝轨=GND 公共地'],
        ['杜邦线（公对公/公对母）', '面包板接线，替代焊接', '电源、信号、烧录口全部用它连接'],
        ['WT32-ETH01', '主控（ESP32），负责开关控制、读传感器、连 RainMaker 云', '+5V、GND、3.3V；各 GPIO'],
        ['USB Type-C 母座', '5V 供电输入', 'VBUS→5V、GND→地；CC1/CC2 经 5.1kΩ 下拉到 GND'],
        ['LM1117-3.3', '备用 3.3V 稳压（面包板用 ETH01 板载 3.3V 即可，此件作备件）', '可选：5V→3.3V'],
        ['SRD-05VDC-SL-C', '继电器，用小电流控制大功率通断', '线圈接 5V 及驱动三极管；触点接市电/负载'],
        ['S8050（NPN）', '三极管开关，放大电流去驱动继电器线圈', '基极接 1kΩ；发射极接 GND；集电极接线圈'],
        ['1N4007', '续流二极管，保护三极管不被线圈反电动势击穿', '反向并联在继电器线圈两端'],
        ['1kΩ 电阻', '限制三极管基极电流', '串联在 IO32 与三极管基极之间'],
        ['10kΩ 电阻（6 个）', 'I2C 上拉、按键上拉、偏置', 'SDA/SCL 上拉 3.3V、按键上拉 3.3V'],
        ['WS2812D-F5', '全彩状态灯（内带驱动芯片）', '5V、GND、数据线接 IO5'],
        ['轻触开关', '手动开/关、复位按键', '一端接 GPIO，一端接 GND（上拉 3.3V）'],
        ['SHT30-DIS', '温湿度传感器（I2C）', 'VCC=3.3V、GND、SCL、SDA'],
        ['5.08mm 2P 端子×2', '外部接线用', '1 个接交流负载输入，1 个接负载输出'],
        ['2.54mm 排针 1x4P', '烧录/串口排针', '连接 CH340X 调试器'],
        ['5.1kΩ 电阻（2 个）', 'USB-C CC 下拉电阻', 'CC1 与 CC2 各接一只到 GND'],
        ['交流负载保护（外部可选）', '负载端过流/浪涌保护', '在负载输入 L 上可外接匹配的保险丝/断路器'],
        ['100nF 瓷片 + 10uF 电解', '电源去耦、储能', '跨接在 5V 与 GND、3.3V 与 GND'],
    ], col_widths=[4.2, 5.2, 6.6])

add_note(doc, '把“每个器件本身有哪几个脚、每只脚叫什么”弄清楚，是接线的第一步。下面每节会专门讲清楚。', '思路')

doc.add_paragraph()
# ================= 四 =================
add_heading(doc, '四、电源接线：用 USB-C 把“电”供好', 1)
add_para(doc, '供电采用 USB Type-C：用一根 USB-C 线（接 5V 充电头/移动电源）即可得到 5V，不再需要 220V 降压模块。面包板用“USB-C 转 2.54mm 排针”的电源转接板，把 5V/GND 引到面包板两条电源轨，再用杜邦线分给各模块。正负极接错会烧器件。')
add_note(doc, '本装置不再用 220V 给控制板供电，也没有电池，所以没有“充电口”。USB-C 直接输入 5V，请使用【5V、建议≥1A】的 USB 充电头或移动电源。', '供电方式')

add_heading(doc, '4.1 USB-C 电源输入接口', 2)
add_para(doc, '把 USB-C 电源转接板接到 USB 充电线，它既是控制板的“电源入口”。面包板上建议用“USB-C 母座转 2.54mm 排针”的转接板，插到面包板电源轨，再用杜邦线引到各模块。')
add_table(doc,
    ['USB-C 引脚', '接到哪里', '说明'], [
        ['VBUS（5V）', '→ 5V 电源轨', '给 ETH01、继电器线圈、WS2812 供电'],
        ['GND', '→ 电源地（GND）', '整板共地'],
        ['CC1', '→ 5.1kΩ → GND', '让充电头识别为 USB 设备，输出 5V'],
        ['CC2', '→ 5.1kΩ → GND', '同上'],
        ['D+ / D-', '不接', '本装置只用供电，不做数据传输'],
    ], col_widths=[4.2, 6.0, 5.8])
add_para(doc, '插接要点：', bold=True)
add_number(doc, 'VBUS 用杜邦线引到 5V 电源轨，GND 引到公共地。')
add_number(doc, 'CC1、CC2 分别串一只 5.1kΩ 电阻后接到 GND（这是 USB-C 的“配件识别”下拉电阻，充电头看到就会输出 5V）；两只电阻直接插在面包板。')
add_number(doc, '用 USB-A 转 USB-C 线插上即可供电；若用 USB-C 转 USB-C 线，务必接好 CC1/CC2 下拉，否则可能不供电。')

add_heading(doc, '4.2 5V 电源轨', 2)
add_para(doc, 'USB-C 的 VBUS 就是 5V，把它连成一条“5V 电源轨”，分给：')
add_bullet(doc, 'WT32-ETH01 的 5V(VIN) 引脚。')
add_bullet(doc, '继电器线圈 A1（+5V）。')
add_bullet(doc, 'WS2812 彩灯的 VCC。')
add_bullet(doc, '（备用）LM1117 的输入，输出 3.3V。')
add_para(doc, '在 USB-C 的 VBUS 和 GND 之间跨接一只 10uF 电解电容（正极接 VBUS，负极接 GND）和一只 100nF 瓷片电容，用于稳定电源、滤除干扰。电解电容有正负极，别插反；直接插在面包板电源轨两侧即可。')

add_heading(doc, '4.3 3.3V 小电源（给传感器 / 上拉电阻用）', 2)
add_para(doc, 'WT32-ETH01 板载一颗 3.3V 稳压器，它的 3.3V 引脚会对外输出稳定的 3.3V。推荐直接用它，最省事。')
add_bullet(doc, '从 ETH01 的 3.3V 引脚引出一根线，作为“3.3V 电源轨”。')
add_bullet(doc, '3.3V 电源轨接到：SHT30 的 VCC、I2C 上拉电阻、按键上拉电阻。')
add_bullet(doc, '如不用 ETH01 板载 3.3V，可用备用 LM1117：5V→输入脚、GND→地、输出脚→3.3V 电源轨（与上面二选一，不要同时接）。')

add_heading(doc, '4.4 电源去耦电容', 2)
add_table(doc,
    ['电容', '跨接位置', '作用'], [
        ['10uF 电解 + 100nF 瓷片', '5V 与 GND 之间（USB-C VBUS 附近）', '滤除 5V 高频/纹波'],
        ['10uF 电解 + 100nF 瓷片', 'ETH01 的 5V(VIN) 引脚附近', '给主控供电储能'],
        ['10uF 电解 + 100nF 瓷片', '3.3V 与 GND 之间', '给传感器供电去耦'],
    ], col_widths=[4.4, 6.0, 5.6])
add_note(doc, '所有 GND（电源地、各器件地、烧录口地）最终连到一个公共地，整板共地非常重要。', '注意')

doc.add_paragraph()
# ================= 五 =================
add_heading(doc, '五、主控接口：WT32-ETH01 怎么接', 1)
add_para(doc, 'WT32-ETH01 是一块“集成以太网口”的 ESP32 开发板，自带 RJ45。它的引脚很多，但很多被以太网、Flash、启动配置占用了，不是每个脚都能乱接。')

add_heading(doc, '5.1 必须先避开的脚（重要）', 2)
add_table(doc,
    ['引脚', '为什么不能用'], [
        ['IO13、IO18、IO19、IO21、IO22、IO23、IO25、IO26、IO27', '被板上以太网 LAN8720 占用'],
        ['IO16、IO0', '以太网时钟信号；IO0 还用于下载模式，不能当普通脚用'],
        ['IO6～IO11', '内部 Flash，不可用'],
        ['IO12', '上电被拉高会无法启动，别用'],
        ['IO35、IO36、IO39', '只能输入、不能输出'],
        ['IO2', '与下载模式有关，面包板上保留不用'],
    ], col_widths=[4.6, 11.4])

add_heading(doc, '5.2 本方案使用的 GPIO 总览', 2)
add_table(doc,
    ['GPIO', '用途', '连接到'], [
        ['IO32', '继电器控制（输出）', '→ 1kΩ 电阻 → S8050 基极'],
        ['IO33', 'SHT30 数据 SDA（I2C）', '→ SHT30 SDA（另接 10kΩ 上拉 3.3V）'],
        ['IO4', 'SHT30 时钟 SCL（I2C）', '→ SHT30 SCL（另接 10kΩ 上拉 3.3V）'],
        ['IO5', 'WS2812 彩灯数据', '→ WS2812 DIN'],
        ['IO14', '轻触按键（输入，上拉）', '→ 按键一端（按键另一端接 GND）'],
        ['IO17', '板载 LED（保留）', '板子自带，不额外接线'],
        ['IO1 / IO3', '串口 TX / RX', '→ 烧录排针（接 CH340X）'],
        ['IO0 / EN', '烧录模式/复位', '→ 烧录排针（接 CH340X）'],
        ['3.3V / 5V / GND', '电源', '→ 电源轨'],
    ], col_widths=[3.0, 6.6, 6.4])

add_heading(doc, '5.3 ETH01 供电连接', 2)
add_bullet(doc, '5V(VIN) 引脚 → 接 5V 电源轨（来自 USB-C 的 VBUS）。')
add_bullet(doc, 'GND 引脚 → 接公共地。')
add_bullet(doc, '3.3V 引脚 → 接 3.3V 电源轨（供外围传感器）。')
add_para(doc, 'RJ45 网口、板载稳压、以及以太网相关引脚，板子出厂已做好，无需额外接线。')

doc.add_paragraph()
# ================= 六 =================
add_heading(doc, '六、继电器控制接口：把电灯/设备“开和关”', 1)
add_para(doc, '继电器是“小电流控制大电流”的开关。用 ESP32 的一个 GPIO（这里用 IO32）通过三极管去驱动继电器线圈。')

add_heading(doc, '6.1 接线原理', 2)
add_code(doc, '''
   IO32 ──► 1kΩ ──► S8050 基极(B)
                      │
   +5V ──► 线圈正极(A1) ──► 1N4007（阴极朝+5V）
   GND ◄── S8050 发射极(E)
   线圈负极(A2) ──► S8050 集电极(C) ──► 1N4007 阳极
''')

add_heading(doc, '6.2 分步插接', 2)
add_number(doc, '把 1kΩ 电阻一端插到 IO32（用杜邦线/面包板），另一端插到 S8050 的基极（B 脚）。')
add_number(doc, 'S8050 发射极（E）插到 GND（三极管平面对着自己，从左到右通常是 E、B、C，请对丝印）。')
add_number(doc, 'S8050 集电极（C）插到继电器线圈的“负极”脚（A2）。')
add_number(doc, '继电器线圈的“正极”脚（A1）接到 +5V。')
add_number(doc, '把 1N4007 反向并联在线圈两端：阴极（带白环的一端）接 +5V 侧，阳极接三极管集电极侧。')

add_heading(doc, '6.3 SRD-05VDC-SL-C 继电器引脚', 2)
add_table(doc,
    ['引脚', '名称', '接线'], [
        ['1 / 5', '线圈（A1、A2）', 'A1→+5V，A2→三极管集电极'],
        ['2', 'COM 公共端', '接交流负载输入端子 L'],
        ['3', 'NC 常闭', '不用可空（默认接通）'],
        ['4', 'NO 常开', '接负载输出端子 L'],
    ], col_widths=[2.8, 4.6, 8.6])
add_note(doc, '线圈两端必须接对极性无关紧要（直流线圈不分正负），但续流二极管方向必须正确：阴极朝 +5V、阳极朝三极管，接反会烧管。', '注意')
add_note(doc, '要让“继电器断开时负载也断开”，应把负载输入火线接到 COM、负载火线接到 NO，这样继电器不通电时负载灯是灭的。', '思路')

doc.add_paragraph()
# ================= 七 =================
add_heading(doc, '七、轻触按键接口：手动开关 / 复位', 1)
add_para(doc, '按键用于本地手动开/关设备，或触发配网/复位。采用“上拉 + 按到 GND”的方式：平时按键让 GPIO 为高电平，按下后变成低电平，程序检测到低电平就动作。')
add_number(doc, '取一只 10kΩ 电阻，一端接 3.3V，另一端接到 GPIO（IO14）。')
add_number(doc, '把 IO14 引到轻触开关的一个脚。')
add_number(doc, '轻触开关的另一个脚接到 GND。')
add_number(doc, '轻触开关（6x6x5）有 4 个脚，同一侧两脚是连通的，用其中任意一对即可。')
add_code(doc, '''
   IO14 ──┬── 10kΩ ──► 3.3V   （上拉）
          │
        按键 ──► GND
''')
add_note(doc, 'IO14 上电时可能有一条短脉冲，对按键读取无影响；但上电那瞬间尽量不要按住按键。', '注意')

doc.add_paragraph()
# ================= 八 =================
add_heading(doc, '八、温湿度传感器 SHT30（I2C 接口）', 1)
add_para(doc, 'SHT30 用 I2C 总线通信，只需要两根信号线（SCL、SDA）加电源。因为 I2C 是“开漏”结构，必须在 SDA、SCL 上各接一只 10kΩ 上拉电阻到 3.3V。')
add_para(doc, '接线：', bold=True)
add_table(doc,
    ['SHT30 引脚', '接到哪里'], [
        ['VDD（供电）', '3.3V 电源轨'],
        ['VSS（地）', 'GND'],
        ['SCL（时钟）', 'IO4（同时 10kΩ 上拉到 3.3V）'],
        ['SDA（数据）', 'IO33（同时 10kΩ 上拉到 3.3V）'],
        ['ADDR（地址）', '接 GND（默认地址 0x44）或接 VDD（0x45）'],
    ], col_widths=[4.6, 11.4])
add_code(doc, '''
   IO4 ──► SCL       ┬──10kΩ──► 3.3V
   IO33 ──► SDA      ┬──10kΩ──► 3.3V
   3.3V ──► VDD     GND ──► VSS / ADDR
''')
add_note(doc, 'SHT30 是 DFN-8 贴片，很难手焊，强烈建议买带排针的模块（一般 4 脚：VCC/GND/SCL/SDA），直接插到面包板、按模块丝印接即可。', '建议')

doc.add_paragraph()
# ================= 九 =================
add_heading(doc, '九、WS2812 彩灯接口（状态指示灯）', 1)
add_para(doc, 'WS2812 是一颗带驱动芯片的全彩灯，只需一根数据线就能控制颜色和亮度，用来做“设备状态/配网进度”指示。')
add_para(doc, '接线：', bold=True)
add_table(doc,
    ['WS2812 引脚', '接到哪里'], [
        ['VCC（电源）', '5V 电源轨（彩灯需要 4.5~5.5V）'],
        ['GND（地）', 'GND'],
        ['DIN（数据输入）', 'IO5（建议串一只 330Ω 电阻）'],
        ['DOUT（数据输出）', '单灯不接；若多灯级联则接到下一颗 DIN'],
    ], col_widths=[4.6, 11.4])
add_code(doc, '''
   IO5 ──(330Ω)──► DIN
   5V ──► VCC    GND ──► GND
   DOUT ──► 悬空（单灯不用）
''')
add_note(doc, '彩灯用 5V 供电更亮更稳定；但 ESP32 的 IO 是 3.3V，直接驱动 5V 供电的灯在极限情况下可能偶发不亮。若出现色彩偏暗/不稳，可在 DIN 上串一只 330Ω 电阻（改善波形），或为彩灯单独用一个 3.3V 供电（亮度略降）。', '注意')

doc.add_paragraph()
# ================= 十 =================
add_heading(doc, '十、烧录 / 串口调试接口（连接 CH340X）', 1)
add_para(doc, 'WT32-ETH01 没有板载 USB 口，需要用外置的 CH340X（USB-TTL）调试器来下载固件和看日志。它通过 4 根杜邦线与主控相连。')
add_para(doc, '用 4 根杜邦线（公/母均可）连接 ETH01 与 CH340X：')
add_table(doc,
    ['排针/主控', '接 CH340X 的哪只脚', '说明'], [
        ['GND', 'GND', '电源地'],
        ['3.3V', '3.3V / VCC', '给调试器供电（若调试器有独立供电可省略）'],
        ['EN', 'EN 或 RST', '复位脚'],
        ['IO0', 'DTR 或手动拉低', '拉低进入下载模式'],
        ['IO1（TX）', 'RX', '主控发送 → 调试器接收'],
        ['IO3（RX）', 'TX', '调试器发送 → 主控接收'],
    ], col_widths=[4.6, 5.4, 6.0])
add_note(doc, '烧录时：先按住 IO0（或让 DTR 自动拉低）再上电/复位，即可进入下载模式；烧录完成后松开 IO0 并复位。具体可查阅 CH340X 使用说明。', '注意')
add_para(doc, '接线简图：')
add_code(doc, '''
   ETH01             CH340X
   IO1(TX)  ───►    RX
   IO3(RX)  ───►    TX
   EN       ───►    EN/RST
   IO0      ───►    DTR(或手动)
   3.3V     ───►    VCC
   GND      ───►    GND
''')

doc.add_paragraph()
# ================= 十一 =================
add_heading(doc, '十一、负载输出接口（AC OUT）', 1)
add_para(doc, '控制板由 USB-C 供 5V，而继电器触点仍用来接通/断开外部的 220V 交流负载（如电灯、风扇）。所以负载一侧仍是市电，要注意安全。')
add_para(doc, '负载接口用 2.54mm 螺丝端子块（或继电器模块自带端子）接线：', bold=True)
add_table(doc,
    ['端子', '接到哪里', '说明'], [
        ['端子①-1（L 进）', '继电器 COM（常开端）', '从墙电引入的负载火线'],
        ['端子①-2（N 进）', '直通到端子②-2（N 出）', '零线直通'],
        ['端子②-1（L 出）', '继电器 NO（常开端）', '继电器吸合时负载才有电'],
        ['端子②-2（N 出）', '与端子①-2 同源（零线）', '零线直通'],
    ], col_widths=[4.2, 6.0, 5.8])
add_note(doc, '这样接，继电器不通电时负载断电，继电器吸合时负载得电。如果你需要“常关→通电才断开”的设备，请把负载 L 接入 NC（常闭）脚。', '注意')
add_note(doc, '控制板不再自带 220V 降压，但继电器触点仍承载 10A/250VAC，负载端子一侧为高压。建议在负载线路上外接合适的保险丝/断路器（或 RCBO），并确保线径≥1.5mm²。', '安全')

doc.add_paragraph()
# ================= 十二 =================
add_heading(doc, '十二、插接前 / 插接后检查表', 1)
add_para(doc, '插接前先把整个面包板检查一遍，插完再复查一遍，能避免大部分问题。', bold=True)
add_heading(doc, '插接前检查', 2)
add_checkbox(doc, '所有器件外型、引脚数、丝印方向对得上；面包板孔位接触牢固。')
add_checkbox(doc, '负载输入/输出端子与继电器触点行程清晰，不会短路。')
add_checkbox(doc, 'USB-C 的 VBUS/GND 接对；CC1、CC2 各接 5.1kΩ 下拉到 GND。')
add_checkbox(doc, '三极管 E/B/C 方向、二极管阴极朝向、电解电容正负极都核对过。')
add_heading(doc, '插接后检查', 2)
add_checkbox(doc, '用万用表“通断档”核对各接口是否与本文一致。')
add_checkbox(doc, '先不接交流负载，用 USB 供 5V，量 5V、3.3V 对 GND 无短路。')
add_checkbox(doc, '继电器线圈两端、续流二极管方向正确。')
add_checkbox(doc, 'I2C 上拉——SDA、SCL 各接 10kΩ 到 3.3V。')
add_checkbox(doc, '烧录排针与 CH340X 的 TX/RX 交叉接对（TX→RX、RX→TX）。')
add_checkbox(doc, '所有共地点（电源地、器件地、烧录口地）连到同一个 GND。')
add_checkbox(doc, '首次上电用 USB 5V，确认主控正常后再接交流负载。')

doc.add_paragraph()
# ================= 十三 =================
add_heading(doc, '十三、重要安全警告（必读）', 1)
add_bullet(doc, '控制板用 USB-C 的 5V，是安全电压；但继电器触点切换的【负载端子一侧仍是 220V】，接线、插线、调试前必须断开负载电源。')
add_bullet(doc, '不要在手湿或未断电时触碰负载端子、继电器触点等高压部位。')
add_bullet(doc, '负载侧的过流/漏电保护（如断路器、RCBO）请务必保留，不要省略。')
add_bullet(doc, '继电器线圈的续流二极管方向不可接反（阴极朝 +5V，阳极朝三极管）。')
add_bullet(doc, 'USB-C 请用 5V、建议≥1A 的电源；不要用快充头的高压档，也不要接 9V/12V。')
add_bullet(doc, '首次上电先不接交流负载，用 USB 供 5V，确认主控正常后再接入负载。')
add_bullet(doc, '本资料仅供学习参考，实际制作请由具备安全知识的人完成，并遵守当地电气规范。')

doc.add_paragraph()
# ================= 十四 =================
add_heading(doc, '十四、做出来后怎么展示成果？需要屏幕吗？', 1)
add_para(doc, '这块板子不需要专门的屏幕。它是一款“联网智能开关 + 温度监测”，成果主要通过手机 App 和板上的彩灯来展示，本地也能用串口日志观察。')
add_table(doc,
    ['展示方式', '需要什么', '能看到什么'], [
        ['手机 App（ESP RainMaker）', 'Wi-Fi + 已配网设备', '开关状态、温度/湿度，远程开/关'],
        ['板上 WS2812 彩灯', '已接好彩灯', '配网中、已联网、开关状态等指示'],
        ['电脑串口日志', 'CH340X 烧录器 + 串口助手', '启动日志、配网状态、传感器读数'],
        ['（可选）小 OLED 屏幕', 'SSD1306 等 I2C 屏', '本地直接显示温度/湿度/开关状态'],
    ], col_widths=[4.6, 5.4, 6.0])
add_note(doc, '演示流程建议：① 用 CH340X 烧录固件 → ② 接 USB-C 供 5V → ③ 手机 App 配网 → ④ App 里控制开关、看温湿度 → ⑤ 接交流负载验证继电器通断。演示负载请用安全的灯泡/风扇等，并注意 220V 安全。', '演示流程')

# ================= 附录 A =================
add_heading(doc, '附录 A：GPIO 分配速查表', 1)
add_table(doc,
    ['GPIO', '功能', '电气方向', '所接器件/位置'], [
        ['IO32', '继电器控制', '输出', '1kΩ → S8050 基极'],
        ['IO33', 'I2C SDA', '双向（开漏）', 'SHT30 SDA + 10kΩ 上拉'],
        ['IO4', 'I2C SCL', '输出（开漏）', 'SHT30 SCL + 10kΩ 上拉'],
        ['IO5', 'WS2812 数据', '输出', '330Ω → WS2812 DIN'],
        ['IO14', '轻触按键', '输入', '10kΩ 上拉 + 按键到 GND'],
        ['IO1', 'UART TX', '输出', 'CH340X RX'],
        ['IO3', 'UART RX', '输入', 'CH340X TX'],
        ['IO0', '烧录模式', '输入', 'CH340X DTR / 手动拉低'],
        ['EN', '复位', '输入', 'CH340X EN/RST'],
        ['IO17', '板载 LED', '输出（低有效）', '板载，不额外接'],
    ], col_widths=[3.0, 4.2, 4.6, 4.2])

doc.add_paragraph()
# ================= 附录 B =================
add_heading(doc, '附录 B：关键器件引脚速查', 1)
add_table(doc,
    ['器件', '引脚', '接到哪里'], [
        ['S8050', 'E（发射极）', 'GND'],
        ['S8050', 'B（基极）', '1kΩ → IO32'],
        ['S8050', 'C（集电极）', '继电器线圈负极'],
        ['1N4007', '阴极（带环）', '继电器线圈 +5V 侧'],
        ['1N4007', '阳极', '继电器线圈负极/三极管集电极'],
        ['USB-C 母座', 'VBUS', '→ 5V 电源轨'],
        ['USB-C 母座', 'GND', '→ 电源地（GND）'],
        ['USB-C 母座', 'CC1 / CC2', '各自经 5.1kΩ 下拉到 GND'],
        ['5.1kΩ 电阻', 'CC 下拉', 'USB-C CC1/CC2 → GND'],
        ['SRD 继电器', '1/5 线圈', '+5V、三极管'],
        ['SRD 继电器', '2 COM / 3 NC / 4 NO', '负载输入 L / 空 / 负载输出 L'],
        ['WS2812', 'DIN / DOUT', 'IO5 / 悬空'],
        ['SHT30 模块', 'VCC / GND / SCL / SDA', '3.3V / GND / IO4 / IO33'],
    ], col_widths=[3.4, 6.0, 6.6])

doc.add_paragraph()
# ================= 附录 C =================
add_heading(doc, '附录 C：常见问题速查', 1)
add_table(doc,
    ['现象', '可能原因', '怎么查'], [
        ['上电主控不启动', 'IO12/IO0/IO15 被外部拉高；USB 供电不足', '检查是否有引脚被上拉、换 ≥5V/1A 的 USB 电源'],
        ['继电器不动作', 'IO32 没输出；三极管方向错；续流管接反', '用万用表量三极管 B/C 电平'],
        ['继电器经常误动作', '未接续流二极管，或地线没共地', '检查 1N4007 方向、共地'],
        ['温湿度读不到', 'I2C 上拉缺失/地址不对；接线错', '量 SDA/SCL 是否上拉，检查 ADDR'],
        ['彩灯不亮/偏暗', 'USB 供电不足或数据线电平边缘', '换 ≥5V/1A 供电，数据线串 330Ω'],
        ['烧录失败', 'TX/RX 接反；没拉低 IO0', '交叉接对 TX/RX，确保 IO0 拉低'],
        ['整板电流异常偏大', '有短路；VBUS 接反', '断电，用万用表查 5V/3.3V 对地'],
        ['插上 USB-C 没电', 'CC 下拉缺失／用了 C-C 线', 'CC1、CC2 各接 5.1kΩ 到 GND'],
    ], col_widths=[3.8, 6.2, 6.0])

doc.add_paragraph()
add_note(doc, '以上接线以“单路智能开关 + 温度监测”为基准。如需扩展多路继电器或更多传感器，请按相同的 GPIO 选用策略（避开以太网占用脚、避开 IO12）继续分配。', '结束语')

out0 = r'C:\Users\20320\Desktop\ESP RainMaker 云智能设备\面包板各接口详细接线方式.docx'
out1 = r'C:\Users\20320\Desktop\ESP RainMaker 云智能设备\面包板各接口详细接线方式_更新版.docx'
try:
    doc.save(out0); out = out0
except PermissionError:
    doc.save(out1); out = out1
print('SAVED:', out)
