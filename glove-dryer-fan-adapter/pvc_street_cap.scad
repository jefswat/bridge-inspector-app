// 1" PVC street cap (spigot end), glove dryer
// ------------------------------------------------------------------
// Plugs INTO a 1" socket (a PVC fitting hub, or the printed sockets
// on the splitter / fan adapter) to close the end of the run.
// The head is no larger than the fitting hub, so it doesn't lift the
// run off the ground.
// Print head-down as modelled.
// ------------------------------------------------------------------
include <pvc_common.scad>

spigot_od    = pipe_od - 0.10;  // insert into a socket; tune for your printer
spigot_len   = 22;              // 1" Sch 40 fitting sockets are ~22-25 mm deep
spigot_wall  = 3;
head_d       = 2*min(socket_or, pipe_c_h);  // never taller than the run
head_t       = 4;
grip_slots   = true;            // shallow notches on the head for grip

$fn = 128;

module street_cap() {
    difference() {
        union() {
            cylinder(d = head_d, h = head_t);
            // spigot with 1 mm lead-in chamfer at the tip
            translate([0, 0, head_t - eps]) {
                cylinder(d = spigot_od, h = spigot_len - 1 + eps);
                translate([0, 0, spigot_len - 1])
                    cylinder(d1 = spigot_od, d2 = spigot_od - 2, h = 1);
            }
        }
        // hollow spigot (closed head), saves plastic
        translate([0, 0, head_t + 1.5])
            cylinder(d = spigot_od - 2*spigot_wall, h = spigot_len);
        if (grip_slots)
            for (a = [0 : 45 : 359]) rotate(a)
                translate([head_d/2, 0, -1]) cylinder(d = 3, h = head_t + 2, $fn = 24);
    }
}

street_cap();
