"""Roomba stop bracket: screws to the underside of a chair's front rail and
hangs a fin down DROP mm so the Roomba's bumper hits it instead of wedging under.

Print orientation (as exported): mounting plate flat on the bed, fin pointing up.
Installed: flip it over, plate against the chair's underside, fin pointing at the floor.
Units: mm.
"""
import os
import numpy as np
from manifold3d import Manifold, CrossSection, set_circular_segments

set_circular_segments(64)
OUT = os.path.dirname(os.path.abspath(__file__))

# ---- parameters ----
DROP = 25.4        # how far the fin reaches below the chair's underside (1 inch)
WIDTH = 100.0      # length along the chair edge
PLATE_D = 32.0     # plate depth (front-to-back)
PLATE_T = 4.0      # plate thickness
FIN_T = 5.0        # fin thickness
EDGE_R = 2.4       # rounding on the fin's tip
HOLE_D = 4.6       # #8 / M4 wood screw clearance
CSK_D = 9.5        # countersink head diameter
HOLE_Y = 21.0      # hole distance from the fin's front face
HOLES_X = (-35.0, 0.0, 35.0)
GUSSET_X = (-WIDTH / 2 + 2, -17.5, 17.5, WIDTH / 2 - 2)  # gusset centers
GUSSET_T = 4.0
GUSSET_H = 15.0
GUSSET_L = 14.0

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def rounded_box(w, d, h, r):
    """Box centered in X/Y, z 0..h, with rounded vertical corners."""
    cs = CrossSection.square([w - 2 * r, d - 2 * r], center=True).offset(r)
    return cs.extrude(h)

def x_prism(profile_yz, x0, x1):
    """Extrude a Y/Z polygon along X from x0 to x1."""
    cs = CrossSection([profile_yz])
    m = cs.extrude(x1 - x0)                 # polygon in XY, extruded along Z
    # map (x,y,z) -> (z, x, y): polygon X->Y, polygon Y->Z, extrusion->X
    m = m.rotate([90, 0, 90])
    return m.translate([x0, 0, 0])

# mounting plate (y = 0 is the fin's front face; plate extends to +y)
plate = rounded_box(WIDTH, PLATE_D, PLATE_T, 3.0).translate([0, PLATE_D / 2, 0])

# fin with a rounded tip, chamfered front so it doesn't snag carpet/bumper
fin_h = DROP
r = EDGE_R
fin_prof = [(0, 0), (FIN_T, 0), (FIN_T, fin_h - r)]
for a in np.linspace(0, np.pi, 16):          # semicircular tip
    fin_prof.append((FIN_T / 2 + (FIN_T / 2) * np.cos(a), fin_h - r + r * np.sin(a)))
fin_prof.append((0, fin_h - r))
fin = x_prism(fin_prof, -WIDTH / 2 + 3, WIDTH / 2 - 3)
# round the fin's end corners
fin_ends = rounded_box(WIDTH, FIN_T + 6, fin_h, 3.0).translate([0, FIN_T / 2, 0])
fin = fin ^ fin_ends

# triangular gussets behind the fin
gus = Manifold()
for gx in GUSSET_X:
    gx = max(min(gx, WIDTH / 2 - 3 - GUSSET_T / 2), -WIDTH / 2 + 3 + GUSSET_T / 2)
    prof = [(FIN_T - 0.5, PLATE_T - 0.5), (FIN_T + GUSSET_L, PLATE_T - 0.5), (FIN_T - 0.5, PLATE_T + GUSSET_H)]
    gus += x_prism(prof, gx - GUSSET_T / 2, gx + GUSSET_T / 2)

part = plate + fin + gus

# countersunk screw holes: head sits on the plate face that ends up facing the floor
# (in print orientation that's the top of the plate, z = PLATE_T)
for hx in HOLES_X:
    shaft = Manifold.cylinder(PLATE_T + 2, HOLE_D / 2, HOLE_D / 2, 48).translate([hx, HOLE_Y, -1])
    csk_depth = (CSK_D - HOLE_D) / 2           # 90 degree countersink
    csk = Manifold.cylinder(csk_depth + 0.01, HOLE_D / 2, CSK_D / 2, 48).translate([hx, HOLE_Y, PLATE_T - csk_depth])
    clear = Manifold.cylinder(20, CSK_D / 2, CSK_D / 2, 48).translate([hx, HOLE_Y, PLATE_T])
    part = part - shaft - csk - clear

assert part.genus() == len(HOLES_X) and len(part.decompose()) == 1, (part.genus(), len(part.decompose()))

mesh = part.to_mesh()
v = np.asarray(mesh.vert_properties)[:, :3]
f = np.asarray(mesh.tri_verts)
tri = v[f]
n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
data = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
data["n"], data["v"] = n, tri
path = os.path.join(OUT, "roomba_stop_bracket.stl")
with open(path, "wb") as fh:
    fh.write(b"roomba stop bracket".ljust(80, b" "))
    fh.write(np.uint32(len(f)).tobytes())
    fh.write(data.tobytes())
print("bbox", [round(x, 1) for x in part.bounding_box()], "vol", round(part.volume()), "mm3", "tris", len(f))
