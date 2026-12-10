/* Single-wire (DHT11/DHT22 compatible) temperature/humidity sensor support
 * for the ESP RainMaker smart switch. */

#pragma once

#include <esp_err.h>
#include <esp_rmaker_core.h>

/* Configure the DATA GPIO used by the single-wire sensor. */
esp_err_t app_sensor_init(void);

/* Create the RainMaker temperature/humidity device and add it to the node. */
esp_err_t app_sensor_device_create(esp_rmaker_node_t *node);

/* Start the background task that reads and reports the sensor values. */
void app_sensor_start_reporting(void);