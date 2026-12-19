// Shared 1" Sch 40 PVC dimensions for the glove dryer parts.
// Keep these matched to fan120_to_1in_pvc.scad.
pipe_od        = 33.40;   // 1" Sch 40 pipe OD (1.315")
pipe_id        = 26.64;   // 1" Sch 40 pipe ID (1.049")
socket_clear   = 0.40;    // diametral clearance for printed sockets
socket_depth   = 30;
socket_wall    = 3.0;
fitting_hub_od = 40;      // hub OD of your 1" fittings (measure)

socket_id = pipe_od + socket_clear;
socket_or = socket_id/2 + socket_wall;            // 19.9 mm
pipe_c_h  = max(fitting_hub_od/2, socket_or);     // pipe centerline above ground

eps = 0.01;

// Horizontal bores are teardrops (peak up, top flattened at r+1 mm)
// so they print flat on the bed without supports. A pipe still seats
// on the round part.
module teardrop2d(r) {
    intersection() {
        hull() {
            circle(r);
            polygon([[-eps, r*sqrt(2)], [eps, r*sqrt(2)], [0, 0]]);
        }
        translate([-2*r, -2*r]) square([4*r, 3*r + 1]);
    }
}

// Outer cross-section of a horizontal run: round tube, flat 45-degree
// keel down to the ground (y = 0 in 2D), so it sits flat and prints
// without supports.
module tube_outer2d(r) {
    hull() {
        translate([0, pipe_c_h]) circle(r);
        translate([-r*0.4142, 0]) square([2*r*0.4142, eps]);
    }
}
