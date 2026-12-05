// 120 mm fan -> 1" PVC (Sch 40) adapter, glove drying system
// ------------------------------------------------------------------
// - Fan sits in a pocket: shroud walls wrap the fan's corners (or the
//   whole perimeter if corner_len >= fan_size/2).
// - Eccentric, flat-bottomed duct: fan, adapter and pipe all sit on
//   the same ground, with the 1" pipe as low as possible so standard
//   fittings on that pipe rest flat on the ground.
//
// Modelling coordinates: fan face of the plate at z = 0, air flows +Z,
// shroud extends to -Z, ground is the plane y = ground_y.
// The exported part is flipped (socket down on the bed, shroud up):
// every overhang is <= ~45 deg, so no supports are needed.
// ------------------------------------------------------------------

/* [Fan] */
fan_size        = 120;    // fan frame, mm square
fan_depth       = 25;     // fan thickness (for reference / shroud)
fan_hole_pitch  = 105;    // screw hole spacing for 120 mm fans
fan_hole_d      = 4.5;    // clearance hole in the seat
fan_bore_d      = 114;    // duct opening at the fan (blade sweep ~113)
plate_t         = 4;      // seat thickness the screws clamp through

/* [Shroud (wrap around the fan)] */
shroud_depth    = 20;     // how far the walls run back over the fan
shroud_wall     = 2.5;
fan_clear       = 0.5;    // per side, between fan frame and walls
corner_len      = 40;     // length of each corner arm along the fan edge
                          // (>= fan_size/2 -> continuous sleeve)
corner_r        = 4;      // outside corner rounding

/* [Screw access] */
// Channels through the solid corners so the fan's own screws can be
// driven from the duct side through the seat into the fan.
access_d        = 10;

/* [PVC] */
pipe_od         = 33.40;  // 1" Sch 40 pipe OD (1.315")
pipe_id         = 26.64;  // 1" Sch 40 pipe ID (1.049") -> pipe stop
socket_clear    = 0.40;   // diametral clearance; slip fit / glue
socket_depth    = 30;
socket_wall     = 3.0;
// Hub OD of the fittings you'll use on the pipe (measure yours;
// 1" Sch 40 hubs are ~40-42 mm).
fitting_hub_od  = 40;

/* [Duct] */
transition_len  = 105;    // plate -> pipe stop (keeps overhangs <= ~45 deg)

/* [Output] */
print_orientation = true; // false = shown as used (standing on ground)

$fn = 128;
eps = 0.01;

pocket    = fan_size + 2*fan_clear;
outer_sq  = pocket + 2*shroud_wall;
ground_y  = -outer_sq/2;
socket_id = pipe_od + socket_clear;
socket_or = socket_id/2 + socket_wall;
pipe_c_h  = max(fitting_hub_od/2, socket_or);   // centerline above ground
pipe_y    = ground_y + pipe_c_h;
z_end     = plate_t + transition_len;
full_len  = shroud_depth + z_end + socket_depth;

echo(str("Pipe centerline height above ground = ", pipe_c_h, " mm"));
echo(str("Overall length = ", full_len, " mm"));

module disk(r, y, z) translate([0, y, z]) cylinder(r = r, h = eps);
module rsq(s, r) offset(r) square(s - 2*r, center = true);

module body_outer() {
    hull() {
        linear_extrude(plate_t) rsq(outer_sq, corner_r);
        disk(pipe_c_h, pipe_y, z_end);       // touches the ground line
    }
}

module duct_inner() {
    hull() {
        disk(fan_bore_d/2, 0, plate_t - eps);
        disk(pipe_id/2, pipe_y, z_end);
    }
    translate([0, 0, -1]) cylinder(d = fan_bore_d, h = plate_t + 1);
}

module screw_holes() {
    for (sx = [-1, 1], sy = [-1, 1])
        translate([sx*fan_hole_pitch/2, sy*fan_hole_pitch/2, 0]) {
            translate([0, 0, -1]) cylinder(d = fan_hole_d, h = plate_t + 2, $fn = 32);
            translate([0, 0, plate_t]) cylinder(d = access_d, h = full_len, $fn = 48);
        }
}

module shroud() {
    arm = min(corner_len + fan_clear + shroud_wall, outer_sq/2);
    translate([0, 0, -shroud_depth])
    linear_extrude(shroud_depth + eps)
    difference() {
        rsq(outer_sq, corner_r);
        square(pocket, center = true);
        if (corner_len < fan_size/2) {
            // open the middle of each side, keep the corners
            gap = outer_sq - 2*arm;
            square([gap, outer_sq + 1], center = true);
            square([outer_sq + 1, gap], center = true);
        }
    }
}

module socket() {
    difference() {
        hull() {
            translate([0, pipe_y, z_end - eps])
                cylinder(r = socket_or, h = socket_depth + eps);
            translate([-socket_or*0.6, ground_y, z_end - eps])
                cube([socket_or*1.2, 1, socket_depth + eps]);
        }
        translate([0, pipe_y, z_end]) cylinder(d = socket_id, h = socket_depth + 1);
        translate([0, pipe_y, z_end + socket_depth - 1.5])
            cylinder(d1 = socket_id, d2 = socket_id + 3, h = 1.5 + eps);
    }
}

module adapter() {
    difference() {
        union() { body_outer(); shroud(); }
        duct_inner();
        screw_holes();
    }
    socket();
}

if (print_orientation)
    translate([0, 0, z_end + socket_depth]) rotate([180, 0, 0]) adapter();
else
    translate([0, 0, -ground_y]) rotate([90, 0, 0]) adapter();
