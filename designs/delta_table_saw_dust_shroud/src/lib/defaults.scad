// delta_table_saw_dust_shroud defaults (all dimensions in mm).
//
// Every value uses the `is_undef(x) ? fallback : x` pattern so the revision
// config (passed by scad_build.py as -D overrides) is authoritative.
//
// Installed coordinate frame == print frame for the shroud halves:
// - z = 0 is the saw's sheet-metal side panel; +z points straight out of the
//   saw toward the hose (the user-chosen port direction).
// - x runs along the 15.25 in opening length; the glued seam is the x = 0 plane.
// - y runs along the 4.5 in opening height.
// - The saw flange is the print bed face for both halves.

// ---- Governance minima ----
minimum_wall_thickness = is_undef(minimum_wall_thickness) ? 3.0 : minimum_wall_thickness;
minimum_structural_overlap = is_undef(minimum_structural_overlap) ? 3.0 : minimum_structural_overlap;
minimum_internal_edge_width = minimum_wall_thickness;
eps = 0.01;

// Dispatch variables: overridden by scad_build -D in place (same-name
// reassignment), which is why main.scad reads them directly.
part_id = is_undef(part_id) ? 1 : part_id;
assembly_view_id = is_undef(assembly_view_id) ? 0 : assembly_view_id;
show_proxies = is_undef(show_proxies) ? true : show_proxies;


// ---- Saw opening (user-measured 2026-12-05: hole size itself) ----
opening_w = is_undef(opening_w) ? 387.35 : opening_w;          // 15.25 in
opening_h = is_undef(opening_h) ? 114.30 : opening_h;          // 4.5 in
panel_flat_band = is_undef(panel_flat_band) ? 25.4 : panel_flat_band; // >= 1 in of flat sheet metal

// ---- Saw mounting flange ----
saw_flange_margin = is_undef(saw_flange_margin) ? 20.0 : saw_flange_margin;
saw_flange_t = is_undef(saw_flange_t) ? 5.0 : saw_flange_t;
screw_hole_d = is_undef(screw_hole_d) ? 4.5 : screw_hole_d;    // #8 / 4.2 mm self-tapper clearance
screw_hole_inset = is_undef(screw_hole_inset) ? 12.0 : screw_hole_inset; // from the opening edge
screw_head_d = is_undef(screw_head_d) ? 8.5 : screw_head_d;    // #8 pan head envelope
// Long-side hole x stations for one half (mirrored to the other half and to
// both long sides): 3 x 2 halves x 2 sides = 12, plus 1 per short end = 14.
screw_x_stations = is_undef(screw_x_stations) ? [30, 110, 180] : screw_x_stations;

// ---- Transition loft ----
loft_wall = is_undef(loft_wall) ? 3.0 : loft_wall;             // normal wall thickness
loft_depth = is_undef(loft_depth) ? 160.0 : loft_depth;        // panel face to loft top
max_overhang_deg = is_undef(max_overhang_deg) ? 45.0 : max_overhang_deg;

// ---- 4 in port ----
port_bore_d = is_undef(port_bore_d) ? 101.6 : port_bore_d;
collar_wall = is_undef(collar_wall) ? 3.0 : collar_wall;
collar_len = is_undef(collar_len) ? 30.0 : collar_len;         // loft top to port flange top
port_flange_d = is_undef(port_flange_d) ? 150.0 : port_flange_d;
port_flange_t = is_undef(port_flange_t) ? 6.0 : port_flange_t;
lip_wall = is_undef(lip_wall) ? 3.0 : lip_wall;
lip_h = is_undef(lip_h) ? 3.0 : lip_h;

// ---- Magnets (user: 5 mm x 2 mm discs) ----
magnet_d = is_undef(magnet_d) ? 5.0 : magnet_d;
magnet_t = is_undef(magnet_t) ? 2.0 : magnet_t;
magnet_pocket_clearance = is_undef(magnet_pocket_clearance) ? 0.2 : magnet_pocket_clearance;
magnet_pocket_extra_depth = is_undef(magnet_pocket_extra_depth) ? 0.2 : magnet_pocket_extra_depth;
magnet_count = is_undef(magnet_count) ? 12 : magnet_count;
magnet_circle_d = is_undef(magnet_circle_d) ? 130.0 : magnet_circle_d;
magnet_phase_deg = is_undef(magnet_phase_deg) ? 15.0 : magnet_phase_deg; // keeps pockets off the seam

// ---- Hose flange ----
hose_flange_t = is_undef(hose_flange_t) ? 11.0 : hose_flange_t; // holds the 45 degree recess ceiling (face-down print)
lip_radial_clearance = is_undef(lip_radial_clearance) ? 0.3 : lip_radial_clearance;
lip_axial_clearance = is_undef(lip_axial_clearance) ? 0.3 : lip_axial_clearance;
cuff_len = is_undef(cuff_len) ? 60.0 : cuff_len;
cuff_od_base = is_undef(cuff_od_base) ? 101.6 : cuff_od_base;
cuff_od_tip = is_undef(cuff_od_tip) ? 100.0 : cuff_od_tip;
cuff_id = is_undef(cuff_id) ? 94.0 : cuff_id;

// ---- Seam alignment (1.75 mm filament pins) and glue lands ----
pin_hole_d = is_undef(pin_hole_d) ? 2.0 : pin_hole_d;
pin_hole_depth = is_undef(pin_hole_depth) ? 8.5 : pin_hole_depth;  // per half; cut 15 mm filament
seam_land_half_w = is_undef(seam_land_half_w) ? 12.0 : seam_land_half_w;
seam_land_t = is_undef(seam_land_t) ? 6.0 : seam_land_t;          // beyond the loft outer face
saw_pad_h = is_undef(saw_pad_h) ? 9.0 : saw_pad_h;                // flange thickness at the seam
loft_pin_z_fraction = is_undef(loft_pin_z_fraction) ? 0.5 : loft_pin_z_fraction;

// ---- Coupons ----
coupon_sector_deg = is_undef(coupon_sector_deg) ? 60.0 : coupon_sector_deg; // from the +y seam plane toward -x
coupon_cuff_ring_len = is_undef(coupon_cuff_ring_len) ? 25.0 : coupon_cuff_ring_len;

// ---- Printer (Bambu Lab P1S) ----
printer_bed_x = is_undef(printer_bed_x) ? 256.0 : printer_bed_x;
printer_bed_y = is_undef(printer_bed_y) ? 256.0 : printer_bed_y;
printer_max_z = is_undef(printer_max_z) ? 256.0 : printer_max_z;

// ---- Mockup ----
mockup_panel_t = is_undef(mockup_panel_t) ? 1.0 : mockup_panel_t;

$fn = is_undef(curve_fn) ? 128 : curve_fn;

// ======================= Derived values =======================
saw_flange_w = opening_w + 2 * saw_flange_margin;
saw_flange_h = opening_h + 2 * saw_flange_margin;
port_bore_r = port_bore_d / 2;
collar_od = port_bore_d + 2 * collar_wall;
lip_od = port_bore_d + 2 * lip_wall;
loft_top_z = loft_depth;
port_top_z = loft_top_z + collar_len;           // port flange mating face
port_flange_bottom_z = port_top_z - port_flange_t;
chamfer_h = (port_flange_d - collar_od) / 2;    // 45 degree supportless underside
shroud_top_z = port_top_z + lip_h;
magnet_pocket_d = magnet_d + magnet_pocket_clearance;
magnet_pocket_depth = magnet_t + magnet_pocket_extra_depth;
recess_d = lip_od + 2 * lip_radial_clearance;
recess_depth = lip_h + lip_axial_clearance;
// The hose flange prints mating face down, so the recess ceiling is a 45 degree
// cone from the recess wall in to the cuff bore instead of a flat, unsupported
// 7 mm annular overhang (Bambu Studio "floating cantilever", 2026-12-05).
recess_ceiling_h = (recess_d - cuff_id) / 2;

// Steepest loft line: rectangle corner to nearest point of the port circle.
loft_corner_run = sqrt(pow(opening_w / 2, 2) + pow(opening_h / 2, 2)) - port_bore_r;
loft_x_run = opening_w / 2 - port_bore_r;
loft_y_run = opening_h / 2 - port_bore_r;
loft_corner_angle = atan(loft_corner_run / loft_depth);
loft_x_angle = atan(loft_x_run / loft_depth);
// Horizontal offset so the slanted planar faces keep loft_wall normal thickness.
loft_offset = loft_wall / cos(loft_x_angle);

function magnet_angle(i) = magnet_phase_deg + i * 360 / magnet_count;
// Inner loft half-height (y) at the seam plane x = 0 for height z.
function loft_inner_y(z) = opening_h / 2 + (port_bore_r - opening_h / 2) * z / loft_depth;

// Seam pin stations [y, z] (each mirrored to -y); pins run along x.
pin_saw_y = opening_h / 2 + loft_offset + 2.5;
pin_saw_z = saw_pad_h / 2;
pin_loft_z = loft_depth * loft_pin_z_fraction;
pin_loft_y = loft_inner_y(pin_loft_z) + (loft_offset + seam_land_t) / 2;
pin_port_y = (lip_od / 2 + port_flange_d / 2) / 2;
pin_port_z = port_top_z - 5.0;
pin_stations = [[pin_saw_y, pin_saw_z], [pin_loft_y, pin_loft_z], [pin_port_y, pin_port_z]];

// Nearest magnet pocket centre distance to the seam plane.
function min_abs(v) = min([for (a = v) abs(a)]);
magnet_seam_clear = min_abs([for (i = [0 : magnet_count - 1])
    magnet_circle_d / 2 * cos(magnet_angle(i))]) - magnet_pocket_d / 2;

// ======================= Assertions =======================
assert(minimum_structural_overlap >= minimum_wall_thickness, "overlap minimum below wall minimum");
assert(loft_wall >= minimum_wall_thickness, "loft wall below minimum");
assert(collar_wall >= minimum_wall_thickness, "collar wall below minimum");
assert(lip_wall >= minimum_wall_thickness, "lip wall below minimum");
assert(saw_flange_t >= minimum_wall_thickness, "saw flange below minimum");
assert(saw_flange_margin <= panel_flat_band, "saw flange wider than the flat sheet-metal band");
assert(loft_corner_angle <= max_overhang_deg,
       str("loft corner overhang ", loft_corner_angle, " deg exceeds ", max_overhang_deg));
assert(chamfer_h <= collar_len - port_flange_t, "port chamfer runs below the loft top");
assert(minimum_structural_overlap <= saw_flange_t, "loft/flange overlap below minimum");
// Screw holes: ligaments to the opening edge and to the flange outer edge.
assert(screw_hole_inset - screw_hole_d / 2 >= minimum_internal_edge_width, "screw hole to opening ligament");
assert(saw_flange_margin - screw_hole_inset - screw_hole_d / 2 >= minimum_internal_edge_width,
       "screw hole to flange edge ligament");
// Screw head must clear the loft outer face (long sides are the tight case).
assert(screw_hole_inset - screw_head_d / 2 - loft_offset >= 1.0, "screw head fouls loft wall");
assert(min(screw_x_stations) - screw_head_d / 2 >= seam_land_half_w + 1.0, "screw head fouls seam land");
assert(max(screw_x_stations) + screw_hole_d / 2 + minimum_internal_edge_width <= saw_flange_w / 2,
       "screw station past flange end");
for (i = [0 : len(screw_x_stations) - 2])
    assert(screw_x_stations[i + 1] - screw_x_stations[i] - screw_hole_d >= minimum_internal_edge_width,
           "screw hole spacing ligament");
// Magnet pockets.
assert(port_flange_t - magnet_pocket_depth >= minimum_wall_thickness, "shroud magnet floor");
assert(hose_flange_t - magnet_pocket_depth >= minimum_wall_thickness, "hose magnet floor");
assert(magnet_circle_d / 2 - magnet_pocket_d / 2 - recess_d / 2 >= minimum_internal_edge_width,
       "magnet pocket to lip recess ligament");
assert(port_flange_d / 2 - magnet_circle_d / 2 - magnet_pocket_d / 2 >= minimum_internal_edge_width,
       "magnet pocket to flange edge ligament");
assert(magnet_circle_d * PI / magnet_count - magnet_pocket_d >= minimum_internal_edge_width,
       "magnet pocket spacing ligament");
assert(magnet_seam_clear >= minimum_internal_edge_width, "magnet pocket too close to the seam");
// Hose flange and cuff.
assert(hose_flange_t >= recess_depth + recess_ceiling_h, "45 degree recess ceiling must stay inside the hose flange disc");
assert(hose_flange_t - minimum_structural_overlap >= recess_depth + recess_ceiling_h - minimum_structural_overlap,
       "cuff root overlap above the recess ceiling");
assert(port_flange_d / 2 - recess_d / 2 >= minimum_wall_thickness, "hose flange ring outside the recess");
assert((cuff_od_tip - cuff_id) / 2 >= minimum_wall_thickness, "cuff tip wall below minimum");
assert(cuff_od_base <= port_flange_d - 2 * minimum_internal_edge_width, "cuff base wider than flange land");
assert(cuff_od_base > cuff_id + 2 * minimum_wall_thickness - eps, "cuff base wall below minimum");
// Pins: every pin hole keeps minimum ligaments.
assert(pin_saw_z - pin_hole_d / 2 >= minimum_internal_edge_width, "saw pin to bed ligament");
assert(saw_pad_h - pin_saw_z - pin_hole_d / 2 >= minimum_internal_edge_width, "saw pin to pad top ligament");
assert(pin_saw_y - pin_hole_d / 2 - opening_h / 2 >= minimum_internal_edge_width, "saw pin to opening ligament");
assert(saw_flange_h / 2 - pin_saw_y - pin_hole_d / 2 >= minimum_internal_edge_width, "saw pin to flange edge ligament");
assert((loft_offset + seam_land_t) / 2 - pin_hole_d / 2 - 0.5 >= minimum_internal_edge_width,
       "loft pin ligament (0.5 mm allowance for loft taper over the hole)");
assert(pin_port_y - pin_hole_d / 2 - lip_od / 2 >= minimum_internal_edge_width, "port pin to bore ligament");
assert(port_flange_d / 2 - pin_port_y - pin_hole_d / 2 >= minimum_internal_edge_width, "port pin to flange edge ligament");
assert(port_top_z - pin_port_z - pin_hole_d / 2 >= minimum_internal_edge_width, "port pin to mating face ligament");
assert(seam_land_half_w >= minimum_wall_thickness, "seam land narrower than minimum");
assert(len([for (i = [0 : magnet_count - 1]) let(a = magnet_angle(i)) if (a > 90 && a < 90 + coupon_sector_deg) a]) >= 2,
       "coupon sector must contain at least two magnet pockets");
assert(pin_hole_depth + minimum_internal_edge_width <= seam_land_half_w, "pin hole runs past the seam land");
// Build volume (P1S): each half lies saw-flange down.
assert(saw_flange_w / 2 <= printer_bed_x && saw_flange_h <= printer_bed_y, "half footprint exceeds P1S bed");
assert(shroud_top_z <= printer_max_z, "half height exceeds P1S");
assert(port_flange_d <= printer_bed_x && hose_flange_t + cuff_len <= printer_max_z, "hose flange exceeds P1S");
