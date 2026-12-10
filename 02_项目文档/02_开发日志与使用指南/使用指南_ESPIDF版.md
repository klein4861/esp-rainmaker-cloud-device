# ESP RainMaker 云智能设备 使用指南（ESP-IDF 版）

---

## 项目简介

本项目复刻自 [ESP RainMaker 官方示例](https://github.com/espressif/esp-rainmaker)（主要参考 `examples/ethernet_switch`），基于 **WT32-ETH01（ESP32 + LAN8720A 以太网）** 与 **ESP-IDF** 实现一台接入乐鑫云平台的智能开关，并新增单总线温湿度监测。

本文档面向**需要自己编译、烧录、修改固件的开发者**。只想开箱使用请参阅《使用指南.md》。

---

## 开发环境版本信息

| 项目 | 版本 | 备注 |
|-----|------|------|
| ESP-IDF | **v6.1** | 已验证版本，不建议直接降级到 v5.x（部分 API 有差异） |
| 目标芯片 | `esp32` | ESP32-D0WD-V3，通过 `idf.py set-target esp32` 设置 |
| 芯片版本 | ESP32-D0WD (revision v1.1) | 4 MB Flash，无 PSRAM |
| 操作系统 | Windows 11 | 本项目在 Windows 下开发，构建路径**不能含中文** |
| 编译器 | xtensa-esp-elf-gcc | 由 ESP-IDF 工具链安装器提供 |
| 编辑器 | VS Code + ESP-IDF 扩展 | 也可使用命令行 |
| 烧录器 | CH340X USB-TTL | 本项目**无自动复位电路**，需手动进下载模式 |

### 组件库版本

| 组件 | 版本 | 来源 | 用途 |
|-----|------|------|------|
| espressif/esp_rainmaker | `>=1.0`（本地 `override_path`） | 本地 `01_项目源码/esp-rainmaker-master` | 云端代理核心 |
| espressif/led_indicator | `^2.0.0` | 同上 | 状态灯（本版未接灯珠，代码保留条件编译） |
| espressif/rmaker_app_network | 本地 | `examples/common/rmaker_app_network/` | Wi-Fi 配网 |
| espressif/rmaker_app_insights | 本地 | `examples/common/rmaker_app_insights/` | 诊断（默认未启用） |
| `app_ethernet` | 项目内 | `components/app_ethernet/` | WT32-ETH01 以太网封装 |

> **注意**：`esp_rainmaker` 与几个 `rmaker_app_*` 组件通过 `main/idf_component.yml` 里的 `override_path` 指向本地仓库，因此**本机必须有 `esp-rainmaker-master` 仓库，且与项目目录的相对位置保持不变**。

---

## 硬件清单

| 元件 | 型号/规格 | 数量 | 备注 |
|-----|----------|------|------|
| 主控 | WT32-ETH01 V1.4 | 1 | ESP32-D0WD-V3 + LAN8720A |
| 温湿度传感器 | DHT11 模块（3 针） | 1 | 模块自带上拉；驱动同时兼容 DHT22 |
| 继电器模块 | 2 路 SRD-05VDC-SL-C | 1 | 低电平触发 |
| 烧录器 | CH340X USB-TTL | 1 | |
| 其他 | 面包板、杜邦线 | 若干 | |

---

## 引脚连接

| 板子丝印 | GPIO | 外设 | 说明 |
|---------|------|------|------|
| `CFG` | GPIO32 | 继电器 `IN1` | 低电平触发 |
| `IO4` | GPIO4 | DHT11 `DATA` | 单总线 |
| `3V3` | — | DHT11 `VCC` | |
| `5V` | — | 继电器 `DC+` | |
| `GND` | — | 各模块地 | 共地 |
| `TX0` / `RX0` | GPIO1 / GPIO3 | CH340 `RX` / `TX` | 串口，115200 8N1 |
| `IO0` | GPIO0 | — | RMII 时钟；烧录时短接 GND |

**被以太网独占、不可他用**：GPIO0、GPIO16（板内 PHY 电源）、GPIO18（MDIO）、GPIO23（MDC）、GPIO19/21/22/25/26/27（RMII 数据线）。

> 特别注意 **GPIO16 没有引出到排针**：它是板载 LAN8720A 的电源使能，必须由固件在以太网初始化前拉高（已在 `app_ethernet.c` 中实现）。

---

## 项目配置

```bash
idf.py menuconfig
```

需要确认的关键配置项（均位于 `Example Configuration` 菜单下）：

| 配置项 | 当前值 | 说明 |
|-------|--------|------|
| `Output GPIO` | **32** | 继电器信号脚 |
| `Output is active low` | **y** | 低电平触发继电器；高电平模块改为 `n` |
| `Sensor DATA GPIO` | **4** | DHT11 数据脚 |
| `Sensor report interval` | **30** | 上报周期（秒） |
| `Enable Wi-Fi Support` | **y** | BLE 辅助 Claim 需要 Wi-Fi 与蓝牙 |
| `Local Control PoP` | `abcd1234` | 本地控制密码 |

以太网相关配置（`Example Configuration` → Ethernet）：

| 配置项 | 当前值 |
|-------|--------|
| PHY interface | RMII |
| RMII clock mode | Input（`EMAC_CLK_EXT_IN`） |
| RMII clock GPIO | 0 |
| MDC GPIO / MDIO GPIO | 23 / 18 |
| PHY address | 1 |
| PHY reset GPIO | -1（无硬件复位脚） |

`sdkconfig.defaults` 里已经写好了上述值，`menuconfig` 一般只需确认。

时间同步相关配置（`Component config` → `ESP RainMaker` → `Time Sync`）：

| 配置项 | 当前值 | 说明 |
|-------|--------|------|
| `ESP RainMaker SNTP Server Name` | `ntp.aliyun.com` | 对时服务器；默认值 `pool.ntp.org` 在国内经常超时，故改掉 |

> **为什么需要对时**：温度与湿度**两个参数都**带有 `PROP_FLAG_TIME_SERIES` 属性，上报“时间序列数据”（手机 App 里的历史曲线）前需要有有效的系统时间。
> `main/app_main.c` 里的 `enable_time_sync` 已置为 `true`，设备联网后会自动通过 SNTP 对时，实测在联网后 6 ~ 33 秒不等（取决于网络快慢）打印 `SNTP Synchronised.`。
> 对时完成前的那一次上报会被自动跳过，日志里不会再打印错误。`main/app_sensor.c` 的上报任务还会先等 `esp_rmaker_time_check()` 通过再发第一帧，等待上限 180 秒 —— 即使时间服务器不可达，传感器也不会停摆。

---

## 编译与烧录

### 1. 激活 ESP-IDF 环境

```powershell
# PowerShell 中激活 IDF 环境（路径按本机实际情况调整）
$env:IDF_PATH = "C:\esp\v6.1\esp-idf"
& "C:\Espressif\python_env\idf6.1_py3.11_env\Scripts\python.exe" "$env:IDF_PATH\tools\activate.py" --export
```

### 2. 设置目标芯片与编译

```bash
cd D:\Projects\my_rmaker_device
idf.py set-target esp32      # 仅首次或切换芯片时需要
idf.py build                 # 编译
```

编译产物：`build/my_rmaker_device.bin`（约 1.61 MB，OTA 分区余量约 14%）。

### 3. 烧录（重点）

本项目使用**普通 USB-TTL（CH340）**，没有自动复位电路，因此 **`idf.py flash` 常见的自动复位方式不可用**，必须手动进入下载模式：

1. 把板子 `IO0` 短接到 `GND`
2. 断电，再重新上电（此时芯片停在 ROM 下载模式，串口无任何输出）
3. 执行烧录命令：

```powershell
python -m esptool --chip esp32 -p COM20 -b 115200 `
  --before no-reset --after no-reset --connect-attempts 0 `
  write-flash --flash-mode dio --flash-freq 20m --flash-size 4MB `
  0x1000  bootloader\bootloader.bin `
  0xc000  partition_table\partition-table.bin `
  0x16000 ota_data_initial.bin `
  0x20000 my_rmaker_device.bin
```

4. 看到 `Hash of data verified.` 表示烧录成功
5. **拔掉 `IO0` 的短接线**，再断电重上电 —— 设备才会运行新固件

> `--before no-reset --after no-reset` 是必需的：esptool 默认会通过 DTR/RTS 控制复位，而普通 USB-TTL 的这些信号没有接到板子，可能导致连接失败。
>
> 如果只更新应用固件，可以只烧 `0x20000 my_rmaker_device.bin`；`fctry` 分区里的 Claim 证书不会被覆盖。

### 4. 查看串口日志

```bash
idf.py -p COM20 monitor        # 退出：Ctrl+]
```

或使用任意串口工具，参数 **115200 8N1**。

### 烧录失败排查

**报错：** `A fatal error occurred: Failed to connect to ESP32: Invalid head of packet`

按顺序检查：

1. `IO0` 是否确实接着 `GND`，并且芯片**重新上电过**（只接 GND 不断电不会进下载模式）
2. CH340 的 `TX` → 板子 `RX0`、`RX` → 板子 `TX0`、`GND` → 板子 `GND` 是否都牢靠
3. 串口是否被串口监视器 / 其他进程占用
4. 端口号是否变了（换 USB 口会被重新分配，例如 `COM19` → `COM20`）

---

## 使用说明

### 首次上电

1. 5 V 供电，等待约 1 秒启动
2. 设备自动进入**配网模式**，串口打印配网二维码

```
I (1961) network_prov_mgr: Provisioning started with service name : PROV_xxxxxx
I (1981) QRCODE: {"ver":"v1","name":"PROV_xxxxxx","username":"wifiprov","pop":"xxxxxxxx","transport":"ble"}
```

3. 用 ESP RainMaker App 扫码完成配网与 Claim

### 功能说明

#### 功能 1：远程开关

App 点开关 → 设备端日志：

```
I (xxxx) app_main: Received write request via : Cloud
I (xxxx) app_main: Received value = true for Switch - Power
```

#### 功能 2：温湿度上报

```
I (33049) app_sensor: Raw: 3F 00 1C 04 5F -> DHT11 (start pulse 18 ms)  28.4 C  63.0 %
```

#### 功能 3：OTA

`esp_rmaker_ota_enable_default()` 已启用，可在 App 中推送新固件。

---

## 项目目录结构

```
my_rmaker_device/
├── CMakeLists.txt
├── sdkconfig                        # 当前配置（menuconfig 生成）
├── sdkconfig.defaults               # 默认配置：引脚、网络、Claim、以太网
├── partitions_4mb_optimised.csv     # 分区表（含 fsp 证书分区 fctry）
├── main/
│   ├── CMakeLists.txt
│   ├── idf_component.yml            # 组件依赖（含本地 override_path）
│   ├── app_main.c                   # 入口：初始化顺序、设备注册、事件回调
│   ├── app_driver.c                 # 继电器输出
│   ├── app_sensor.c / .h            # DHT11/DHT22 单总线驱动
│   ├── app_on_network_test.c / .h   # on-network 认证
│   ├── app_priv.h                   # 全局定义（DEFAULT_POWER 等）
│   └── Kconfig.projbuild            # Example Configuration 菜单
├── components/
│   └── app_ethernet/
│       ├── CMakeLists.txt
│       ├── app_ethernet.c / .h      # PHY 电源、EMAC 初始化、netif 挂载
│       └── Kconfig.projbuild        # RMII / MDC / MDIO / PHY 地址
├── managed_components/              # 组件管理器下载的依赖，勿手改
├── build/                           # 编译输出
├── 开发日志.md
├── 使用指南.md
├── 使用指南_ESPIDF版.md
└── README.md
```

### 关键源码位置速查

| 想改什么 | 看哪个文件 |
|---------|-----------|
| 继电器引脚 | `main/Kconfig.projbuild` → `Output GPIO` |
| 继电器触发电平 | `main/Kconfig.projbuild` → `Output is active low` |
| 传感器引脚与周期 | `main/Kconfig.projbuild` → `Sensor DATA GPIO` / `Sensor report interval` |
| 以太网 PHY / RMII 参数 | `components/app_ethernet/Kconfig.projbuild` |
| 设备启动顺序、参数注册 | `main/app_main.c` |
| 单总线时序 | `main/app_sensor.c` |

---

## 常见问题 (FAQ)

### Q1：编译报错，提示路径相关错误

**A:** 工程路径**不能包含中文字符**，请移动到纯英文路径（例如 `D:\Projects\my_rmaker_device`）。

### Q2：驱动初始化失败，但串口只打印一句 `xxx failed`，没有原因

**A:** 检查 `sdkconfig` 中的这一项：

```
CONFIG_COMPILER_OPTIMIZATION_CHECKS_SILENT=y     # 会删掉所有 IDF 内部错误日志
```

它会把 `ESP_RETURN_ON_ERROR` / `ESP_GOTO_ON_ERROR` 的打印从固件中裁掉，导致只看到失败、看不到原因。调试阶段建议改为：

```
# CONFIG_COMPILER_OPTIMIZATION_CHECKS_SILENT is not set
```

验证方法：在 `build/my_rmaker_device.bin` 里搜索 `init mac failed` 之类的字符串，搜不到就说明日志确实被裁掉了。

### Q3：设备无限重启，日志停在 `Ethernet driver install failed`

**A:** 本项目已经把以太网初始化失败改为**降级处理**（打印警告后继续走 Wi-Fi）。如果你改回了 `ESP_ERROR_CHECK(app_ethernet_init())`，以太网失败就会直接 `abort()` 导致重启循环。排查以太网本身时，先确认：

1. GPIO16（PHY 电源）是否在初始化前被拉高
2. MDC/MDIO 是否为 GPIO23/18，PHY 地址是否为 1
3. 是否有其他外设占用了 RMII 引脚（GPIO0/16/18/19/21/22/23/25/26/27）

### Q4：`idf.py flash` 连不上芯片

**A:** 见上文“烧录失败排查”，必须手动进下载模式并加 `--before no-reset --after no-reset`。

### Q5：DHT11 读不到，串口打印 `DATA line is stuck low`

**A:** 该提示表示**数据线被持续拉低**。请检查：

1. 传感器 `VCC` / `GND` 是否接对（看模块丝印，别按位置猜）
2. 是否使用了正确的 GPIO（默认 `IO4`）
3. 模块是否有上拉电阻（成品模块自带；裸传感器需要外接 4.7 kΩ ~ 10 kΩ 到 3.3 V）

如果打印的是 `Checksum mismatch` 或 `Timed out waiting for bit N`，说明通信已经建立但时序有干扰，日志里的 `Bit high times (us)` 会打印 40 位高电平时长（约 26 us 为 0、约 70 us 为 1），可据此判断波形是否正常。

### Q6：`esp_rainmaker` 组件找不到

**A:** 组件通过 `main/idf_component.yml` 的 `override_path` 引用本地仓库，请确认 `esp-rainmaker-master` 位于 `01_项目源码/` 下，并与 `my_rmaker_device` 同级，然后执行：

```bash
idf.py reconfigure
```

### Q7：想换成高电平触发的继电器

**A:** 在 `menuconfig` 里把 `Example Configuration` → `Output is active low` 关闭，重新编译烧录即可。

---

## 参考资料

| 资料 | 链接 |
|-----|------|
| ESP-IDF 编程指南 (v6.1) | https://docs.espressif.com/projects/esp-idf/zh_CN/latest/esp32/ |
| ESP RainMaker 文档 | https://rainmaker.espressif.com/docs/ |
| ESP RainMaker 仓库 | https://github.com/espressif/esp-rainmaker |
| 以太网驱动 API | https://docs.espressif.com/projects/esp-idf/zh_CN/latest/esp32/api-reference/network/esp_eth.html |
| IDF 组件库 | https://components.espressif.com/ |
| esptool 排错 | https://docs.espressif.com/projects/esptool/en/latest/troubleshooting.html |

---

## 许可证

本项目基于原项目的 **Apache-2.0** 许可证进行复刻与修改。
