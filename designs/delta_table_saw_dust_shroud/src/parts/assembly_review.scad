// Product-assembly review scene (part_id 90 = assembly.json review_dispatch_id).
// Render-only; not in parts.json and never exported as a part.
//   view 0: installed — both halves joined at x = 0 on the saw panel, hose
//           flange seated on the port lip (mating face at port_top_z).
//   view 1: exploded — halves pulled apart along x, hose flange lifted.

review_explode_x = 40;
review_explode_z = 80;

module assembly_review(view_id = 0, show_proxies = true) {
    assert(view_id == 0 || view_id == 1, str("unknown review view ", view_id));
    ex = view_id == 1 ? review_explode_x : 0;
    ez = view_id == 1 ? review_explode_z : 0;
    union() {
        translate([-ex, 0, 0]) shroud_half_a();
        translate([ex, 0, 0]) shroud_half_b();
        translate([0, 0, port_top_z + ez]) hose_flange();
        if (show_proxies) saw_panel_mockup();
    }
}
