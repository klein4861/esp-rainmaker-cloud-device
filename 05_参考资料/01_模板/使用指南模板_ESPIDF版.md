# [项目名称] 使用指南（ESP-IDF 版）

---

## 项目简介

本项目复刻自 [原项目名称](原项目链接)，基于 ESP32 + ESP-IDF 实现 [核心功能]。

---

## 开发环境版本信息

| 项目 | 版本 | 备注 |
|-----|------|------|
| ESP-IDF | **v5.1.2** | 必须使用此版本或更高（v5.1.x），不可用 v4.x |
| ESP32 芯片/开发板 | ESP32-D0WD-V3 (revision 3) | 通过 `esptool.py chip_id` 查看 |
| 操作系统 | Windows 11 / Ubuntu 22.04 / macOS 13 | |

### 组件库版本

| 组件（Component） | 版本 | 来源 | 用途 |
|------------------|------|------|------|
| espressif/ssd1306 | **v1.0.5** | [IDF Component Registry](https://components.espressif.com/) | SSD1306 OLED 驱动 |
| espressif/button | **v3.2.0** | 同上 | 按键驱动（消抖 + 长按/短按识别） |
| espressif/led_strip | **v2.5.3** | 同上 | WS2812 可编程 LED 控制 |
| lvgl/lvgl | **v8.3.10** | 同上 | 图形界面库 |
| [你自定义的组件] | v1.0.0 | `components/xxx/` | [用途说明] |

> **注意**：组件版本之间可能存在 API 不兼容，升级/降级前查阅各组件的 CHANGELOG。

---

## 硬件清单

| 元件 | 型号/规格 | 数量 | 备注 |
|-----|----------|------|------|
| 主控 | ESP32-DevKitC V4 | 1 | 确保是官方或兼容开发板 |
| 显示屏 | SSD1306 0.96寸 OLED (128×64) | 1 | I2C 接口，地址 0x3C |
| 传感器 | DHT22 (AM2302) | 1 | 单总线接口 |
| 其他 | 杜邦线、面包板 | 若干 | |

---

## 引脚连接

| ESP32 引脚 | 外设 | 说明 |
|-----------|------|------|
| GPIO 21 | OLED SDA | I2C 数据 |
| GPIO 22 | OLED SCL | I2C 时钟 |
| GPIO 15 | DHT22 DATA | 上拉 4.7kΩ 电阻到 3.3V |
| 3.3V | VCC（各外设） | **不要用 5V 供电 I2C 设备** |
| GND | GND | 共地 |

---

## 项目配置

```bash
# 打开 menuconfig 图形化配置界面
idf.py menuconfig
```

需要检查和修改的常见配置项：

| 配置路径 | 设置值 | 说明 |
|---------|--------|------|
| `Serial flasher config` → `Flash size` | 4 MB | 根据开发板实际 Flash 大小选择 |
| `Component config` → `I2C` → `I2C0` | 启用 | |
| `Component config` → `Wi-Fi` → `WiFi SSID` | 你的 Wi-Fi 名 | 如果项目用到 Wi-Fi |

> 如果项目提供了 `sdkconfig.defaults` 文件，默认配置已写入，menuconfig 只需确认即可。

---

## 编译与烧录

```bash
# 1. 设置目标芯片（仅首次需要）
idf.py set-target esp32

# 2. 编译
idf.py build

# 3. 烧录（自动检测串口）
idf.py -p /dev/ttyUSB0 flash        # Linux
idf.py -p COM3 flash                 # Windows

# 4. 打开串口监视器（Ctrl+] 退出）
idf.py -p /dev/ttyUSB0 monitor       # Linux
idf.py -p COM3 monitor               # Windows

# 一步到位（编译 + 烧录 + 监视）
idf.py -p COM3 build flash monitor
```

### 烧录失败排查

**报错：** `A fatal error occurred: Failed to connect to ESP32: No serial data received.`

**解决步骤：**
1. 按住开发板 **BOOT** 键不放
2. 执行 `idf.py -p COM3 flash`
3. 等终端出现 `Connecting........` 时松开 BOOT 键

如果仍然失败：
- 检查 USB 线是否数据线（很多 Micro-USB 线只能充电）
- 检查设备管理器中 COM 口号是否正确
- 检查是否已安装 CH340 / CP2102 驱动

---

## 使用说明

### 首次上电

1. USB 连接 ESP32 到电源（电脑 USB 口或 5V 充电头均可）
2. 等待 OLED 屏幕亮起，显示启动画面
3. [描述设备启动后的状态和默认行为]

### 操作方式

| 操作 | 效果 |
|-----|------|
| 短按 GPIO 0 (BOOT) | 切换显示页面 |
| 长按 GPIO 0 3 秒 | 进入/退出设置模式 |
| | |

### 功能说明

#### 功能 1：[名称]

- [功能描述]
- [使用方式]

#### 功能 2：[名称]

- [功能描述]
- [使用方式]

---

## 项目目录结构

```
.
├── CMakeLists.txt              # 顶层 CMake（项目名 + 组件路径）
├── main/
│   ├── CMakeLists.txt          # 主组件 CMake（源文件 + 依赖）
│   ├── main.c                  # 入口：app_main()
│   ├── idf_component.yml       # 组件依赖声明
│   └── ...
├── components/
│   ├── display/                # 自定义组件：显示驱动
│   │   ├── CMakeLists.txt
│   │   ├── display.c
│   │   └── include/
│   │       └── display.h
│   └── sensor/                 # 自定义组件：传感器驱动
│       ├── CMakeLists.txt
│       ├── sensor.c
│       └── include/
│           └── sensor.h
├── managed_components/         # 自动下载的组件库（由 idf.py reconfigure 生成，勿手动修改）
├── sdkconfig                   # 项目配置（menuconfig 生成）
├── sdkconfig.defaults          # 默认配置值（可提交到 git）
├── partitions.csv              # 分区表（默认或自定义）
└── README.md
```

---

## 常见问题 (FAQ)

### Q: 烧录失败：`A fatal error occurred: Failed to connect to ESP32`

**A:** 按住 BOOT 键烧录，见上文"烧录失败排查"。

### Q: `idf.py build` 报错 `No module named 'xxx'`

**A:** 缺少 Python 依赖。运行：
```bash
pip install -r ~/esp/esp-idf-v5.1.2/requirements.txt
```

### Q: 组件下载失败或编译找不到组件头文件

**A:** 检查 `main/idf_component.yml` 中版本号是否正确，然后重新拉取：
```bash
idf.py reconfigure
```

### Q: OLED 屏幕不亮

**A:** 逐项排查：
1. 万用表测 3.3V 供电是否正常
2. I2C 接线 SDA/SCL 是否接反
3. 运行 `idf.py menuconfig` 确认 I2C 已启用
4. I2C 地址是否正确（常见 0x3C，部分模块是 0x3D）：
   ```bash
   # 用 i2c-tools 扫描 I2C 地址确认设备存在
   ```

---

## 参考资料

| 资料 | 链接 |
|-----|------|
| ESP-IDF 编程指南 (v5.1) | https://docs.espressif.com/projects/esp-idf/zh_CN/v5.1/esp32/ |
| IDF 组件库 | https://components.espressif.com/ |
| 原项目源码 | [链接] |
| | |

---

## 许可证

本项目基于原项目的 [MIT / Apache-2.0 / GPL-3.0] 许可证进行复刻和修改。

---

*提交前请删除本行及所有 `>` 开头的注释行。*
