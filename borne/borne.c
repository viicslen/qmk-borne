// LED map, bootloader entry and USB retry by sophronesis (borne-m57-firmware).
// Split master self-heal by kolbenhans (ymdk-BCorne_M57-RGB).

#include "quantum.h"
#include "split_util.h"
#include "usb_device_state.h"
#include "usb_main.h"

#ifdef RGB_MATRIX_ENABLE
led_config_t g_led_config = {
    {
        // Rows 0-4 are the left half, 5-9 the right.
        { 0,      1,      2,      3,      4,      5,      NO_LED },
        { 6,      7,      8,      9,      10,     11,     12     },
        { 13,     14,     15,     16,     17,     18,     19     },
        { 20,     21,     22,     23,     24,     25,     NO_LED },
        { NO_LED, NO_LED, NO_LED, 26,     27,     28,     NO_LED },

        { NO_LED, 29,     30,     31,     32,     33,     34     },
        { 35,     36,     37,     38,     39,     40,     41     },
        { 42,     43,     44,     45,     46,     47,     48     },
        { NO_LED, 49,     50,     51,     52,     53,     54     },
        { NO_LED, 55,     56,     57,     NO_LED, NO_LED, NO_LED },
    },
    {
        { 0,   12 }, { 16,  12 }, { 32,  12 }, { 48,  12 }, { 64,  12 }, { 80,  12 },
        { 0,   25 }, { 16,  25 }, { 32,  25 }, { 48,  25 }, { 64,  25 }, { 80,  25 }, { 96,  25 },
        { 0,   38 }, { 16,  38 }, { 32,  38 }, { 48,  38 }, { 64,  38 }, { 80,  38 }, { 96,  38 },
        { 0,   51 }, { 16,  51 }, { 32,  51 }, { 48,  51 }, { 64,  51 }, { 80,  51 },
        { 32,  63 }, { 48,  63 }, { 64,  63 },

        { 128, 12 }, { 144, 12 }, { 160, 12 }, { 178, 12 }, { 194, 12 }, { 210, 12 },
        { 112, 25 }, { 128, 25 }, { 144, 25 }, { 160, 25 }, { 178, 25 }, { 194, 25 }, { 210, 25 },
        { 112, 38 }, { 128, 38 }, { 144, 38 }, { 160, 38 }, { 178, 38 }, { 194, 38 }, { 210, 38 },
        { 128, 51 }, { 144, 51 }, { 160, 51 }, { 178, 51 }, { 194, 51 }, { 210, 51 },
        { 112, 63 }, { 128, 63 }, { 144, 63 },
    },
    {
        4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4,
        4, 4, 4,

        4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4,
        4, 4, 4,
    },
};
#endif

// VIA_ENABLE forces bootmagic on. Newer boards can false-trigger it at power-up, which would
// wipe the keymap and, now that bootloader_jump() works, trap the board in the bootloader.
void bootmagic_scan(void) {}

// PlumBL stays in UF2 mode when it finds this magic after a reset.
void bootloader_jump(void) {
    *(volatile uint32_t *)0x2000FC00UL = 0xC220B134UL;
    NVIC_SystemReset();
}

// On a cold boot the host can give up on enumeration before our USB stack is up.
// A device-side reconnect has the same effect as replugging the cable.
static void retry_master_enumeration(void) {
    static uint32_t next_check = 1000;
    static uint8_t  attempts   = 0;

    if (attempts >= 3 || timer_read32() < next_check) return;

    if (usb_device_state_get_configure_state() == USB_DEVICE_STATE_CONFIGURED) {
        attempts = 3;
        return;
    }
    attempts++;
    next_check = timer_read32() + 3000;
    restart_usb_driver(&USB_DRIVER);
}

// A cabled half settles as slave if the host is slower than SPLIT_USB_TIMEOUT.
// Keep probing for ~60s and reset once a host appears, so the role is decided again.
static void retry_master_promotion(void) {
    static uint32_t next_check = 3000;
    static uint8_t  attempts   = 0;

    if (attempts >= 20 || timer_read32() < next_check) return;

    if (usb_device_state_get_configure_state() == USB_DEVICE_STATE_CONFIGURED) {
        NVIC_SystemReset();
    }
    attempts++;
    next_check = timer_read32() + 3000;
    restart_usb_driver(&USB_DRIVER);
}

void housekeeping_task_kb(void) {
    if (is_keyboard_master()) {
        retry_master_enumeration();
    } else {
        retry_master_promotion();
    }
}
