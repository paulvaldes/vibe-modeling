// Reference-only saw side panel: the 15.25 x 4.5 in opening in a thin sheet
// just behind the shroud mounting face (z < 0). Never a print target.

module saw_panel_mockup() {
    pad = panel_flat_band + 30;
    difference() {
        translate([-(opening_w / 2 + pad), -(opening_h / 2 + pad), -mockup_panel_t])
            cube([opening_w + 2 * pad, opening_h + 2 * pad, mockup_panel_t]);
        translate([-opening_w / 2, -opening_h / 2, -mockup_panel_t - 1])
            cube([opening_w, opening_h, mockup_panel_t + 2]);
    }
}
