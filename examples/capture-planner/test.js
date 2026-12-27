// Run: node test.js   (no dependencies; reads the geometry straight out of index.html)
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
const src = html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];
const Core = new Function(src + '; return Core;')();
let pass = 0, fail = 0;
function ok(name, cond, extra) { if (cond) { pass++; console.log('ok   ' + name); } else { fail++; console.log('FAIL ' + name + (extra ? ' ' + extra : '')); } }
const near = (a, b, tol) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const D2R = Math.PI / 180;
const P = { fov: 90, range: 20, sigma: 0.5 };
const s = P.sigma * D2R;

// 1. Two cameras 2 m apart, point on the mid-line at 1 m: rays are perpendicular, d = sqrt(2): rms = 2*sigma.
{
  const cams = [{ x: -1, y: 0, yaw: 45 }, { x: 1, y: 0, yaw: 135 }];
  const r = Core.evalPoint(cams, 0, 1, P);
  ok('perpendicular pair: n = 2', r.n === 2);
  ok('perpendicular pair: rms = 2*sigma (' + (2 * s).toFixed(6) + ' m)', near(r.rms, 2 * s, 1e-9), r.rms);
  const e = Core.ellipse(r.cov);
  ok('perpendicular pair: error ellipse is a circle', near(e.a, e.b, 1e-9));
}
// 2. Closed form for two cameras at equal distance d, rays crossing at angle th: rms = sqrt(2)*d*sigma/sin(th).
{
  const wide = Core.evalPoint([{ x: -1, y: 0, yaw: 45 }, { x: 1, y: 0, yaw: 135 }], 0, 1, P).rms;
  const narrow = Core.evalPoint([{ x: -0.1, y: 0, yaw: 85 }, { x: 0.1, y: 0, yaw: 95 }], 0, 1, P).rms;
  const d = Math.hypot(0.1, 1), th = 2 * Math.atan(0.1);
  ok('narrow pair matches sqrt(2)*d*sigma/sin(theta)', near(narrow, Math.SQRT2 * d * s / Math.sin(th), 1e-9), narrow);
  ok('narrow baseline is worse than wide', narrow > 3 * wide);
}
// 3. Parallel rays (cameras on one line through the point): depth unresolved.
{
  const r = Core.evalPoint([{ x: 0, y: 0, yaw: 90 }, { x: 0, y: -2, yaw: 90 }], 0, 3, P);
  ok('collinear cameras: infinite uncertainty', r.n === 2 && r.rms === Infinity);
}
// 4. Three cameras 120 degrees apart at distance d: cov = (2/3) d^2 sigma^2 I, rms = sqrt(4/3) d sigma.
{
  const d = 3, cams = [0, 120, 240].map(a => ({ x: d * Math.cos(a * D2R), y: d * Math.sin(a * D2R), yaw: a + 180 }));
  const r = Core.evalPoint(cams, 0, 0, P);
  ok('three cameras at 120 degrees: rms = sqrt(4/3)*d*sigma', near(r.rms, Math.sqrt(4 / 3) * d * s, 1e-9), r.rms);
}
// 5. Scaling: doubling noise doubles error; doubling every distance doubles error.
{
  const cams = [{ x: -1, y: 0, yaw: 45 }, { x: 1, y: 0, yaw: 135 }];
  const a = Core.evalPoint(cams, 0, 1, P).rms;
  const b = Core.evalPoint(cams, 0, 1, { ...P, sigma: 1.0 }).rms;
  const c = Core.evalPoint([{ x: -2, y: 0, yaw: 45 }, { x: 2, y: 0, yaw: 135 }], 0, 2, P).rms;
  ok('doubling sigma doubles rms', near(b, 2 * a, 1e-9));
  ok('doubling the scene doubles rms', near(c, 2 * a, 1e-9));
}
// 6. Visibility: field-of-view edge, range, behind the camera.
{
  const c = { x: 0, y: 0, yaw: 0 }, q = { fov: 60, range: 5, sigma: 0.5 };
  ok('on the axis is seen', Core.sees(c, 3, 0, q));
  ok('just inside the FOV edge (29 deg) is seen', Core.sees(c, 3, 3 * Math.tan(29 * D2R), q));
  ok('just outside the FOV edge (31 deg) is not seen', !Core.sees(c, 3, 3 * Math.tan(31 * D2R), q));
  ok('beyond range is not seen', !Core.sees(c, 5.5, 0, q));
  ok('behind the camera is not seen', !Core.sees(c, -2, 0, q));
  ok('yaw wraps around 360', Core.sees({ x: 0, y: 0, yaw: 350 }, 3, 3 * Math.tan(-5 * D2R) * -1 * -1, q));
}
// 7. More cameras never make a point worse.
{
  const two = [{ x: -1, y: 0, yaw: 45 }, { x: 1, y: 0, yaw: 135 }];
  const three = two.concat([{ x: 0, y: 3, yaw: 270 }]);
  ok('adding a camera does not raise the error', Core.evalPoint(three, 0, 1, P).rms <= Core.evalPoint(two, 0, 1, P).rms + 1e-12);
}
// 8. Grid statistics on a known layout: a single camera triangulates nothing.
{
  const g = Core.gridStats([{ x: 4, y: 0.1, yaw: 90 }], { fov: 120, range: 20, sigma: 0.5 }, Core.ROOM, 0.25);
  ok('one camera: 0% triangulable', g.pct2 === 0 && g.cost === Core.CAP);
}
// 9. Optimiser: deterministic, stays inside the room, keeps the camera count, beats the start.
{
  const p = Core.DEFAULT_PARAMS, room = Core.ROOM;
  const a = Core.optimize(Core.START, p, room, { iters: 6000 }), b = Core.optimize(Core.START, p, room, { iters: 6000 });
  ok('optimiser is deterministic', JSON.stringify(a) === JSON.stringify(b));
  ok('same number of cameras', a.length === Core.START.length);
  ok('all cameras inside the room', a.every(c => c.x >= 0 && c.x <= room.w && c.y >= 0 && c.y <= room.h));
  const s0 = Core.gridStats(Core.START, p, room, 0.1), s1 = Core.gridStats(a, p, room, 0.1);
  ok('suggestion lowers planning cost', s1.cost < s0.cost);
  ok('suggestion does not lose triangulable area', s1.pct2 >= s0.pct2);
  console.log('\nstart    : 2+ cams ' + (s0.pct2 * 100).toFixed(1) + '%  3+ ' + (s0.pct3 * 100).toFixed(1) + '%  mean rms ' + (s0.meanRms * 100).toFixed(1) + ' cm  cost ' + (s0.cost * 100).toFixed(1) + ' cm');
  console.log('suggested: 2+ cams ' + (s1.pct2 * 100).toFixed(1) + '%  3+ ' + (s1.pct3 * 100).toFixed(1) + '%  mean rms ' + (s1.meanRms * 100).toFixed(1) + ' cm  cost ' + (s1.cost * 100).toFixed(1) + ' cm');
  console.log('cost reduction ' + ((1 - s1.cost / s0.cost) * 100).toFixed(0) + '%\n');
  // Known optimum check: with 2 cameras the best cost can't beat a hand-built corner pair by much, and the optimiser should reach at least that.
  const hand = [{ x: 0.2, y: 0.2, yaw: 45 }, { x: 7.8, y: 0.2, yaw: 135 }];
  const o2 = Core.optimize([{ x: 4, y: 3, yaw: 0 }, { x: 4, y: 3.2, yaw: 0 }], p, room, { iters: 6000 });
  ok('2 cameras: optimiser at least matches a hand-placed pair', Core.gridStats(o2, p, room, 0.25).cost <= Core.gridStats(hand, p, room, 0.25).cost * 1.02);
}
console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
