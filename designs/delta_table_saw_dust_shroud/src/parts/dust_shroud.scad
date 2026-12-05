// Dust shroud body, halves, hose flange, and fit coupons.
// Single owner: `shroud_body()` is the one unsplit product geometry; the two
// printable halves and the port coupon are intersections of it, so the seam,
// pins, pockets, and lip can never drift between parts.

// Cutter extents are sized to the part (not a huge constant) because OpenSCAD
// preview framing (--viewall in the build PNGs) includes intersection operands.
cut_x = saw_flange_w / 2 + 2;
cut_y = saw_flange_h + 4;
cut_z = shroud_top_z + 4;
sector_r = port_flange_d / 2 + 2;

module rect_slab(w, h, z) translate([-w / 2, -h / 2, z]) cube([w, h, eps]);
module circle_slab(d, z) translate([0, 0, z]) cylinder(d = d, h = eps);

// Hull loft from the saw rectangle (z = 0) to a circle at the loft top,
// grown outward by `grow` (horizontal offset).
module loft_hull(grow, z0 = 0) {
    hull() {
        rect_slab(opening_w + 2 * grow, opening_h + 2 * grow, z0);
        circle_slab(port_bore_d + 2 * grow, loft_top_z);
    }
}

// Air path: mouth equals the saw opening, bore equals the 4 in port.
module air_void() {
    hull() {
        rect_slab(opening_w, opening_h, -1);
        rect_slab(opening_w, opening_h, 0);
        circle_slab(port_bore_d, loft_top_z);
    }
    translate([0, 0, loft_top_z - 1]) cylinder(d = port_bore_d, h = shroud_top_z - loft_top_z + 2);
}

module saw_flange() {
    translate([-saw_flange_w / 2, -saw_flange_h / 2, 0])
        cube([saw_flange_w, saw_flange_h, saw_flange_t]);
}

// Exterior glue land / pin boss along the x = 0 seam (loft rib + flange pad).
module seam_land() {
    intersection() {
        translate([-seam_land_half_w, -cut_y / 2, -1]) cube([2 * seam_land_half_w, cut_y, cut_z]);
        union() {
            loft_hull(loft_offset + seam_land_t);
            translate([-saw_flange_w / 2, -saw_flange_h / 2, 0])
                cube([saw_flange_w, saw_flange_h, saw_pad_h]);
        }
    }
}

module port_collar_and_flange() {
    // Collar overlaps the loft top by minimum_structural_overlap.
    translate([0, 0, loft_top_z - minimum_structural_overlap])
        cylinder(d = collar_od, h = port_top_z - loft_top_z + minimum_structural_overlap);
    // 45 degree supportless chamfer under the flange.
    translate([0, 0, port_flange_bottom_z - chamfer_h])
        cylinder(d1 = collar_od, d2 = port_flange_d, h = chamfer_h + eps);
    translate([0, 0, port_flange_bottom_z]) cylinder(d = port_flange_d, h = port_flange_t);
    // Registration lip, rooted into the flange by minimum_structural_overlap.
    translate([0, 0, port_top_z - minimum_structural_overlap])
        cylinder(d = lip_od, h = lip_h + minimum_structural_overlap);
}

module screw_holes() {
    for (sx = [-1, 1], sy = [-1, 1], s = screw_x_stations)
        translate([sx * s, sy * (opening_h / 2 + screw_hole_inset), -1])
            cylinder(d = screw_hole_d, h = saw_flange_t + 2, $fn = 32);
    for (sx = [-1, 1])
        translate([sx * (opening_w / 2 + screw_hole_inset), 0, -1])
            cylinder(d = screw_hole_d, h = saw_flange_t + 2, $fn = 32);
}

module magnet_pockets(face_z, direction) {
    // direction = -1 cuts down from a top face, +1 cuts up from a bottom face.
    for (i = [0 : magnet_count - 1])
        rotate([0, 0, magnet_angle(i)])
            translate([magnet_circle_d / 2, 0,
                       direction < 0 ? face_z - magnet_pocket_depth : face_z - 1])
                cylinder(d = magnet_pocket_d, h = magnet_pocket_depth + 1, $fn = 32);
}

module seam_pin_holes() {
    for (st = pin_stations, sy = [-1, 1])
        translate([-pin_hole_depth, sy * st[0], st[1]])
            rotate([0, 90, 0]) cylinder(d = pin_hole_d, h = 2 * pin_hole_depth, $fn = 24);
}

module shroud_body() {
    difference() {
        union() {
            saw_flange();
            loft_hull(loft_offset);
            seam_land();
            port_collar_and_flange();
        }
        air_void();
        screw_holes();
        magnet_pockets(port_top_z, -1);
        seam_pin_holes();
    }
}

module shroud_half(side) {
    // side = -1 -> half A (x <= 0), +1 -> half B (x >= 0). Saw flange on the bed.
    intersection() {
        shroud_body();
        translate([side < 0 ? -cut_x : 0, -cut_y / 2, -1]) cube([cut_x, cut_y, cut_z]);
    }
}

module shroud_half_a() shroud_half(-1);
module shroud_half_b() shroud_half(1);

// ---------------- Hose flange ----------------
module hose_cuff() {
    translate([0, 0, hose_flange_t - minimum_structural_overlap])
        cylinder(d1 = cuff_od_base, d2 = cuff_od_tip, h = cuff_len + minimum_structural_overlap);
}

// Mating face at z = 0 (print face down); cuff points +z.
module hose_flange() {
    difference() {
        union() {
            cylinder(d = port_flange_d, h = hose_flange_t);
            hose_cuff();
        }
        translate([0, 0, -1]) cylinder(d = cuff_id, h = hose_flange_t + cuff_len + 2);
        translate([0, 0, -1]) cylinder(d = recess_d, h = recess_depth + 1);
        // 45 degree supportless recess ceiling down to the cuff bore.
        translate([0, 0, recess_depth - eps])
            cylinder(d1 = recess_d, d2 = cuff_id, h = recess_ceiling_h + eps);
        magnet_pockets(0, 1);
    }
}

// ---------------- Fit coupons ----------------
module coupon_sector(h) {
    // Starts on the x = 0 seam plane so the seam pin hole opens on the cut
    // face exactly as on the halves; spans two magnet pockets (105, 135 deg).
    a0 = 90;
    a1 = 90 + coupon_sector_deg;
    linear_extrude(height = h)
        polygon(concat([[0, 0]], [for (a = [a0 : 2 : a1]) sector_r * [cos(a), sin(a)]]));
}

coupon_port_h = 10.0;

module fit_coupon_shroud_port() {
    translate([0, 0, -(port_top_z - coupon_port_h)])
        intersection() {
            shroud_body();
            translate([0, 0, port_top_z - coupon_port_h]) coupon_sector(coupon_port_h + lip_h + 1);
        }
}

module fit_coupon_hose() {
    intersection() {
        hose_flange();
        translate([0, 0, -1]) coupon_sector(hose_flange_t + 1);
    }
}

module fit_coupon_cuff_ring() {
    translate([0, 0, -hose_flange_t])
        difference() {
            intersection() {
                hose_cuff();
                translate([0, 0, hose_flange_t]) cylinder(d = cuff_od_base + 2, h = coupon_cuff_ring_len);
            }
            translate([0, 0, hose_flange_t - 1]) cylinder(d = cuff_id, h = coupon_cuff_ring_len + 2);
        }
}
