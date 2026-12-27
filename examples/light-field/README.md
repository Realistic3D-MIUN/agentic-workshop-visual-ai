# Light Field Lab

One file, `index.html`, runs offline (no network, no CDN). Open it from disk in a browser. It captures a synthetic scene with a 13 x 13 grid of virtual cameras (192 x 192 px each) and lets you move the viewpoint, refocus after the capture, change the aperture, and compare the depth estimated from the epipolar lines with the true depth.

## Run the tests

Needs Node only:

    node test.js

It extracts the core from `index.html` and checks the geometry against closed-form answers: projection round trip, plane and sphere depths, the epipolar line x = x0 - (f b / Z)(u - u0), photo-consistency along that line, refocus and aperture behaviour, and the estimated depth against ray-cast truth (centre and corner views). Takes about 20 seconds. Exit code 0 means all pass.

## Screenshot (optional)

    python screenshot.py            # writes screenshot.png at 1600 x 900
    python screenshot.py out.png "2,3,3,2.2,40,70"   # u,v,aperture radius,focus m,pixel x,pixel y

Needs Python with Playwright (Chromium).

## Notes

Cameras sit on a plane with parallel axes, spacing 2 cm, focal length 240 px, so disparity in pixels per camera step is 4.8 / Z (Z in metres). Refocus is shift and add over the cameras in a disc around the selected one. Depth is found by sweeping candidate disparities along the row and column epipolar lines and keeping the one with the lowest variance, using four half-apertures so that occluded cameras do not spoil pixels beside an edge.
