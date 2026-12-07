// Node pin map: DFRobot FireBeetle 2 ESP32-S3 (DFR0975) with the OV3660 camera.
// Numbers are GPIO numbers, the first number printed next to each pin on the board.
// Wiring diagrams: docs/wiring/
#pragma once

// Camera: taken, never wire anything else here.
// 1 2 (camera SCCB) 4 5 6 7 8 39 40 41 42 45 46 48 · 35-37 belong to the PSRAM.

// HLK-LD2410 radar, UART at 256000 baud on Serial1
#define PIN_LD_RX    17   // ESP receives here  <- LD2410 TX
#define PIN_LD_TX    18   // ESP sends here     -> LD2410 RX
#define PIN_LD_OUT   16   // LD2410 OUT, HIGH while someone is there (interrupt)

// VL53L1X time-of-flight, on its own I2C bus (Wire, port 0).
// The camera driver owns I2C port 1 on GPIO 1/2, so the ToF does not share those pins.
#define PIN_TOF_SDA   9
#define PIN_TOF_SCL  38
#define PIN_TOF_INT  15   // VL53L1X GPIO1, LOW when a new reading is ready (optional)

// TD-7120MG servo signal (white/orange wire)
#define PIN_SERVO    12

// On-board LED (GPIO 21) and user button (GPIO 47)
#define PIN_LED      21
#define PIN_BUTTON   47   // pressed = LOW; hold it 2 s to start the power check (soak)
