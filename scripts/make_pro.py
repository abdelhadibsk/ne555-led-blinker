"""Genere kicad/blink.kicad_pro : regles de fabrication, classes de nets, severites.

Aucune severite KiCad n'est abaissee. Les controles que KiCad ignore par defaut
sont au contraire actives en avertissement.
"""
import json, pathlib
def cls(name, prio, **k):
    return {"name": name, "priority": prio, "clearance": 0.3, "track_width": 0.5, "via_diameter": 1.0, "via_drill": 0.5,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.5, "diff_pair_gap": 0.3,
            "diff_pair_via_gap": 0.3, "line_style": 0, "bus_width": 12, "wire_width": 6,
            "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", **k}
warn = lambda *n: {x: "warning" for x in n}
pro = {
 "meta": {"filename": "blink.kicad_pro", "version": 3},
 "board": {"design_settings": {
   "rules": {"min_clearance": 0.2, "min_track_width": 0.25, "min_connection": 0.25, "min_copper_edge_clearance": 0.5,
             "min_hole_clearance": 0.25, "min_hole_to_hole": 0.5, "min_through_hole_diameter": 0.3,
             "min_via_diameter": 0.6, "min_via_annular_width": 0.15, "min_resolved_spokes": 2,
             "min_silk_clearance": 0.0, "min_text_height": 0.8, "min_text_thickness": 0.12},
   "rule_severities": warn("footprint_filters_mismatch", "footprint_type_mismatch", "missing_courtyard",
                           "npth_inside_courtyard", "pth_inside_courtyard",
                           "track_not_centered_on_via", "tuning_profile_track_geometries")}},
 "erc": {"rule_severities": warn("footprint_filter", "four_way_junction", "simulation_model_issue", "single_global_label")},
 "net_settings": {"meta": {"version": 5}, "classes": [cls("Default", 2147483647), cls("Alim", 0, track_width=1.0)],
   "netclass_patterns": [{"netclass": "Alim", "pattern": p} for p in ("VCC", "GND")], "netclass_assignments": None},
}
out = pathlib.Path(__file__).resolve().parent.parent/"kicad"/"blink.kicad_pro"
out.write_text(json.dumps(pro, indent=2) + "\n", encoding="utf-8", newline="\n"); print(out)
