// delta_table_saw_dust_shroud — scripted export entry point.
//
// part_id map (scad_build.py / scad_build_all.py inject `part_id`):
//   1 -> shroud_half_a          (printable, x <= 0, saw flange on the bed)
//   2 -> shroud_half_b          (printable, x >= 0, saw flange on the bed)
//   3 -> hose_flange            (printable, mating face on the bed)
//   4 -> fit_coupon_shroud_port (printable coupon: port lip, 2 pockets, pin hole)
//   5 -> fit_coupon_hose        (printable coupon: recess and 2 pockets)
//   6 -> fit_coupon_cuff_ring   (printable coupon: 25 mm of the hose cuff)
//   7 -> saw_panel_mockup       (reference only, never printed)
//   90 -> assembly review scene (assembly.json review_dispatch_id)

include <lib/defaults.scad>;
include <parts/dust_shroud.scad>;
include <parts/saw_panel_mockup.scad>;
include <parts/assembly_review.scad>;

review_dispatch_id = 90;

_part_id = part_id;
_view_id = assembly_view_id;
_show_proxies = show_proxies;

if (_part_id == 1) {
    shroud_half_a();
} else if (_part_id == 2) {
    shroud_half_b();
} else if (_part_id == 3) {
    hose_flange();
} else if (_part_id == 4) {
    fit_coupon_shroud_port();
} else if (_part_id == 5) {
    fit_coupon_hose();
} else if (_part_id == 6) {
    fit_coupon_cuff_ring();
} else if (_part_id == 7) {
    saw_panel_mockup();
} else if (_part_id == review_dispatch_id) {
    assembly_review(_view_id, _show_proxies);
} else {
    assert(false, str("Unknown part_id: ", _part_id));
}
