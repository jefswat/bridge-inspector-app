"""Generate a multicolor pizza-slice character as one STL per color + a colored 3MF.

Axes: X = width, Y = depth (front face toward -Y), Z = up. Units: mm.
All parts share one coordinate system, so loading the STLs together as
"one object with multiple parts" keeps them aligned.
"""
import os
import zipfile
import numpy as np
from manifold3d import Manifold, CrossSection, set_circular_segments

set_circular_segments(64)
OUT = os.path.dirname(os.path.abspath(__file__))

# ---------- helpers ----------
def sph(x, y, z, r, sx=1, sy=1, sz=1):
    return Manifold.sphere(r, 48).scale([sx, sy, sz]).translate([x, y, z])

def hull(parts):
    return Manifold.batch_hull(parts)

def ycyl(x, z, r, y_front=-20.0, y_back=-4.5, sx=1.0, sz=1.0, rot=0.0):
    """Cylinder along Y (a 'stamp' that will be clipped to the body surface)."""
    h = y_back - y_front
    c = Manifold.cylinder(h, r, r, 64).scale([sx, sz, 1]).rotate([0, 0, rot])
    # z-axis -> -y axis
    c = c.rotate([90, 0, 0]).translate([x, y_back, z])
    return c

def ystamp(cs, x, z, y_front=-20.0, y_back=-4.5):
    """Extrude a 2D CrossSection (drawn in X/Z) along Y."""
    h = y_back - y_front
    m = cs.extrude(h)  # in XY, extruded along +Z
    m = m.rotate([90, 0, 0])  # XY-plane -> XZ-plane, extrusion -> -Y
    return m.translate([x, y_back, z])

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

# ---------- body (cheese slice) ----------
CORNERS = [(-18, 17), (19, 17), (4, 56)]  # (x, z) sphere centers of the slice triangle
HALF_D = 3.0  # sphere centers at y = +-3 ; with r=4 -> 14 mm thick

def slab(r):
    return hull([sph(x, y, z, r) for (x, z) in CORNERS for y in (-HALF_D, HALF_D)])

body = slab(4.0)
body_skin = slab(4.6)    # 0.6 mm proud surface for raised "decals"
body_core = slab(2.4)    # keeps the side stripe a shell only

# ---------- crust ----------
crust = hull([sph(-19, 0, 10.5, 6, sy=1.35), sph(20, 0, 10.5, 6, sy=1.35)])
for x in np.arange(-18, 19.5, 4.5):            # crimped bumps, front & back
    crust += sph(x, -7.6, 8.5, 2.3)
    crust += sph(x, 7.6, 8.5, 2.3)
for x in (-24.5, 25.5):                         # rounded crust ends
    crust += sph(x, 0, 10.5, 3.2)

# ---------- feet & arms ----------
feet = sph(-7, -1, 3.5, 4.5, sy=1.3, sz=0.9) + sph(8, -1, 3.5, 4.5, sy=1.3, sz=0.9)
arms = sph(-15.8, -1.5, 30, 3.4, sx=0.9, sz=1.35) + sph(18.6, -4.5, 25, 3.6, sx=0.9, sy=0.9, sz=1.3)

orange_all = body + crust + feet + arms
orange_all = orange_all ^ box(-60, 60, -60, 60, 0, 100)   # flat bottom on z=0

# ---------- red: sauce ----------
sauce_band = body_skin ^ box(-40, 40, -20, 20, 16.0, 18.6)
side_stripe = (body_skin ^ box(-40, 40, -1.0, 1.0, 16.0, 70)) - body_core
pepperoni = Manifold()
for (x, z, r, sx, sz, rot) in [
    (-11.5, 22.0, 3.0, 1.0, 1.25, 0),    # left cheek
    (11.0, 21.0, 3.6, 1.2, 0.9, 0),      # right cheek
    (3.5, 44.5, 2.8, 0.8, 1.3, -15),     # top
    (-0.5, 38.0, 1.9, 1.3, 0.8, 0),      # forehead
    (11.5, 34.5, 2.3, 0.9, 1.2, 20),     # right side
]:
    pepperoni += ycyl(x, z, r, sx=sx, sz=sz, rot=rot) ^ body_skin
red = sauce_band + side_stripe + pepperoni

# ---------- eyes & mouth ----------
white = Manifold()
black = Manifold()
for (ex, ez, px) in [(-5.5, 30.5, 0.5), (5.0, 29.0, -0.5)]:
    outer = ycyl(ex, ez, 4.9, y_front=-20)
    eyew = ycyl(ex, ez, 4.2, y_front=-20)
    pupil = ycyl(ex + px, ez - 0.3, 2.7, y_front=-20)
    glint = ycyl(ex + px + 0.9, ez + 0.8, 1.0, y_front=-20)
    black += ((outer - eyew) + (pupil - glint)) ^ body_skin
    white += ((eyew - pupil) + glint) ^ body_skin

# smile: crescent = circle minus circle shifted up
smile_2d = CrossSection.circle(3.4, 64) - CrossSection.circle(3.4, 64).translate([0, 0.9])
smile_2d = smile_2d ^ CrossSection.square([10, 2.6]).translate([-5, -3.6])  # keep the lower arc
black += ystamp(smile_2d, -0.3, 24.2) ^ body_skin

# ---------- make the color volumes disjoint (priority: black > white > red > orange) ----------
white = white - black
red = red - black - white
orange = orange_all - red - white - black

def clean(m, min_vol=0.5):
    out = Manifold()
    for c in m.decompose():
        if c.volume() > min_vol:
            out += c
    return out

orange, red, white, black = (clean(m) for m in (orange, red, white, black))

parts = {
    "orange": (orange, "#E8A317"),
    "red": (red, "#D7261E"),
    "white": (white, "#FFFFFF"),
    "black": (black, "#111111"),
}

# ---------- export ----------
def to_arrays(m):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float64)
    f = np.asarray(mesh.tri_verts).astype(np.int64)
    return v, f

def write_stl(path, v, f):
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    data = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    data["n"], data["v"] = n, tri
    with open(path, "wb") as fh:
        fh.write(b"pizza slice figure".ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        fh.write(data.tobytes())

meshes = {}
for name, (m, col) in parts.items():
    v, f = to_arrays(m)
    meshes[name] = (v, f, col)
    write_stl(os.path.join(OUT, f"pizza_{name}.stl"), v, f)
    print(f"{name:7s} tris={len(f):7d} vol={m.volume():8.1f} mm3 genus={m.genus()} empty={m.is_empty()}")

full = orange + red + white + black
v, f = to_arrays(full)
write_stl(os.path.join(OUT, "pizza_single_color.stl"), v, f)
bb = full.bounding_box()
print("bounding box:", [round(b, 1) for b in bb])

# ---------- 3MF: one object built from 4 colored parts ----------
def mesh_xml(oid, v, f, pid=None, pindex=None):
    attr = f' pid="{pid}" pindex="{pindex}"' if pid is not None else ""
    vs = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in v)
    ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in f)
    return (f'<object id="{oid}" type="model"{attr}><mesh><vertices>{vs}</vertices>'
            f'<triangles>{ts}</triangles></mesh></object>')

names = list(meshes)
mats = "".join(f'<base name="{n}" displaycolor="{meshes[n][2]}FF"/>' for n in names)
objs = "".join(mesh_xml(i + 2, meshes[n][0], meshes[n][1], 1, i) for i, n in enumerate(names))
comps = "".join(f'<component objectid="{i + 2}"/>' for i in range(len(names)))
pid = len(names) + 2
model = ('<?xml version="1.0" encoding="UTF-8"?>'
         '<model unit="millimeter" xml:lang="en-US" '
         'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         f'<resources><basematerials id="1">{mats}</basematerials>{objs}'
         f'<object id="{pid}" type="model"><components>{comps}</components></object></resources>'
         f'<build><item objectid="{pid}" transform="1 0 0 0 1 0 0 0 1 100 100 0"/></build></model>')
ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
with zipfile.ZipFile(os.path.join(OUT, "pizza_multicolor.3mf"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", ct)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", model)
print("done")
