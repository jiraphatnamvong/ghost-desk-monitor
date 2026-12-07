// Node settings that change per desk or after calibration.
#pragma once
#include "protocol.h"

// 1 for desk D01, 2 for desk D02. Every node needs a different number.
#define NODE_ID 1

// Servo pulse width (microseconds) for each sign face. TD-7120MG: 500 us = 0°, 2500 us = 270°.
// These are only the starting values: tune each face on the Serial Monitor with "p <us>" and "set <face> <us>".
// The tuned values are saved on the board itself and survive re-uploads ("faces reset" goes back to these).
//                     IN_USE (0°)  AWAY (120°)  FREE (240°)
static const uint16_t FACE_US[FACE_COUNT] = { 500, 1389, 2278 };

// Keep the PWM on this long after a move, then stop it so the servo does not hum (M7: the move has a timeout).
#define SERVO_HOLD_MS 900

// Camera frame for the cloud check. VGA (640x480) is about 20-40 kB as JPEG and shows small items clearly;
// drop to FRAMESIZE_QVGA if uploads are slow on the hotspot.
#define CAM_FRAME   FRAMESIZE_VGA
#define CAM_QUALITY 12          // 10-63, lower is better quality and a bigger file

// ESP-NOW retry: the send callback reports whether the gateway's radio acknowledged the frame.
#define SEND_RETRIES 3

// Set to 1 if your FireBeetle 2 is the V1.0 board with the AXP313A power chip for the camera
// (camera init fails with "Camera probe failed"). Needs the DFRobot_AXP313A library from DFRobot's GitHub.
#define USE_AXP313A 0
