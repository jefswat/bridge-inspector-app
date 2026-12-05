# 120 mm fan → 1" PVC adapter (glove dryer)

3D-printable eccentric (flat-bottomed) reducer. A 120 mm fan bolts to the flange and the outlet is a socket for 1" Sch 40 PVC pipe.

- **Pipe as low as possible.** The fan, the adapter and the pipe all sit on the same ground line. The pipe centerline is **20 mm** above the ground, which is the radius of a ~40 mm 1" fitting hub. That lets tees, elbows and couplings on the pipe rest flat on the floor.
- Flange: 120 × 120 × 4 mm. Holes are 4.5 mm on a 105 mm pitch (M4 bolts or the fan's own screws).
- Socket: 33.8 mm ID (pipe OD 33.4 + 0.4 clearance), 30 mm deep, with a lead-in chamfer. There is a built-in pipe stop at the pipe's ID, so airflow stays smooth.
- Overall length is 129 mm.

## Files
- `fan120_to_1in_pvc.scad`: the parametric OpenSCAD source
- `fan120_to_1in_pvc.stl`: ready to slice, already in print orientation
- `preview_*.png`: renders of the part in use

## Printing
- Put the flange flat on the bed (the STL is already oriented this way). No supports are needed because every overhang is 45° or less.
- PETG or ABS/ASA if the air is warm. Use 3–4 perimeters and 15–20 % infill.

## Tuning (edit the top of the .scad)
- `fitting_hub_od`: measure the hub OD of the fittings you'll use. Pipe height = max(hub OD / 2, socket outer radius). If your hubs are 42 mm, set 42 and the pipe rises to 21 mm. A small keel keeps the socket on the ground.
- `socket_clear`: 0.4 is a snug slip fit. Raise it to 0.6–0.8 if your printer runs tight.
- `fan_hole_pitch`/`fan_size`: change these for other fans (for example 140 mm fans use 124.5 mm).
