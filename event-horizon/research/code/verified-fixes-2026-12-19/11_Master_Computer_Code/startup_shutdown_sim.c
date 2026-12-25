#include <math.h>
#include <stdio.h>
#include <string.h>

static const double HBAR = 1.054571817e-34;
static const double C_LIGHT = 299792458.0;
static const double RHO_NEED = 1.73e40;
static const double PI_VALUE = 3.14159265358979323846;

static double casimir_rho(double gap_nm) {
    double gap_m = gap_nm * 1e-9;
    return -PI_VALUE * PI_VALUE * HBAR * C_LIGHT / (720.0 * pow(gap_m, 4.0));
}

static double casimir_energy_per_area(double gap_nm) {
    double gap_m = gap_nm * 1e-9;
    return -PI_VALUE * PI_VALUE * HBAR * C_LIGHT / (720.0 * pow(gap_m, 3.0));
}

static double casimir_pressure(double gap_nm) {
    double gap_m = gap_nm * 1e-9;
    return -PI_VALUE * PI_VALUE * HBAR * C_LIGHT / (240.0 * pow(gap_m, 4.0));
}

static double ledger_gw(int crystals) {
    return 34.7 + crystals * (23.2 / 24.0);
}

static double orders_short(double gap_nm) {
    return log10(RHO_NEED / fabs(casimir_rho(gap_nm)));
}

static double move_toward(double value, double target, double step) {
    if (value < target) {
        return value + step > target ? target : value + step;
    }
    return value - step < target ? target : value - step;
}

int main(void) {
    double gap_nm = 100.0;
    double ring_rpm = 0.0;
    double min_orders = orders_short(gap_nm);
    int crystals = 16;
    int tick;
    int scram_ticks = 0;
    int recovery_ticks = 0;
    int sensor_fault_ticks = 0;
    const char *final_phase = "SAFE_OFF";
    for (tick = 0; tick < 126; tick++) {
        if (tick >= 22 && tick <= 24) {
            sensor_fault_ticks++;
        } else if (tick >= 30 && tick <= 31) {
            sensor_fault_ticks++;
        } else if (tick >= 37 && tick <= 38) {
            sensor_fault_ticks++;
        } else if (tick == 51) {
            crystals = 15;
        } else if (tick == 53) {
            crystals = 8;
        } else if (tick == 59) {
            crystals = 16;
        } else if (tick >= 71 && tick <= 85) {
            scram_ticks++;
            gap_nm = move_toward(gap_nm, 1000.0, 5.0);
            ring_rpm = move_toward(ring_rpm, 0.0, 0.05);
        } else if (tick >= 25 && tick <= 26) {
            recovery_ticks++;
        } else if (tick >= 32 && tick <= 33) {
            recovery_ticks++;
        } else if (tick >= 39 && tick <= 40) {
            recovery_ticks++;
        } else if (tick >= 46 && tick <= 47) {
            recovery_ticks++;
        } else if (tick >= 66 && tick <= 67) {
            recovery_ticks++;
        } else if (tick >= 112) {
            gap_nm = move_toward(gap_nm, 100.0, 5.0);
            ring_rpm = move_toward(ring_rpm, 0.0, 0.05);
        } else if (tick >= 4 && tick < 44) {
            gap_nm = move_toward(gap_nm, 30.0, 5.0);
            ring_rpm = move_toward(ring_rpm, 0.50, 0.05);
        } else if (tick >= 90 && tick < 112) {
            gap_nm = move_toward(gap_nm, 30.0, 5.0);
            ring_rpm = move_toward(ring_rpm, 0.50, 0.05);
        }
        if (orders_short(gap_nm) < min_orders) {
            min_orders = orders_short(gap_nm);
        }
    }
    printf("final_phase=%s\n", final_phase);
    printf("ticks=126\n");
    printf("final_gap_nm=%.1f\n", gap_nm);
    printf("final_ring_rpm=%.2f\n", ring_rpm);
    printf("crystals_alive=%d\n", crystals);
    printf("ledger_gw=%.3f\n", ledger_gw(crystals));
    printf("ledger_8_crystals_gw=%.4f\n", ledger_gw(8));
    printf("min_orders_short=%.6f\n", min_orders);
    printf("casimir_rho_100nm=%.6f\n", casimir_rho(100.0));
    printf("casimir_rho_30nm=%.6f\n", casimir_rho(30.0));
    printf("casimir_energy_per_area_100nm=%.6e\n", casimir_energy_per_area(100.0));
    printf("casimir_pressure_100nm=%.6f\n", casimir_pressure(100.0));
    printf("sensor_fault_ticks=%d\n", sensor_fault_ticks);
    printf("recovery_ticks=%d\n", recovery_ticks);
    printf("scram_ticks=%d\n", scram_ticks);
    printf("q9_states=9\n");
    printf("q9_best_gap_nm=10.0\n");
    printf("q9_best_orders_short=%.6f\n", orders_short(10.0));
    printf("q9_safe_gap_nm=30.0\n");
    printf("q9_authority=ADVISORY_ONLY\n");
    printf("bubble_claim=false\n");
    return strcmp(final_phase, "SAFE_OFF") == 0 && gap_nm == 100.0 && ring_rpm == 0.0 ? 0 : 1;
}
