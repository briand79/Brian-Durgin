#include <math.h>
#include <stdio.h>
#include <string.h>

static const double HBAR = 1.054571817e-34;
static const double C_LIGHT = 299792458.0;
static const double RHO_NEED = 1.73e40;
static const double SAFE_MIN_GAP_M = 30e-9;
static const double MAX_STEP_M = 5e-9;

static double clampd(double value, double low, double high) {
    if (!isfinite(value)) return high;
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

static double casimir_abs(double gap_m) {
    double pi = acos(-1.0);
    if (!isfinite(gap_m) || gap_m <= 0.0) return NAN;
    return pi * pi * HBAR * C_LIGHT / (720.0 * pow(gap_m, 4.0));
}

int main(int argc, char **argv) {
    double gap_m = 100e-9;
    double ring_rpm = 0.50;
    int crystals = 16;
    int estop = 0;
    int vacuum_ok = 1;
    int operator_ok = 1;
    int laws_ok = 1;
    int sensor_fault = 0;
    const char *mode = "HOLD_SOURCE_OPEN";
    int tick;
    if (argc > 2) {
        fprintf(stderr, "error: expected at most 1 scenario argument\n");
        return 2;
    }
    if (argc == 2) {
        if (strcmp(argv[1], "estop") == 0) estop = 1;
        else if (strcmp(argv[1], "vacuum") == 0) vacuum_ok = 0;
        else if (strcmp(argv[1], "operator") == 0) operator_ok = 0;
        else if (strcmp(argv[1], "law") == 0) laws_ok = 0;
        else if (strcmp(argv[1], "sensor") == 0) sensor_fault = 1;
        else if (strcmp(argv[1], "crystals8") == 0) crystals = 8;
        else if (strcmp(argv[1], "nominal") == 0) { }
        else {
            fprintf(stderr, "error: unknown scenario '%s'\n", argv[1]);
            return 2;
        }
    }
    for (tick = 0; tick < 20; tick++) {
        if (estop) {
            mode = "SCRAM";
            gap_m = clampd(gap_m + MAX_STEP_M, SAFE_MIN_GAP_M, 1000e-9);
            ring_rpm = clampd(ring_rpm - 0.05, 0.0, 0.50);
        } else if (sensor_fault) {
            mode = "HOLD_SENSOR_FAULT";
        } else if (!laws_ok || !operator_ok) {
            mode = "HOLD_REFUSED";
        } else if (!vacuum_ok) {
            mode = "HOLD_VACUUM";
        } else {
            mode = "HOLD_SOURCE_OPEN";
            gap_m = clampd(gap_m - MAX_STEP_M, SAFE_MIN_GAP_M, 1000e-9);
        }
    }
    {
        double supplied = casimir_abs(gap_m);
        double orders = log10(RHO_NEED / supplied);
        double ledger = 34.7 + (double)crystals * (23.2 / 24.0);
        printf("{\"mode\":\"%s\",\"final_gap_nm\":%.3f,\"ring_rpm\":%.2f,\"orders_short\":%.4f,\"ledger_gw\":%.3f,\"bubble_claim\":false}\n", mode, gap_m * 1e9, ring_rpm, orders, ledger);
    }
    return 0;
}
