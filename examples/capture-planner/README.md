# Capture Planner

Open `index.html` from disk (no network, no libraries). It shows a top-down plan of an 8 x 6 m room with five cameras. Drag a camera to move it, drag its yellow handle to aim it, and hover to probe a point. "Suggest better placement" moves and re-aims the same cameras (simulated annealing, fixed seed) and shows how much the numbers improve; "Keep it" or "Back to mine" decides.

## Tests

    node test.js

No dependencies. It reads the geometry out of `index.html` and checks it against closed-form cases (perpendicular pair, 120 degree trio, parallel rays, field-of-view edges, scaling laws) and the optimiser (deterministic, inside the room, lower cost).

## What the uncertainty means

Each camera measures the bearing to a point with Gaussian noise (default 0.5 degrees). At distance d that moves the point sideways by about d x noise, so a camera constrains the point along the direction perpendicular to its ray, with information 1/(d x noise)^2. Adding the information from all cameras that see the point (inside field of view and range) gives a 2 x 2 covariance matrix. The map and the "RMS error" are the square root of its trace: the typical position error in centimetres. The yellow ellipse is the 1-sigma error ellipse (drawn enlarged). With fewer than two cameras, or with parallel rays, the point cannot be triangulated and is shown as grey or cream.

"Planning cost" is the mean error over the room, counting an untriangulable point as 50 cm. It is what the suggestion minimises.

## Limits

2D only (camera height ignored), no occluders, noise independent of distance beyond the bearing model, cameras may sit anywhere inside the room.
