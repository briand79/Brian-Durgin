import json
import math
import os

LN10 = math.log(10.0)

RECORD = {
    "orders_at_100m": 12.89,
    "orders_at_crew_plane": 13.07,
    "orders_at_bridge": 12.12,
    "crew_plane_m": 81.03,
    "bridge_plane_m": 243.08,
    "reference_plane_m": 100.0,
    "ship_mass_t": 151696.0,
    "disc_radius_m": 15.0,
    "standoff_m": 20.0,
    "hull_corner_radius_m": 56.27,
    "blanket_outer_radius_m": 5.8,
    "blanket_neutron_removal_fraction": 0.7245,
    "blanket_credit_taken": False,
}

LAYER2 = {
    "name": "Borated polyethylene",
    "role": "Hydrogen-rich moderation and thermal capture",
    "density_kg_m3": 950.0,
    "sigma_removal_per_cm_design": 0.120,
    "sigma_removal_per_cm_low": 0.100,
    "sigma_removal_per_cm_high": 0.140,
    "thickness_m": 3.00,
}

LAYER3 = {
    "name": "Lead",
    "role": "Dense gamma attenuation",
    "density_kg_m3": 11340.0,
    "sigma_removal_per_cm_design": 0.036,
    "sigma_removal_per_cm_low": 0.025,
    "sigma_removal_per_cm_high": 0.045,
    "gamma_mu_over_rho_cm2_g_design": 0.044,
    "gamma_mu_over_rho_cm2_g_low": 0.040,
    "gamma_energy_MeV": 2.2,
    "thickness_m": 0.40,
}

GAMMA_TARGET_ORDERS = 6.0
STRUCTURE_FRACTION = 0.10


def attenuation_orders(sigma_per_cm, thickness_m):
    return sigma_per_cm * thickness_m * 100.0 / LN10


def transmission(sigma_per_cm, thickness_m):
    return math.exp(-sigma_per_cm * thickness_m * 100.0)


def thickness_for_orders(sigma_per_cm, orders):
    return orders * LN10 / (sigma_per_cm * 100.0)


def disc_area_m2(radius_m):
    return math.pi * radius_m * radius_m


def layer_volume_m3(radius_m, thickness_m):
    return disc_area_m2(radius_m) * thickness_m


def layer_mass_t(radius_m, thickness_m, density_kg_m3):
    return layer_volume_m3(radius_m, thickness_m) * density_kg_m3 / 1000.0


def shadow_radius_m(disc_radius_m, plane_m, standoff_m):
    return disc_radius_m * plane_m / standoff_m


def required_disc_radius_m(corner_radius_m, plane_m, standoff_m):
    return corner_radius_m * standoff_m / plane_m


def gamma_mu_per_cm(mu_over_rho_cm2_g, density_kg_m3):
    return mu_over_rho_cm2_g * density_kg_m3 / 1000.0


def layer2_orders(sigma_key):
    return attenuation_orders(LAYER2[sigma_key], LAYER2["thickness_m"])


def layer3_neutron_orders(sigma_key):
    return attenuation_orders(LAYER3[sigma_key], LAYER3["thickness_m"])


def total_neutron_orders(sigma_key2, sigma_key3):
    return layer2_orders(sigma_key2) + layer3_neutron_orders(sigma_key3)


def gamma_orders(mu_key):
    mu = gamma_mu_per_cm(LAYER3[mu_key], LAYER3["density_kg_m3"])
    return attenuation_orders(mu, LAYER3["thickness_m"])


def stack_geometry():
    start2 = RECORD["standoff_m"]
    end2 = start2 + LAYER2["thickness_m"]
    end3 = end2 + LAYER3["thickness_m"]
    return {
        "layer2_start_m_from_core": start2,
        "layer2_end_m_from_core": end2,
        "layer3_start_m_from_core": end2,
        "layer3_end_m_from_core": end3,
        "stack_total_thickness_m": end3 - start2,
        "clearance_from_blanket_outer_m": start2 - RECORD["blanket_outer_radius_m"],
        "distance_from_stack_back_to_crew_plane_m": RECORD["crew_plane_m"] - end3,
    }


def design_point():
    area = disc_area_m2(RECORD["disc_radius_m"])
    m2 = layer_mass_t(RECORD["disc_radius_m"], LAYER2["thickness_m"], LAYER2["density_kg_m3"])
    m3 = layer_mass_t(RECORD["disc_radius_m"], LAYER3["thickness_m"], LAYER3["density_kg_m3"])
    total_orders = total_neutron_orders("sigma_removal_per_cm_design", "sigma_removal_per_cm_design")
    reqs = {
        "crew_plane": RECORD["orders_at_crew_plane"],
        "reference_100m": RECORD["orders_at_100m"],
        "bridge": RECORD["orders_at_bridge"],
    }
    margins = {k: total_orders - v for k, v in reqs.items()}
    material = m2 + m3
    system = material * (1.0 + STRUCTURE_FRACTION)
    return {
        "disc_area_m2": area,
        "layer2": {
            "material": LAYER2["name"],
            "thickness_m": LAYER2["thickness_m"],
            "volume_m3": layer_volume_m3(RECORD["disc_radius_m"], LAYER2["thickness_m"]),
            "mass_t": m2,
            "neutron_orders_design": layer2_orders("sigma_removal_per_cm_design"),
        },
        "layer3": {
            "material": LAYER3["name"],
            "thickness_m": LAYER3["thickness_m"],
            "volume_m3": layer_volume_m3(RECORD["disc_radius_m"], LAYER3["thickness_m"]),
            "mass_t": m3,
            "neutron_orders_design": layer3_neutron_orders("sigma_removal_per_cm_design"),
            "gamma_orders_design": gamma_orders("gamma_mu_over_rho_cm2_g_design"),
            "gamma_orders_low": gamma_orders("gamma_mu_over_rho_cm2_g_low"),
            "gamma_target_orders_assumption": GAMMA_TARGET_ORDERS,
        },
        "total_neutron_orders_design": total_orders,
        "total_transmission_design": transmission(
            LAYER2["sigma_removal_per_cm_design"], LAYER2["thickness_m"]
        ) * transmission(LAYER3["sigma_removal_per_cm_design"], LAYER3["thickness_m"]),
        "requirements_orders": reqs,
        "margins_orders": margins,
        "mass_material_t": material,
        "structure_allowance_t": material * STRUCTURE_FRACTION,
        "mass_system_t": system,
        "ship_record_total_t_UNCHANGED": RECORD["ship_mass_t"],
        "beside_total_material_t": RECORD["ship_mass_t"] + material,
        "beside_total_system_t": RECORD["ship_mass_t"] + system,
        "pct_increase_system_if_added": 100.0 * system / RECORD["ship_mass_t"],
    }


def sigma_cases():
    out = {}
    for tag, k2, k3 in [
        ("low", "sigma_removal_per_cm_low", "sigma_removal_per_cm_low"),
        ("design", "sigma_removal_per_cm_design", "sigma_removal_per_cm_design"),
        ("high", "sigma_removal_per_cm_high", "sigma_removal_per_cm_high"),
    ]:
        total = total_neutron_orders(k2, k3)
        out[tag] = {
            "layer2_orders": layer2_orders(k2),
            "layer3_orders": layer3_neutron_orders(k3),
            "total_orders": total,
            "margin_vs_crew_plane_orders": total - RECORD["orders_at_crew_plane"],
            "passes_crew_plane": total >= RECORD["orders_at_crew_plane"],
        }
    return out


def thickness_sweep():
    rows = {}
    for t in (2.0, 2.5, 3.0, 3.5):
        o2 = attenuation_orders(LAYER2["sigma_removal_per_cm_design"], t)
        o3 = layer3_neutron_orders("sigma_removal_per_cm_design")
        rows[str(t)] = {
            "layer2_thickness_m": t,
            "layer2_orders": o2,
            "total_orders_with_design_layer3": o2 + o3,
            "layer2_mass_t": layer_mass_t(RECORD["disc_radius_m"], t, LAYER2["density_kg_m3"]),
        }
    return rows


def main():
    results = {
        "record": RECORD,
        "layer2_assumptions": LAYER2,
        "layer3_assumptions": LAYER3,
        "gamma_target_orders_assumption": GAMMA_TARGET_ORDERS,
        "structure_fraction_assumption": STRUCTURE_FRACTION,
        "design_point": design_point(),
        "stack_geometry": stack_geometry(),
        "shadow": {
            "shadow_radius_at_crew_plane_m": shadow_radius_m(
                RECORD["disc_radius_m"], RECORD["crew_plane_m"], RECORD["standoff_m"]
            ),
            "shadow_radius_at_bridge_m": shadow_radius_m(
                RECORD["disc_radius_m"], RECORD["bridge_plane_m"], RECORD["standoff_m"]
            ),
            "required_disc_radius_for_crew_plane_m": required_disc_radius_m(
                RECORD["hull_corner_radius_m"], RECORD["crew_plane_m"], RECORD["standoff_m"]
            ),
            "hull_corner_radius_m": RECORD["hull_corner_radius_m"],
        },
        "sigma_cases": sigma_cases(),
        "thickness_sweep_layer2": thickness_sweep(),
        "blanket_credit": {
            "blanket_neutron_removal_fraction_from_blanket_study": RECORD["blanket_neutron_removal_fraction"],
            "credit_taken_in_this_study": False,
            "design_target_orders_unchanged": RECORD["orders_at_crew_plane"],
            "note": "Requirements of record are used at full value. Blanket removal is unclaimed margin, not credited attenuation.",
        },
        "layer2_thickness_needed_for_crew_requirement_alone_m": thickness_for_orders(
            LAYER2["sigma_removal_per_cm_design"],
            RECORD["orders_at_crew_plane"],
        ),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results


if __name__ == "__main__":
    main()
