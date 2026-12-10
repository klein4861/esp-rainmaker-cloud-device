set(priv_reqs app_ethernet esp_netif nvs_flash esp_driver_gpio esp_timer esp_hw_support)

if(CONFIG_EXAMPLE_ENABLE_WIFI)
    list(APPEND priv_reqs rmaker_app_network)
endif()

idf_component_register(SRCS ./app_driver.c ./app_main.c ./app_on_network_test.c ./app_sensor.c
                       INCLUDE_DIRS "."
                       PRIV_REQUIRES ${priv_reqs})
