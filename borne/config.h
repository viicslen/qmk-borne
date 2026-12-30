#pragma once

#undef STM32_HSECLK
#define STM32_HSECLK 16000000

// Between the bootloader and the application (0x08010000), so flashing never touches it.
#define WEAR_LEVELING_LEGACY_EMULATION_BASE_PAGE_ADDRESS 0x0800C000
#define WEAR_LEVELING_LOGICAL_SIZE 4096
#define WEAR_LEVELING_BACKING_SIZE (WEAR_LEVELING_LOGICAL_SIZE * 2)

#define DYNAMIC_KEYMAP_LAYER_COUNT 10
#define DYNAMIC_KEYMAP_MACRO_COUNT 15
#define DYNAMIC_KEYMAP_EEPROM_MAX_ADDR 4095

#define ENCODER_MAP_KEY_DELAY 10

#define SERIAL_USART_FULL_DUPLEX
#define SERIAL_USART_DRIVER SD1
#define SERIAL_USART_TX_PIN A9
#define SERIAL_USART_RX_PIN A10
#define SERIAL_USART_TX_PAL_MODE 7
#define SERIAL_USART_RX_PAL_MODE 7
#define SERIAL_USART_TIMEOUT 20
#define SELECT_SOFT_SERIAL_SPEED 1 // 230400 baud
#define SPLIT_HAND_PIN_LOW_IS_LEFT

#define WS2812_PWM_DRIVER PWMD3
#define WS2812_PWM_CHANNEL 2
#define WS2812_PWM_PAL_MODE 2
#define WS2812_DMA_STREAM STM32_DMA1_STREAM2
#define WS2812_DMA_CHANNEL 5

// Otherwise a host that brings USB up late (BIOS, disk unlock) leaves the board stuck in the suspend loop.
#define NO_USB_STARTUP_CHECK

// The half without a cable is dead for this whole window, so keep it short.
// Slow hosts are covered by retry_master_promotion() in borne.c.
#define SPLIT_USB_TIMEOUT 3000
