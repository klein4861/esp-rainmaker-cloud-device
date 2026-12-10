# ESP RainMaker 云智能设备

**ESP32 云端智能设备：手机 App 配网与控制，继电器开关 + DHT11 温湿度上报。** 基于乐鑫 ESP RainMaker 平台，支持 Wi-Fi / BLE 配网、OTA 升级与以太网接入。

[![ESP RainMaker](https://img.shields.io/badge/ESP%20RainMaker-cloud-blue)](https://rainmaker.espressif.com/)
[![ESP-IDF](https://img.shields.io/badge/ESP--IDF-build-red)](https://docs.espressif.com/projects/esp-idf/)
[![WT32-ETH01](https://img.shields.io/badge/WT32--ETH01-board-lightgrey)](https://www.wireless-tag.com/product-item-24.html)
[![C](https://img.shields.io/badge/C-firmware-555555)]()

## 项目速览

- 主控：WT32-ETH01（ESP32 + LAN8720 以太网）
- 传感器：DHT11 温湿度；执行器：SRD-05VDC 继电器
- 云端：ESP RainMaker（设备配网、远程控制、OTA 升级）
- 手机 App：Wi-Fi / BLE 配网，远程开关与温湿度监控
- 固件：ESP-IDF，主工程 + 硬件自检固件 + 构建辅助脚本

## 快速开始（构建）

```bash
git clone https://github.com/klein4861/esp-rainmaker-cloud-device.git
cd esp-rainmaker-cloud-device/01_项目源码/my_rmaker_device
idf.py set-target esp32
idf.py build
idf.py -p COM3 flash monitor
```

- 构建环境：ESP-IDF v5.x（安装脚本见 `01_项目源码/tools/setup_idf.ps1`）
- 编译、烧录与配网详见 [`02_项目文档/02_开发日志与使用指南/使用指南_ESPIDF版.md`](02_项目文档/02_开发日志与使用指南/使用指南_ESPIDF版.md)
- `01_项目源码/esp-rainmaker-master/` 必须与主工程同级，由 `idf_component.yml` 的 `override_path` 引用

## 关于本仓库

本仓库是该项目的公开源码与资料镜像：ESP32（WT32-ETH01）通过 ESP RainMaker 接入云端，实现继电器控制与 DHT11 温湿度上报。

由于 GitHub 单文件与仓库体积限制，以下内容未纳入仓库（保留在本地/团队归档）：

- `04_演示素材/` 全部演示与参考视频（体积过大，未上传）
- `06_提交归档/` 历史归档压缩包（未上传）
- 本地 `sdkconfig`、`build/`、`managed_components/`（首次构建自动生成，不入库）

构建提示：`01_项目源码/esp-rainmaker-master/` 必须与 `my_rmaker_device/` 同级，`idf_component.yml` 通过 `override_path` 引用它。

## 资料导航

- 主固件工程：`01_项目源码/my_rmaker_device/`
- 编译、烧录与使用：`02_项目文档/02_开发日志与使用指南/使用指南_ESPIDF版.md`
- 硬件接线：`03_硬件资料/01_接线与装配/`

## 目录结构

```text
01_项目源码/
  my_rmaker_device/        主固件工程（ESP-IDF / WT32-ETH01）
  esp-rainmaker-master/    乐鑫官方 RainMaker 源码；构建依赖，必须与 my_rmaker_device 同级
  firmware_selftest/       WT32-ETH01 硬件自检固件
  tools/                   环境、编译辅助与文档生成脚本

02_项目文档/
  01_方案与指南/           设计方案、从零开始实现指南
  02_开发日志与使用指南/   开发日志、使用指南、ESP-IDF 版指南

03_硬件资料/
  01_接线与装配/           面包板接线说明、ETH01 烧录接线标注
  02_BOM与采购/            购物车清单
  03_现场照片/             继电器模块、DHT11 模块实物照片
  04_配网二维码/           设备配网二维码

05_参考资料/
  01_模板/                 开发日志模板、使用指南模板

```

## 重要约定

- `01_项目源码/esp-rainmaker-master/` **不能移动或改名**。`my_rmaker_device/main/idf_component.yml` 通过 `override_path: '../../esp-rainmaker-master/...'` 引用它。
- 日常开发和编译使用 `01_项目源码/my_rmaker_device/`。
- 首次在新环境构建时，ESP-IDF 会自动重新生成 `build/` 并下载 `managed_components/`；这两个目录不纳入整理后的源码。
- 新资料请放入对应分类目录，根目录只保留 `README.md` 和 Codex 配置（`.agents/`、`skills-lock.json`）。

## 版权

本项目代码与文档版权归作者（klein4861）所有，采用 [MIT License](./LICENSE)，转载请注明出处。

仓库内 `01_项目源码/esp-rainmaker-master/` 为乐鑫官方 ESP RainMaker 源码，遵循其自带的 Apache-2.0 许可。