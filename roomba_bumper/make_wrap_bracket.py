"""Roomba stop bracket that wraps the chair's bottom edge.

Cross-section (installed, looking along the chair edge):

        |  |  <- side leg, flat against the chair's side (SIDE_H tall)
        |  |
        |  |______________
        |  |______________|  <- shelf, tucked under the chair's bottom (SHELF_L deep)
        |  |\\
        |  | \\  gussets
        |__|
         ^ bumper: outer face continues DROP below the chair's bottom

The STL is exported in print orientation: the long flat outer face on the bed,
no supports needed. Units: mm.
"""
import os
import numpy as np
import manifold3d
from manifold3d import Manifold, CrossSection, set_circular_segments

set_circular_segments(64)
OUT = os.path.dirname(os.path.abspath(__file__))

# ---- parameters ----
DROP = 25.4        # bumper reach below the chair's bottom (1 inch)
SIDE_H = 40.0      # how far the side leg runs up the chair's side
SHELF_L = 30.0     # how far the shelf reaches in under the chair
WIDTH = 100.0      # length along the chair edge
WALL_T = 5.0       # side leg / bumper thickness
SHELF_T = 4.0      # shelf thickness
TIP_R = 2.4        # rounding on the bumper tip and side-leg top
GUSSET_T = 4.0
GUSSET_SIZE = 14.0
GUSSET_X = (-WIDTH / 2 + 5, 0.0, WIDTH / 2 - 5)
HOLE_D = 4.6       # #8 / M4 wood screw
CSK_D = 9.5
SIDE_HOLES_X = (-30.0, 30.0)
SHELF_HOLES_X = (-25.0, 25.0)
END_WALL = "right"   # "right", "left" or None: closes one end, wrapping the chair's back corner
END_DEPTH = 50.8     # how far the end wall reaches across the chair's back (2 inches)
END_T = 5.0          # end wall thickness
BACK_ANGLE = 68.0    # chair back face angle from horizontal (90 = vertical)
BACK_LEANS_OUT = True  # True: back tilts outward going up (bottom tucked under). False: tilts inward.

# Profile coordinates: u = inward from the chair's side face (Y), v = up from the chair's bottom (Z).
def rounded_end_poly(u0, u1, v0, v1, round_top, round_bottom, r):
    """Rectangle u0..u1 x v0..v1, with rounded corners on the chosen ends."""
    pts = []
    def arc(cu, cv, a0, a1):
        for a in np.linspace(a0, a1, 12):
            pts.append((cu + r * np.cos(a), cv + r * np.sin(a)))
    if round_bottom:
        arc(u0 + r, v0 + r, np.pi, 1.5 * np.pi); arc(u1 - r, v0 + r, 1.5 * np.pi, 2 * np.pi)
    else:
        pts += [(u0, v0), (u1, v0)]
    if round_top:
        arc(u1 - r, v1 - r, 0, 0.5 * np.pi); arc(u0 + r, v1 - r, 0.5 * np.pi, np.pi)
    else:
        pts += [(u1, v1), (u0, v1)]
    return pts

def extrude_profile(pts, x0, x1):
    m = CrossSection([pts]).extrude(x1 - x0)   # polygon in XY, extrusion along Z
    return m.rotate([90, 0, 90]).translate([x0, 0, 0])  # polygon X->Y(u), Y->Z(v), extrusion->X

hw = WIDTH / 2
sgn = -1 if END_WALL == "left" else 1
lean = sgn * (1 if BACK_LEANS_OUT else -1) / np.tan(np.radians(BACK_ANGLE))

def shear(m):
    """Tilt to follow the chair's back: x' = x + lean * z (z = 0, the chair's bottom, stays put)."""
    return m.transform(np.array([[1, 0, lean, 0], [0, 1, 0, 0], [0, 0, 1, 0]], float))

# side leg above the chair's bottom, bumper below it
wall_low = extrude_profile(rounded_end_poly(-WALL_T, 0, -DROP, 0, False, True, TIP_R), -hw, hw)
wall_up = extrude_profile(rounded_end_poly(-WALL_T, 0, -0.01, SIDE_H, True, False, TIP_R), -hw, hw)
shelf = extrude_profile(rounded_end_poly(-1, SHELF_L, -SHELF_T, 0, False, False, 0), -hw, hw)
# round the shelf's inner corners in plan view
shelf = shelf ^ CrossSection.square([WIDTH - 8, SHELF_L + 10], center=True).offset(4).extrude(100) \
    .translate([0, (SHELF_L + 10) / 2 - 10, -50])
gussets = []
for gx in GUSSET_X:
    tri = [(-0.5, -SHELF_T + 0.5), (-0.5, -SHELF_T - GUSSET_SIZE), (GUSSET_SIZE, -SHELF_T + 0.5)]
    gussets.append(extrude_profile(tri, gx - GUSSET_T / 2, gx + GUSSET_T / 2))
pieces = [wall_low, wall_up, shelf] + gussets
if END_WALL:
    x0 = hw - END_T if END_WALL == "right" else -hw
    # end cap below the chair: a straight-down bumper facing the back
    pieces.append(extrude_profile(rounded_end_poly(-WALL_T, END_DEPTH, -DROP, 0, False, True, TIP_R), x0, x0 + END_T))
    # end cap above: tilted to lie flat on the sloped back face
    end_up = extrude_profile(rounded_end_poly(-WALL_T, END_DEPTH, -0.01, SIDE_H, True, False, TIP_R), x0, x0 + END_T)
    pieces.append(shear(end_up))
    # stretch the side leg's end out to meet the tilted end cap
    leg_end = wall_up ^ Manifold.cube([END_T, 100, 100]).translate([x0, -50, -1])
    pieces.append(Manifold.batch_hull([leg_end, shear(leg_end)]))
part = Manifold.batch_boolean(pieces, manifold3d.OpType.Add)

def csk_hole(axis_pt, direction):
    """Countersunk hole; head on the side `direction` points toward (away from the chair)."""
    d = np.array(direction, float)
    shaft = Manifold.cylinder(40, HOLE_D / 2, HOLE_D / 2, 48).translate([0, 0, -20])
    depth = (CSK_D - HOLE_D) / 2
    head = Manifold.cylinder(depth + 0.01, HOLE_D / 2, CSK_D / 2, 48) \
        + Manifold.cylinder(30, CSK_D / 2, CSK_D / 2, 48).translate([0, 0, depth])
    h = shaft + head.translate([0, 0, -depth])        # countersink ends at local z = 0
    # local +z -> direction
    if d[2] < 0: h = h.rotate([180, 0, 0])
    if d[1] < 0: h = h.rotate([90, 0, 0])
    return h.translate(axis_pt)

for x in SIDE_HOLES_X:   # through the side leg, heads on the outer face (u = -WALL_T)
    part -= csk_hole([x, -WALL_T, SIDE_H / 2 + 2], [0, -1, 0])
for x in SHELF_HOLES_X:  # through the shelf, heads on the face toward the floor
    part -= csk_hole([x, SHELF_L * 0.6, -SHELF_T], [0, 0, -1])

assert len(part.decompose()) == 1
holes = len(SIDE_HOLES_X) + len(SHELF_HOLES_X)
assert part.genus() == holes, part.genus()

def write_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]; f = np.asarray(mesh.tri_verts)
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    data = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    data["n"], data["v"] = n, tri
    with open(path, "wb") as fh:
        fh.write(b"roomba wrap bracket".ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes()); fh.write(data.tobytes())

# installed orientation (for previews), and print orientation: outer face (normal -Y) down on the bed
# write_stl(part, os.path.join(OUT, "_installed_orientation.stl"))  # uncomment for previews
printed = part.rotate([90, 0, 0])
bb = printed.bounding_box()
printed = printed.translate([-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]])
write_stl(printed, os.path.join(OUT, "roomba_wrap_bracket.stl"))
print("print bbox", [round(x, 1) for x in printed.bounding_box()], "vol", round(part.volume()))
