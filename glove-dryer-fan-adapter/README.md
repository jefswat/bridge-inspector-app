# Glove dryer: printed 1" PVC parts

Three parts that sit flat on the ground. All 1" pipe runs have their centerline at 20 mm.

```
fan ─▶ [fan adapter] ═pipe═ [splitter] ═pipe═ [splitter] … ═pipe═ [street cap]
                               ║ ║                ║ ║
                         up-stacks (gloves)   up-stacks
```

The parts share the PVC dimensions in `pvc_common.scad` (the fan adapter has its own copy of them at the top of its file). If you change socket clearance or hub size, change both.

---

## 120 mm fan → 1" PVC adapter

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

---

## Splitter with up-stacks (`pvc_splitter_upstack.scad`)

- The main 1" run passes straight through: there's a socket on each end and a pipe stop at each.
- Air also leaves through two side arms, one left and one right. Each arm runs horizontally, turns 90° up (25 mm bend radius) and ends in a vertical 1" socket for an up-stack pipe.
- **4" clear between the up-stack pipes**, measured pipe surface to pipe surface. That puts the stack centers 135 mm apart. Change `stack_clear` to adjust it.
- Each vertical socket runs from 45 to 75 mm above the ground. The footprint is 175 × 104 mm.
- Print it as modelled, flat bottom on the bed, with no supports. Horizontal bores and sockets have a slight teardrop peak on top so they print cleanly. The pipe still seats on the round lower part.

## Street cap (`pvc_street_cap.scad`)

- This is a street (spigot) cap: it **plugs into** a 1" socket to close the end of the run. That socket can be the splitter's outlet, a PVC fitting hub, or a coupling.
- The spigot is 33.3 mm OD and 22 mm long, hollow, with a closed 4 mm head. The head is 40 mm across, no bigger than the run, so the cap doesn't lift the pipe off the ground. Notches around the head give you a grip.
- Print it head-down. Tune `spigot_od` if the fit is too tight or loose. Glue it in, or leave it as a friction fit so you can remove it.
