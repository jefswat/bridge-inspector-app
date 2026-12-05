# 120 mm fan → 1" PVC adapter (glove dryer)

3D-printable eccentric (flat-bottomed) reducer. The fan drops into a pocket whose walls wrap around its corners. The outlet is a socket for 1" Sch 40 PVC pipe.

- **Wraps the fan.** L-shaped walls cover each corner of the fan. They run 20 mm back along the fan's 25 mm depth, and each arm is 40 mm along the edge. That leaves a ~38 mm open slot in the middle of each side for the fan cable. The pocket is 121 mm square, so there's 0.5 mm of clearance on each side.
- **Pipe as low as possible.** The adapter's whole bottom is flat, so the fan, the adapter and the pipe sit on the same ground. The pipe centerline is **20 mm** above the ground, the radius of a ~40 mm 1" fitting hub, so tees, elbows and couplings on the pipe should rest flat on the floor.
- **Screws.** The corners are solid. Each one has a 10 mm channel along the airflow axis down to a 4 mm seat with a 4.5 mm hole on the 105 mm pattern. Drive the fan's standard screws from the duct side with a long screwdriver, or use M4 × 30–35 bolts through the fan from its back side.
- **Socket.** 33.8 mm ID (pipe OD 33.4 + 0.4 clearance), 30 mm deep, with a lead-in chamfer. There's a pipe stop at the pipe's ID.
- Overall length is 159 mm. The part is about 126 × 126 mm across at the fan end.

## Files
- `fan120_to_1in_pvc.scad`: the parametric OpenSCAD source
- `fan120_to_1in_pvc.stl`: ready to slice, already in print orientation
- `preview_*.png`: renders of the part in use

## Printing
- Print with the socket down on the bed and the fan pocket facing up; the STL is already oriented this way. No supports are needed because the outer slope is about 45° and the shroud walls are vertical.
- Use 3–4 perimeters and 15 % infill. The solid corners are mostly infill, so they don't cost much plastic.
- PETG or ASA if the air will be warm.

## Tuning (edit the top of the .scad)
- `corner_len`: increase it for more wrap. Set it to 60 or more for a continuous sleeve with no cable slots.
- `shroud_depth`: how far the walls cover the fan's 25 mm thickness.
- `fan_clear`: per-side clearance. Raise it if the fan is too tight.
- `fitting_hub_od`: measure your fittings' hub OD. Pipe height = max(hub OD / 2, socket outer radius).
- `socket_clear`: 0.4 is a snug slip fit. Raise it to 0.6–0.8 if your printer prints holes small.
- `print_orientation = false` shows the part as it is used, standing on the ground.
