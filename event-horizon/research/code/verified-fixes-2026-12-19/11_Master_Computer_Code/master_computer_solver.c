#include <math.h>
#include <stdbool.h>
#include <stddef.h>

typedef enum { SOLVE_READY, SOLVE_HOLD_SOURCE_OPEN, SOLVE_HOLD_REFUSED, SOLVE_HOLD_VACUUM, SOLVE_SCRAM } solve_state_t;
typedef struct { double gap_m; double speed_fraction_c; int crystals_alive; double extra_negative_rho; bool vacuum_ok; bool operator_permission; bool eight_laws_ok; bool estop; bool all_stop; } sense_t;
typedef struct { solve_state_t state; double rho_need; double rho_casimir; double rho_gap; double orders_short; double ledger_gw; } result_t;

double casimir_rho(double gap_m) {
    const double hbar = 1.054571817e-34;
    const double c = 299792458.0;
    const double pi = 3.14159265358979323846;
    if (!isfinite(gap_m) || gap_m <= 0.0) return NAN;
    return -pi * pi * hbar * c / (720.0 * pow(gap_m, 4.0));
}

double rho_need(double speed_fraction_c) {
    if (!isfinite(speed_fraction_c) || speed_fraction_c < 0.0 || speed_fraction_c > 1.0) return NAN;
    return 1.73e40 * speed_fraction_c * speed_fraction_c;
}

double ledger_gw(int crystals_alive) {
    if (crystals_alive < 0 || crystals_alive > 16) return NAN;
    return 34.7 + (double)crystals_alive * (23.2 / 24.0);
}

result_t solve_startup(sense_t sense) {
    result_t result;
    double supplied;
    bool inputs_valid = isfinite(sense.gap_m) && sense.gap_m > 0.0
        && isfinite(sense.speed_fraction_c) && sense.speed_fraction_c >= 0.0 && sense.speed_fraction_c <= 1.0
        && isfinite(sense.extra_negative_rho) && sense.extra_negative_rho >= 0.0
        && sense.crystals_alive >= 0 && sense.crystals_alive <= 16;

    result.rho_casimir = casimir_rho(sense.gap_m);
    result.rho_need = rho_need(sense.speed_fraction_c);
    result.ledger_gw = ledger_gw(sense.crystals_alive);

    if (!inputs_valid || !isfinite(result.rho_casimir) || !isfinite(result.rho_need)) {
        result.rho_gap = NAN;
        result.orders_short = NAN;
        if (sense.estop || sense.all_stop) {
            result.state = SOLVE_SCRAM;
        } else {
            result.state = SOLVE_HOLD_REFUSED;
        }
        return result;
    }

    supplied = fabs(result.rho_casimir) + sense.extra_negative_rho;
    result.rho_gap = result.rho_need - supplied;
    result.orders_short = (supplied > 0.0 && result.rho_gap > 0.0) ? log10(result.rho_need / supplied) : 0.0;

    if (sense.estop || sense.all_stop) result.state = SOLVE_SCRAM;
    else if (!sense.eight_laws_ok || !sense.operator_permission) result.state = SOLVE_HOLD_REFUSED;
    else if (!sense.vacuum_ok) result.state = SOLVE_HOLD_VACUUM;
    else if (!(result.rho_gap <= 0.0)) result.state = SOLVE_HOLD_SOURCE_OPEN;
    else result.state = SOLVE_READY;
    return result;
}

int main(void) {
    sense_t sense = {100e-9, 1.0, 16, 0.0, true, true, true, false, false};
    result_t result = solve_startup(sense);
    if (result.state != SOLVE_HOLD_SOURCE_OPEN) return 1;
    if (fabs(result.ledger_gw - (34.7 + 16.0 * 23.2 / 24.0)) > 1e-9) return 2;
    if (fabs(fabs(result.rho_casimir) - 4.334) / 4.334 > 0.01) return 3;
    if (fabs(result.orders_short - 39.6) > 0.05) return 4;
    sense.extra_negative_rho = 1.73e40;
    result = solve_startup(sense);
    if (result.state != SOLVE_READY) return 5;
    return 0;
}
