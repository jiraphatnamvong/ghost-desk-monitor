// The node's own presence AI (E7): is someone seated at this desk, judged from the last 5 s of radar + ToF data.
//
//   50 samples (10 Hz x 5 s) -> 39 features -> tiny neural network (39 -> 8 ReLU -> 1 sigmoid) -> 0-100 %
//
// The weights are in presence_model.h, written by ml/train.py from recordings made with the gateway's "log" command
// (build guide part 11). Without that file the node sends GD_AI_NONE and the gateway uses its if-else baseline.
// ml/train.py computes exactly the same features in Python: change one, change the other.
#pragma once
#include <math.h>
#include <algorithm>
#include "protocol.h"

#define PM_WINDOW   50                  // samples per decision: 5 s at 10 Hz
#define PM_FEATURES (4 * GD_GATES + 3)  // 39

#if __has_include("presence_model.h")
#include "presence_model.h"  // PM_HIDDEN, PM_MODEL_FEATURES, pm_mu, pm_sigma, pm_w1, pm_b1, pm_w2, pm_b2
#define HAVE_PRESENCE_MODEL 1
static_assert(PM_MODEL_FEATURES == PM_FEATURES, "presence_model.h was trained on other features: run ml/train.py again");
#else
#define HAVE_PRESENCE_MODEL 0
#endif

struct PmSample {
  uint8_t move[GD_GATES];   // LD2410 moving energy per 0.75 m gate, 0-100
  uint8_t still[GD_GATES];  // LD2410 still energy per gate, 0-100
  uint16_t tof;             // VL53L1X mm, 0 = no valid reading
};

// Features, in this order (the order of the samples doesn't matter):
//   0-8   mean move energy per gate / 100      9-17  spread (std) of move energy per gate / 100
//   18-26 mean still energy per gate / 100     27-35 spread of still energy per gate / 100
//   36    share of samples with a valid ToF reading
//   37    median valid ToF distance in m (upper median; 0 when none)
//   38    spread of the valid ToF distances in m
static void pmFeatures(const PmSample *w, int n, float *f) {
  for (int g = 0; g < GD_GATES; g++) {
    float sm = 0, ss = 0, qm = 0, qs = 0;
    for (int i = 0; i < n; i++) {
      sm += w[i].move[g];
      ss += w[i].still[g];
      qm += (float)w[i].move[g] * w[i].move[g];
      qs += (float)w[i].still[g] * w[i].still[g];
    }
    float mm = sm / n, ms = ss / n;
    f[g] = mm / 100.0f;
    f[GD_GATES + g] = sqrtf(std::max(0.0f, qm / n - mm * mm)) / 100.0f;
    f[2 * GD_GATES + g] = ms / 100.0f;
    f[3 * GD_GATES + g] = sqrtf(std::max(0.0f, qs / n - ms * ms)) / 100.0f;
  }
  static uint16_t v[PM_WINDOW];
  int valid = 0;
  float sum = 0, sq = 0;
  for (int i = 0; i < n && valid < PM_WINDOW; i++)
    if (w[i].tof > 0) {
      v[valid++] = w[i].tof;
      sum += w[i].tof / 1000.0f;
      sq += (w[i].tof / 1000.0f) * (w[i].tof / 1000.0f);
    }
  f[4 * GD_GATES] = (float)valid / n;
  if (valid) {
    std::sort(v, v + valid);
    float mean = sum / valid;
    f[4 * GD_GATES + 1] = v[valid / 2] / 1000.0f;
    f[4 * GD_GATES + 2] = sqrtf(std::max(0.0f, sq / valid - mean * mean));
  } else {
    f[4 * GD_GATES + 1] = 0;
    f[4 * GD_GATES + 2] = 0;
  }
}

// 0-100 = how sure the model is that someone is seated; GD_AI_NONE without a model or a full window.
static uint8_t pmScore(const PmSample *w, int n) {
#if HAVE_PRESENCE_MODEL
  if (n < PM_WINDOW) return GD_AI_NONE;
  float x[PM_FEATURES];
  pmFeatures(w, n, x);
  for (int i = 0; i < PM_FEATURES; i++) x[i] = (x[i] - pm_mu[i]) / pm_sigma[i];
  float out = pm_b2;
  for (int h = 0; h < PM_HIDDEN; h++) {
    float a = pm_b1[h];
    for (int i = 0; i < PM_FEATURES; i++) a += pm_w1[h][i] * x[i];
    out += pm_w2[h] * (a > 0 ? a : 0);  // ReLU
  }
  float p = 1.0f / (1.0f + expf(-out));  // sigmoid
  return (uint8_t)lroundf(p * 100.0f);
#else
  (void)w;
  (void)n;
  return GD_AI_NONE;
#endif
}
