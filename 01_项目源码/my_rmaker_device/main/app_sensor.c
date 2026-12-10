/* Single-wire (DHT11/DHT22 compatible) temperature/humidity sensor support.
 *
 * The sensor module has three pins: VCC, GND and DATA. DATA is a bidirectional
 * one-wire line with an external pull-up (usually provided on the module).
 *
 * Timing is measured with the CPU cycle counter while interrupts are disabled,
 * because the protocol resolves bits by pulse width (about 26 us for a "0" and
 * about 70 us for a "1"). The driver auto-detects the sensor variant: DHT11
 * reports integers, DHT22 reports 16-bit values scaled by 10.
 */

#include <sdkconfig.h>
#include <string.h>
#include <stdio.h>
#include <time.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <esp_log.h>
#include <esp_err.h>
#include <esp_rom_sys.h>
#include <esp_cpu.h>
#include <esp_private/esp_clk.h>
#include <esp_timer.h>
#include <driver/gpio.h>

#include <esp_rmaker_core.h>
#include <esp_rmaker_standard_params.h>
#include <esp_rmaker_standard_types.h>
#include <esp_rmaker_time_sync.h>

#include "app_sensor.h"

static const char *TAG = "app_sensor";

#define SENSOR_DATA_GPIO            CONFIG_EXAMPLE_SENSOR_DATA_GPIO

#define DHT_START_LOW_MS_DHT22      1
#define DHT_START_LOW_MS_DHT11      18
#define DHT_MIN_INTERVAL_MS         1100
#define DHT_RESPONSE_TIMEOUT_US     400
#define DHT_BIT_TIMEOUT_US          200
/* A "1" bit is ~70 us high, a "0" bit is ~26 us high. */
#define DHT_ONE_BIT_THRESHOLD_US    45

#define SENSOR_DEVICE_NAME          "TempHumidity"
#define SENSOR_DEVICE_DISPLAY_NAME  "Temperature & Humidity"
#define SENSOR_HUMIDITY_PARAM_NAME  "Humidity"
#define SENSOR_HUMIDITY_PARAM_TYPE  "esp.param.humidity"

static esp_rmaker_param_t *s_temperature_param;
static esp_rmaker_param_t *s_humidity_param;
static portMUX_TYPE s_read_mux = portMUX_INITIALIZER_UNLOCKED;
static uint32_t s_cycles_per_us = 160;
static uint32_t s_last_bit_cycles[40];
static int s_last_start_low_ms;
static int64_t s_last_read_us;
static bool s_first_report_logged;

#define DHT_MIN_TEMPERATURE  (-40.0f)
#define DHT_MAX_TEMPERATURE  (80.0f)

static int sensor_wait_level(int level, uint32_t timeout_cycles)
{
    uint32_t start = esp_cpu_get_cycle_count();
    while (gpio_get_level(SENSOR_DATA_GPIO) == level) {
        if (esp_cpu_get_cycle_count() - start > timeout_cycles) {
            return -1;
        }
    }
    return (int)(esp_cpu_get_cycle_count() - start);
}

static void sensor_log_bit_timings(const uint32_t *cycles)
{
    char buf[40 * 5 + 1];
    size_t pos = 0;
    for (int i = 0; i < 40 && pos < sizeof(buf) - 6; i++) {
        int written = snprintf(buf + pos, sizeof(buf) - pos, "%u ",
                               (unsigned)(cycles[i] / s_cycles_per_us));
        if (written <= 0) {
            break;
        }
        pos += (size_t)written;
    }
    buf[pos] = '\0';
    ESP_LOGW(TAG, "Bit high times (us): %s", buf);
}

static bool sensor_read_raw(uint8_t data[5], int start_low_ms)
{
    uint32_t high_cycles[40];
    memset(data, 0, 5);

    /* A DHT11 needs at least a second between two transactions. */
    int64_t now = esp_timer_get_time();
    if (s_last_read_us != 0) {
        int64_t elapsed_ms = (now - s_last_read_us) / 1000;
        if (elapsed_ms < DHT_MIN_INTERVAL_MS) {
            vTaskDelay(pdMS_TO_TICKS((uint32_t)(DHT_MIN_INTERVAL_MS - elapsed_ms) + 1));
        }
    }
    s_last_read_us = esp_timer_get_time();

    /* The line has to be idle high (held up by the pull-up) before a new frame
     * can be started. sensor_wait_level(l, t) waits for the pin to *leave* level
     * l, so passing 0 here means "wait until the line is high", which returns
     * immediately on a healthy idle-high bus. Passing 1 would instead wait for
     * the line to go low and time out on every single read. */
    if (sensor_wait_level(0, 1000 * s_cycles_per_us) < 0) {
        ESP_LOGW(TAG, "DATA line is stuck low (level %d): check the pull-up and the VCC/GND wiring",
                 gpio_get_level(SENSOR_DATA_GPIO));
        return false;
    }

    /* Pull the line low to wake the sensor up, then release it. */
    gpio_set_direction(SENSOR_DATA_GPIO, GPIO_MODE_OUTPUT_OD);
    gpio_set_level(SENSOR_DATA_GPIO, 0);
    esp_rom_delay_us(start_low_ms * 1000);
    gpio_set_level(SENSOR_DATA_GPIO, 1);
    gpio_set_direction(SENSOR_DATA_GPIO, GPIO_MODE_INPUT);
    /* Give the pull-up a moment to settle before the sensor answers. */
    esp_rom_delay_us(10);

    portENTER_CRITICAL(&s_read_mux);

    /* The sensor answers with about 80 us low followed by 80 us high. All
     * three edges have to be consumed: if the closing edge of that high
     * pulse is not waited for, it gets measured as the first data bit and
     * the whole frame shifts by one position.
     */
    uint32_t timeout = DHT_RESPONSE_TIMEOUT_US * s_cycles_per_us;
    if (sensor_wait_level(1, timeout) < 0 ||
        sensor_wait_level(0, timeout) < 0 ||
        sensor_wait_level(1, timeout) < 0) {
        portEXIT_CRITICAL(&s_read_mux);
        return false;
    }

    s_last_start_low_ms = start_low_ms;
    uint32_t bit_timeout = DHT_BIT_TIMEOUT_US * s_cycles_per_us;
    for (int i = 0; i < 40; i++) {
        if (sensor_wait_level(0, bit_timeout) < 0) {
            portEXIT_CRITICAL(&s_read_mux);
            ESP_LOGW(TAG, "Timed out waiting for bit %d to start", i);
            return false;
        }
        int high = sensor_wait_level(1, bit_timeout);
        if (high < 0) {
            portEXIT_CRITICAL(&s_read_mux);
            ESP_LOGW(TAG, "Timed out waiting for bit %d to end", i);
            return false;
        }
        high_cycles[i] = (uint32_t)high;
    }

    memcpy(s_last_bit_cycles, high_cycles, sizeof(high_cycles));
    portEXIT_CRITICAL(&s_read_mux);

    uint32_t threshold = DHT_ONE_BIT_THRESHOLD_US * s_cycles_per_us;
    for (int i = 0; i < 40; i++) {
        data[i / 8] = (uint8_t)(data[i / 8] << 1);
        if (high_cycles[i] > threshold) {
            data[i / 8] |= 1;
        }
    }

    if ((uint8_t)(data[0] + data[1] + data[2] + data[3]) != data[4]) {
        ESP_LOGW(TAG, "Checksum mismatch: %02X %02X %02X %02X (sum %02X, got %02X)",
                 data[0], data[1], data[2], data[3],
                 (uint8_t)(data[0] + data[1] + data[2] + data[3]), data[4]);
        sensor_log_bit_timings(high_cycles);
        return false;
    }
    return true;
}

static bool sensor_read(float *temperature, float *humidity)
{
    uint8_t data[5];

    /* A DHT11 only answers after a low pulse of at least 18 ms, while a DHT22
     * also accepts the short 1 ms pulse. Try the long pulse first because it
     * covers both variants. */
    if (!sensor_read_raw(data, DHT_START_LOW_MS_DHT11) &&
        !sensor_read_raw(data, DHT_START_LOW_MS_DHT22)) {
        return false;
    }

    float t;
    float h;
    const char *variant;

    /* A DHT11 frame carries integer humidity and temperature in bytes 0 and
     * 2, with the decimals in bytes 1 and 3 (zero on most modules, but not
     * on all of them). A DHT22 frame holds two 16-bit values scaled by ten.
     * The ranges are used to tell the two layouts apart. */
    float h11 = (float)data[0] + (float)data[1] / 10.0f;
    float t11 = (float)data[2] + (float)data[3] / 10.0f;

    /* Bytes 1 and 3 are the decimals, so they never exceed 9 on a DHT11
     * frame; that is what separates the layout from a DHT22 frame. */
    if (data[1] <= 9 && data[3] <= 9 &&
        h11 >= 0.0f && h11 <= 100.0f && t11 >= -20.0f && t11 <= 60.0f) {
        h = h11;
        t = t11;
        variant = "DHT11";
    } else {
        h = (float)(((uint16_t)data[0] << 8) | data[1]) / 10.0f;
        uint16_t raw_temperature = (uint16_t)(((data[2] & 0x7F) << 8) | data[3]);
        t = (float)raw_temperature / 10.0f;
        if (data[2] & 0x80) {
            t = -t;
        }
        variant = "DHT22";
    }

    ESP_LOGI(TAG, "Raw: %02X %02X %02X %02X %02X -> %s (start pulse %d ms)  %.1f C  %.1f %%",
             data[0], data[1], data[2], data[3], data[4], variant, s_last_start_low_ms, t, h);

    if (h < 0.0f || h > 100.0f || t < DHT_MIN_TEMPERATURE || t > DHT_MAX_TEMPERATURE) {
        ESP_LOGW(TAG, "Reading is not plausible. The DATA frame does not look like a DHT frame; "
                      "check the sensor model.");
        sensor_log_bit_timings(s_last_bit_cycles);
        return false;
    }
    *temperature = t;
    *humidity = h;
    return true;
}

esp_err_t app_sensor_init(void)
{
    s_cycles_per_us = esp_clk_cpu_freq() / 1000000;
    if (s_cycles_per_us == 0) {
        s_cycles_per_us = 160;
    }

    gpio_config_t io_conf = {
        .pin_bit_mask = 1ULL << SENSOR_DATA_GPIO,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    esp_err_t err = gpio_config(&io_conf);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "Failed to configure sensor GPIO %d: %s", SENSOR_DATA_GPIO,
                 esp_err_to_name(err));
        return err;
    }
    ESP_LOGI(TAG, "Single-wire sensor DATA line on GPIO%d (%u cycles/us, idle level %d)",
             SENSOR_DATA_GPIO, (unsigned)s_cycles_per_us,
             gpio_get_level(SENSOR_DATA_GPIO));
    return ESP_OK;
}

esp_err_t app_sensor_device_create(esp_rmaker_node_t *node)
{
    esp_rmaker_device_t *device = esp_rmaker_device_create(SENSOR_DEVICE_NAME,
                                                           ESP_RMAKER_DEVICE_TEMP_SENSOR, NULL);
    if (!device) {
        ESP_LOGE(TAG, "Failed to create temperature/humidity device");
        return ESP_FAIL;
    }

    esp_rmaker_device_add_param(device,
            esp_rmaker_name_param_create(ESP_RMAKER_DEF_NAME_PARAM, SENSOR_DEVICE_DISPLAY_NAME));

    s_temperature_param = esp_rmaker_temperature_param_create(ESP_RMAKER_DEF_TEMPERATURE_NAME, 0);
    esp_rmaker_device_add_param(device, s_temperature_param);

    /* Humidity is reported through the "simple time series" channel instead of
     * the regular one used by the temperature parameter. The two channels use
     * different MQTT topics ($aws/rules/esp_ts_ingest vs
     * $aws/rules/esp_simple_ts_ingest), so keeping one parameter on each makes
     * it possible to tell which of them actually reaches the cloud. */
    s_humidity_param = esp_rmaker_param_create(SENSOR_HUMIDITY_PARAM_NAME,
            SENSOR_HUMIDITY_PARAM_TYPE, esp_rmaker_float(0),
            PROP_FLAG_READ | PROP_FLAG_SIMPLE_TIME_SERIES);
    esp_rmaker_param_add_ui_type(s_humidity_param, ESP_RMAKER_UI_TEXT);
    esp_rmaker_device_add_param(device, s_humidity_param);

    esp_rmaker_device_assign_primary_param(device, s_temperature_param);
    esp_rmaker_node_add_device(node, device);
    return ESP_OK;
}

static void app_sensor_report_task(void *arg)
{
    /* The DHT11 needs about a second to settle after power-up and its first
     * frame is often a stale one, so read and drop one frame. */
    vTaskDelay(pdMS_TO_TICKS(1500));
    uint8_t warm_up[5];
    sensor_read_raw(warm_up, DHT_START_LOW_MS_DHT11);

    /* Time series records are stored in the cloud with a wall-clock timestamp,
     * so anything sent before SNTP has set the clock is dropped with
     * "Current time not yet available". SNTP normally finishes about 30 s
     * after the network comes up, so wait for it first. The 180 s cap keeps
     * the sensor reporting even if the time server is unreachable. */
    int waited_s = 0;
    while (waited_s < 180 && !esp_rmaker_time_check()) {
        vTaskDelay(pdMS_TO_TICKS(1000));
        waited_s++;
    }
    if (esp_rmaker_time_check()) {
        ESP_LOGI(TAG, "Wall clock is set, starting periodic reports");
    } else {
        ESP_LOGW(TAG, "Wall clock still not set after %d s, reporting anyway", waited_s);
    }

    while (1) {
        vTaskDelay(pdMS_TO_TICKS(CONFIG_EXAMPLE_SENSOR_REPORT_INTERVAL * 1000));

        float temperature = 0;
        float humidity = 0;
        bool ok = false;
        for (int attempt = 0; attempt < 3 && !ok; attempt++) {
            ok = sensor_read(&temperature, &humidity);
            if (!ok) {
                vTaskDelay(pdMS_TO_TICKS(2500));
            }
        }

        if (ok) {
            if (!s_first_report_logged) {
                time_t now = time(NULL);
                struct tm utc;
                char stamp[32];
                gmtime_r(&now, &utc);
                strftime(stamp, sizeof(stamp), "%Y-%m-%d %H:%M:%S", &utc);
                ESP_LOGI(TAG, "First report, device clock (UTC) is %s", stamp);
                s_first_report_logged = true;
            }
            esp_rmaker_param_update_and_report(s_temperature_param, esp_rmaker_float(temperature));
            esp_rmaker_param_update_and_report(s_humidity_param, esp_rmaker_float(humidity));
        } else {
            ESP_LOGW(TAG, "Failed to read the sensor. Check DATA wiring and the pull-up resistor.");
        }
    }
}

void app_sensor_start_reporting(void)
{
    xTaskCreate(app_sensor_report_task, "app_sensor_report", 4096, NULL, 5, NULL);
}
