// 120 mm fan -> 1" PVC (Sch 40) adapter, glove drying system
// ------------------------------------------------------------------
// The fan stands on its edge on the ground. The duct is an
// eccentric (flat-bottomed) reducer, so the 1" pipe exits as low as
// possible: the pipe centerline sits at the height that lets standard
// 1" fittings (tees, elbows, couplings) on that pipe rest flat on the
// same ground the fan and adapter stand on.
//
// Modelled in PRINT orientation: fan flange flat on the bed (z = 0),
// air flows +Z, the "ground" in use is the plane y = -fan_size/2.
// No supports needed (all overhangs <= ~45 deg).
// ------------------------------------------------------------------

/* [Fan] */
fan_size        = 120;    // fan frame, mm square
fan_hole_pitch  = 105;    // screw hole spacing for 120 mm fans
fan_hole_d      = 4.5;    // clearance for M4 / fan screws
fan_bore_d      = 114;    // duct opening at the fan (blade sweep ~113)
flange_t        = 4;      // flange plate thickness
flange_corner_r = 4;

/* [PVC] */
pipe_od         = 33.40;  // 1" Sch 40 pipe OD (1.315")
pipe_id         = 26.64;  // 1" Sch 40 pipe ID (1.049") -> pipe stop
socket_clear    = 0.40;   // diametral clearance; slip fit / glue
socket_depth    = 30;     // how far the pipe goes in
socket_wall     = 3.0;
// Outside diameter of the hubs of the fittings you will use on the
// pipe (measure yours with calipers; 1" Sch 40 hubs are ~40-42 mm).
// Pipe centerline = max(fitting_hub_od/2, socket outer radius).
fitting_hub_od  = 40;

/* [Duct] */
transition_len  = 95;     // fan face -> pipe stop (>= ~85 keeps overhangs <= 45 deg)

$fn = 128;
eps = 0.01;

socket_id = pipe_od + socket_clear;
socket_or = socket_id/2 + socket_wall;
pipe_c_h  = max(fitting_hub_od/2, socket_or);   // centerline above ground
ground_y  = -fan_size/2;
pipe_y    = ground_y + pipe_c_h;                 // pipe center (model y)
z_end     = flange_t + transition_len;

echo(str("Pipe centerline height above ground = ", pipe_c_h, " mm"));
echo(str("Overall length = ", z_end + socket_depth, " mm"));

module disk(r, y, z) translate([0, y, z]) cylinder(r = r, h = eps);

module rounded_square(s, r)
    offset(r) square(s - 2*r, center = true);

module flange() {
    difference() {
        linear_extrude(flange_t) rounded_square(fan_size, flange_corner_r);
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*fan_hole_pitch/2, sy*fan_hole_pitch/2, -1])
                cylinder(d = fan_hole_d, h = flange_t + 2, $fn = 32);
    }
}

// outer shell of the eccentric reducer; flat along the ground line
module duct_outer() {
    hull() {
        disk(fan_size/2, 0, flange_t - eps);
        disk(pipe_c_h, pipe_y, z_end);   // r = pipe_c_h -> touches ground
    }
}

module duct_inner() {
    hull() {
        disk(fan_bore_d/2, 0, flange_t - eps);
        disk(pipe_id/2, pipe_y, z_end);
    }
    translate([0, 0, -1]) cylinder(d = fan_bore_d, h = flange_t + 1);
}

module socket() {
    difference() {
        hull() {
            translate([0, pipe_y, z_end - eps])
                cylinder(r = socket_or, h = socket_depth + eps);
            // keel so the socket bottom is on the ground line even if
            // pipe_c_h > socket_or (large fittings)
            translate([-socket_or*0.6, ground_y, z_end - eps])
                cube([socket_or*1.2, 1, socket_depth + eps]);
        }
        // pipe bore with small lead-in chamfer at the mouth
        translate([0, pipe_y, z_end]) cylinder(d = socket_id, h = socket_depth + 1);
        translate([0, pipe_y, z_end + socket_depth - 1.5])
            cylinder(d1 = socket_id, d2 = socket_id + 3, h = 1.5 + eps);
    }
}

module adapter() {
    difference() {
        union() {
            flange();
            duct_outer();
        }
        duct_inner();
    }
    socket();
}

adapter();
