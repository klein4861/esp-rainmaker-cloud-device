/*
 * WT32-ETH01 烧录自检固件
 * 目标芯片: esp32 (ESP32-D0WD)   框架: ESP-IDF v6.1
 *
 * 作用: 能看到串口日志 => 说明 编译 / 烧录 / 接线 三步都正常
 *       顺便扫描 I2C 总线, 确认 SHT30 温湿度模块(0x44/0x45)有没有被识别
 */

#include <inttypes.h>
#include <stdio.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "driver/i2c_master.h"
#include "esp_chip_info.h"
#include "esp_flash.h"
#include "esp_log.h"
#include "esp_mac.h"
#include "esp_system.h"

static const char *TAG = "SELFTEST";

/* 与 <面包板各接口详细接线方式> 中的定义保持一致 */
#define PIN_I2C_SDA   GPIO_NUM_33
#define PIN_I2C_SCL   GPIO_NUM_4
#define SHT30_ADDR_A  0x44
#define SHT30_ADDR_B  0x45

static void log_chip_info(void)
{
    esp_chip_info_t chip = {0};
    esp_chip_info(&chip);

    uint32_t flash_size = 0;
    esp_flash_get_size(NULL, &flash_size);

    uint8_t mac[6] = {0};
    esp_read_mac(mac, ESP_MAC_WIFI_STA);

    ESP_LOGI(TAG, "芯片: %s, 核心数: %d, 硅版本: v%d.%d", CONFIG_IDF_TARGET, chip.cores,
             chip.revision / 100, chip.revision % 100);
    ESP_LOGI(TAG, "Flash 容量: %" PRIu32 " MB", flash_size / (1024U * 1024U));
    ESP_LOGI(TAG, "Wi-Fi MAC: %02X:%02X:%02X:%02X:%02X:%02X", mac[0], mac[1], mac[2], mac[3],
             mac[4], mac[5]);
    ESP_LOGI(TAG, "空闲堆内存: %" PRIu32 " 字节", esp_get_free_heap_size());
}

static void scan_i2c_bus(void)
{
    i2c_master_bus_config_t bus_cfg = {
        .i2c_port = I2C_NUM_0,
        .sda_io_num = PIN_I2C_SDA,
        .scl_io_num = PIN_I2C_SCL,
        .clk_source = I2C_CLK_SRC_DEFAULT,
        .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = true,
    };

    i2c_master_bus_handle_t bus = NULL;
    esp_err_t err = i2c_new_master_bus(&bus_cfg, &bus);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "I2C 初始化失败: %s", esp_err_to_name(err));
        return;
    }

    ESP_LOGI(TAG, "扫描 I2C 总线 (SDA=IO%d, SCL=IO%d) ...", (int)PIN_I2C_SDA, (int)PIN_I2C_SCL);
    int found = 0;
    for (uint8_t addr = 0x08; addr < 0x78; addr++) {
        if (i2c_master_probe(bus, addr, 50) == ESP_OK) {
            ESP_LOGI(TAG, "  发现设备: 0x%02X %s", addr,
                     (addr == SHT30_ADDR_A || addr == SHT30_ADDR_B) ? "<- SHT30" : "");
            found++;
        }
    }
    ESP_LOGI(TAG, "扫描结束, 共 %d 个设备%s", found, (found == 0) ? " (没接 SHT30 时属正常)" : "");

    i2c_del_master_bus(bus);
}

void app_main(void)
{
    ESP_LOGI(TAG, " ");
    ESP_LOGI(TAG, "====== WT32-ETH01 自检固件已启动 ======");
    ESP_LOGI(TAG, "能看到这行日志, 说明 编译 / 烧录 / 串口 三步全通了");

    log_chip_info();
    scan_i2c_bus();

    ESP_LOGI(TAG, "开始心跳输出, 每 2 秒一行 (Ctrl+] 退出监视)");
    uint32_t count = 0;
    while (true) {
        count++;
        ESP_LOGI(TAG, "心跳 #%" PRIu32 " | 已运行 %" PRIu32 " 秒 | 空闲堆 %" PRIu32 " 字节",
                 count, count * 2, esp_get_free_heap_size());
        vTaskDelay(pdMS_TO_TICKS(2000));
    }
}
