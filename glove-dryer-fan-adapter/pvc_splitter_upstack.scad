// 1" PVC horizontal splitter with two vertical up-stacks, glove dryer
// ------------------------------------------------------------------
// Sits flat on the ground. The main 1" run passes straight through
// (socket in, socket out). Air is also pulled off both sides
// horizontally; each side arm runs outward, turns 90 deg up and ends
// in a vertical socket for a 1" PVC up-stack. The two up-stack pipes
// have stack_clear of clear space between them.
//
// Main run along Y, side arms along +/-X, ground at z = 0.
// Print as modelled (flat bottom on the bed); no supports needed.
// ------------------------------------------------------------------
include <pvc_common.scad>

/* [Layout] */
stack_clear = 101.6;  // 4" clear between the two up-stack PIPES (surface to surface)
bend_r      = 25;     // centerline radius of the 90 deg turn up
hub_half    = 22;     // half-length of the center hub (pipe stops at its ends)

$fn = 96;

xc       = (stack_clear + pipe_od)/2;   // up-stack centerline from main axis
up_z0    = pipe_c_h + bend_r;           // bottom of the vertical socket
up_top   = up_z0 + socket_depth;
main_len = 2*(hub_half + socket_depth);
bore_r   = pipe_id/2;

echo(str("Up-stack centers ", 2*xc, " mm apart; socket bottom at ", up_z0,
         " mm, top at ", up_top, " mm"));
echo(str("Footprint ", 2*(xc + socket_or), " x ", main_len, " mm"));

// --- helpers -------------------------------------------------------
module along_y(len)   // 2D profile extruded along Y, centered
    rotate([90, 0, 0]) linear_extrude(len, center = true) children();
module along_x(x0, x1)
    translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();

// 90 deg bend: from the horizontal arm (ending at x = xc - bend_r)
// curving up to vertical at x = xc. Teardrop peak stays on the inside.
module bend_bore() {
    multmatrix([[0, 1, 0, xc - bend_r],
                [0, 0,-1, 0],
                [-1,0, 0, pipe_c_h + bend_r],
                [0, 0, 0, 1]])
        rotate_extrude(angle = 90, $fn = 96)
            translate([bend_r, 0]) rotate(90) teardrop2d(bore_r);
}

// --- one side arm (+X) ---------------------------------------------
module arm_outer() {
    hull() {
        along_x(0, xc) tube_outer2d(socket_or);
        translate([xc, 0, 0]) cylinder(r = socket_or, h = up_top);
    }
}

module arm_inner() {
    along_x(0, xc - bend_r + eps) translate([0, pipe_c_h]) teardrop2d(bore_r);
    bend_bore();
    // vertical socket with pipe stop ledge and lead-in chamfer
    translate([xc, 0, up_z0 - eps]) cylinder(d = socket_id, h = socket_depth + 1);
    translate([xc, 0, up_top - 1.5]) cylinder(d1 = socket_id, d2 = socket_id + 3, h = 1.5 + eps);
}

// --- main through-run ----------------------------------------------
module main_outer() along_y(main_len) tube_outer2d(socket_or);

module main_inner() {
    along_y(main_len + 2) translate([0, pipe_c_h]) teardrop2d(bore_r);
    for (s = [-1, 1]) {
        // sockets
        translate([0, s*(hub_half + socket_depth/2 + 0.5), 0])
            along_y(socket_depth + 1) translate([0, pipe_c_h]) teardrop2d(socket_id/2);
        // lead-in chamfer at each mouth
        translate([0, s*(main_len/2), pipe_c_h])
            rotate([s > 0 ? -90 : 90, 0, 0]) translate([0, 0, -1.5])
                cylinder(d1 = socket_id, d2 = socket_id + 3, h = 1.5 + eps);
    }
}

module splitter() {
    difference() {
        union() {
            main_outer();
            arm_outer();
            mirror([1, 0, 0]) arm_outer();
        }
        main_inner();
        arm_inner();
        mirror([1, 0, 0]) arm_inner();
        translate([0, 0, -50]) cube(100, center = true);   // dead-flat bottom
    }
}

splitter();
