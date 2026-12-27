'use strict';
// Geometry tests for the light field core in index.html. Run: node test.js
const fs = require('fs'), vm = require('vm'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
const m = html.match(/<script id="core">([\s\S]*?)<\/script>/);
if (!m) throw new Error('core script not found');
(0, eval)(m[1]);   // run in the main context (a vm sandbox makes Math lookups very slow)
const LF = globalThis.LF, P = LF.P, S = LF.S, FB = LF.FB, N = P.N, W = P.W, H = P.H;

let pass = 0, fail = 0;
function check(name, ok, detail) { (ok ? pass++ : fail++); console.log((ok ? 'PASS  ' : 'FAIL  ') + name + (detail ? '   [' + detail + ']' : '')); }
const fmt = x => x.toExponential(2);

// 1. built-in analytic checks (projection round trip, wall, floor plane, sphere closed form, epipolar line)
for (const c of LF.selfChecks()) check(c.name, c.ok, c.detail);

// 2. exact depth of every pixel against the closed-form plane equations (centre view)
{
  const T = LF.truth(6, 6), cp = LF.camPos(6, 6); let eWall = 0, eFloor = 0, eCard = 0, nW = 0, nF = 0, nC = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const p = y * W + x, d = LF.rayDir(x, y), id = T.id[p];
    // truth is stored as Float32, so compare against the closed form rounded the same way
    if (id === 0) { eWall = Math.max(eWall, Math.abs(T.z[p] - Math.fround(S.wallZ))); nW++; }
    if (id === 1) { eFloor = Math.max(eFloor, Math.abs(T.z[p] - Math.fround((S.floorY - cp[1]) / d[1]))); nF++; }
    if (id === 2) { eCard = Math.max(eCard, Math.abs(T.z[p] - Math.fround(S.cardA.z))); nC++; }
  }
  check('Wall pixels: z = ' + S.wallZ + ' exactly', nW > 5000 && eWall === 0, nW + ' px, max err ' + fmt(eWall));
  check('Floor pixels: z = (Yf - y0) / dy', nF > 1000 && eFloor < 1e-12, nF + ' px, max err ' + fmt(eFloor));
  check('Card A pixels: z = ' + S.cardA.z, nC > 1000 && eCard === 0, nC + ' px');
}

// 3. sphere: hit or miss agrees with the closed-form point-to-ray distance < r
{
  const sp = S.spheres[0], C = sp.c;
  function dist(dx, dy) { const n2 = dx * dx + dy * dy + 1; const t = (C[0] * dx + C[1] * dy + C[2]) / n2; return Math.hypot(C[0] - t * dx, C[1] - t * dy, C[2] - t); }
  let bad = 0, cnt = 0, hits = 0, seed = 12345; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  for (let k = 0; k < 6000; k++) {
    const dx = (rnd() - .2) * .5, dy = (rnd() - .1) * .5, r0 = dist(dx, dy);
    if (Math.abs(r0 - sp.r) < 1e-6) continue;
    const t = LF.trace(0, 0, dx, dy), id = LF.getHit(); cnt++;
    if (r0 > sp.r && id === 4) bad++;
    if (r0 < sp.r) {
      const n2 = dx * dx + dy * dy + 1, tFront = (C[0] * dx + C[1] * dy + C[2]) / n2 - Math.sqrt(sp.r * sp.r - r0 * r0) / Math.sqrt(n2);
      // closed-form entry depth; the sphere must win unless something nearer is in front
      if (id === 4) { hits++; if (Math.abs(t - tFront) > 1e-9) bad++; } else if (t >= tFront - 1e-9) bad++;
    }
  }
  check('Sphere: hit/miss and entry depth match the closed form', bad === 0 && hits > 100, cnt + ' random rays, ' + hits + ' hits, ' + bad + ' disagreements');
}

// 4. light field consistency: a world point seen by the cameras lies on the predicted epipolar line
{
  let worst = 0, n = 0, seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  for (let s = 0; s < 400; s++) {
    const x0 = Math.floor(rnd() * W), y0 = Math.floor(rnd() * H), i0 = 6, j0 = 6;
    const d = LF.rayDir(x0, y0), c0 = LF.camPos(i0, j0), t = LF.trace(c0[0], c0[1], d[0], d[1]);
    const Pw = LF.unproject(c0[0], c0[1], x0, y0, t);
    for (let j = 0; j < N; j += 4) for (let i = 0; i < N; i += 4) {
      const cp = LF.camPos(i, j), pr = LF.project(cp[0], cp[1], Pw[0], Pw[1], Pw[2]);
      const ex = x0 - FB / t * (i - i0), ey = y0 - FB / t * (j - j0);
      worst = Math.max(worst, Math.abs(pr.x - ex), Math.abs(pr.y - ey)); n++;
    }
  }
  check('Projection equals x0 - (f b / Z)(u - u0) in both axes', worst < 1e-9, n + ' projections, worst ' + fmt(worst) + ' px');
}

// capture the light field once
const t0 = Date.now(); const views = [], lums = [];
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const r = LF.renderView(i, j); views.push(r.rgb); lums.push(r.lum); }
console.log('      captured ' + N * N + ' views in ' + (Date.now() - t0) + ' ms');

function lumAt(L, x, y) { const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0; const a = y0 * W + x0;
  return L[a] * (1 - fx) * (1 - fy) + L[a + 1] * fx * (1 - fy) + L[a + W] * (1 - fx) * fy + L[a + W + 1] * fx * fy; }

// Ids seen by every camera, to find pixels that no camera sees occluded (occlusion is real physics, not an error)
const ids = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) ids.push(LF.truth(i, j).id);
function unoccluded(x, y, id, d, R) { // the point at disparity d appears at (x - d(i-6), y - d(j-6)) in camera (i,j)
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    if ((i - 6) ** 2 + (j - 6) ** 2 > R * R) continue;
    const xx = Math.round(x - d * (i - 6)), yy = Math.round(y - d * (j - 6));
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
      const a = xx + dx, b = yy + dy; if (a < 0 || a >= W || b < 0 || b >= H) return false; if (ids[j * N + i][b * W + a] !== id) return false; }
  }
  return true;
}

// 5. photo consistency along the analytic epipolar line vs. a wrong slope (real rendered pixels)
{
  const T = LF.truth(6, 6); let eTrue = 0, eWrong = 0, n = 0;
  for (let y = 30; y < 100; y += 2) for (let x = 20; x < 170; x += 2) {
    const p = y * W + x; if (T.id[p] !== 0 || !unoccluded(x, y, 0, FB / T.z[p], 6)) continue;
    const d = FB / T.z[p]; let sT = 0, sW = 0, k = 0; const ref = lumAt(lums[6 * N + 6], x, y);
    for (let i = 0; i < N; i++) {
      const L = lums[6 * N + i], xt = x - d * (i - 6), xw = x - d * 1.25 * (i - 6);
      if (xt < 0 || xt >= W - 1 || xw < 0 || xw >= W - 1) continue;
      sT += (lumAt(L, xt, y) - ref) ** 2; sW += (lumAt(L, xw, y) - ref) ** 2; k++;
    }
    if (k < 8) continue; eTrue += sT / k; eWrong += sW / k; n++;
  }
  eTrue = Math.sqrt(eTrue / n); eWrong = Math.sqrt(eWrong / n);
  check('Epipolar line is photo-consistent, a wrong slope is not', eTrue < 0.02 && eWrong > 4 * eTrue, 'rms along true slope ' + eTrue.toFixed(4) + ', along slope +25 % ' + eWrong.toFixed(4) + ', ' + n + ' px');
}

// 6. refocus
{
  const out = new Float32Array(W * H * 3), c = views[6 * N + 6];
  LF.refocus(views, 6, 6, 0, 3, out); let e0 = 0; for (let k = 0; k < out.length; k++) e0 = Math.max(e0, Math.abs(out[k] - c[k]));
  check('Aperture radius 0 reproduces the single view', e0 === 0, 'max diff ' + fmt(e0));
  const T = LF.truth(6, 6);
  function regionRms(zf, R, id) { LF.refocus(views, 6, 6, R, zf, out); let s = 0, n = 0;
    for (let y = 12; y < H - 12; y += 2) for (let x = 40; x < W - 40; x += 2) { const p = y * W + x; if (T.id[p] !== id) continue;
      // keep pixels that no camera in the disc sees occluded, measured at the plane's own disparity
      if (!unoccluded(x, y, id, FB / T.z[p], 6)) continue; for (let ch = 0; ch < 3; ch++) s += (out[p * 3 + ch] - c[p * 3 + ch]) ** 2; n += 3; }
    return Math.sqrt(s / n); }
  const wf = regionRms(S.wallZ, 6, 0), wn = regionRms(S.cardA.z, 6, 0), cf = regionRms(S.cardA.z, 6, 2), cn = regionRms(S.wallZ, 6, 2);
  check('Focus on wall: wall stays sharp, wrong focus blurs it', wf < 0.02 && wn > 5 * wf, 'wall rms vs sharp view: in focus ' + wf.toFixed(4) + ', defocused ' + wn.toFixed(4));
  check('Focus on card A: card stays sharp, wrong focus blurs it', cf < 0.02 && cn > 5 * cf, 'card rms: in focus ' + cf.toFixed(4) + ', defocused ' + cn.toFixed(4));
  let prev = -1, mono = true; for (const R of [0, 1, 2, 3, 4, 6]) { const v = regionRms(S.cardA.z, R, 0); if (v < prev - 1e-6) mono = false; prev = v; }
  check('Defocus blur grows monotonically with aperture radius', mono, 'wall rms at R=6 is ' + prev.toFixed(4));
  check('Aperture of radius 4 holds 49 cameras', (() => { let k = 0; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if ((i - 6) ** 2 + (j - 6) ** 2 <= 16) k++; return k === 49; })());
}

// 7. depth estimate against analytic truth
function evaluate(i0, j0, label, medTol, p90Tol) {
  const T = LF.truth(i0, j0), t1 = Date.now(), E = LF.estimateSync(lums, i0, j0), ms = Date.now() - t1;
  const mask = LF.maskFor(T.id, 3, 8), s = LF.errorStats(E.disp, T.z, mask);
  console.log('      ' + label + ': ' + s.n + ' interior pixels, median ' + (s.median * 100).toFixed(2) + ' %, p90 ' + (s.p90 * 100).toFixed(2) + ' %, within 5 % ' + (s.within5 * 100).toFixed(1) + ' %, RMSE ' + (s.rmse * 100).toFixed(2) + ' cm, MAE ' + (s.mae * 100).toFixed(2) + ' cm, ' + ms + ' ms');
  check('Estimated depth, ' + label + ': median error < ' + medTol + ' %', s.median * 100 < medTol, (s.median * 100).toFixed(2) + ' %');
  check('Estimated depth, ' + label + ': 90th percentile < ' + p90Tol + ' %', s.p90 * 100 < p90Tol, (s.p90 * 100).toFixed(2) + ' %');
  const per = {};
  for (let p = 0; p < W * H; p++) { if (!mask[p] || !(E.disp[p] > 0)) continue; (per[T.id[p]] = per[T.id[p]] || []).push(Math.abs(FB / E.disp[p] - T.z[p]) / T.z[p]); }
  console.log('      per object (median rel. error): ' + Object.keys(per).map(k => { const a = per[k].sort((x, y) => x - y); return LF.NAMES[k] + ' ' + (a[a.length >> 1] * 100).toFixed(2) + ' %'; }).join(', '));
  return { E, T, s };
}
const c = evaluate(6, 6, 'centre view', 0.5, 3);
check('Centre view: at least 95 % of interior pixels within 5 % of true depth', c.s.within5 > 0.95, (c.s.within5 * 100).toFixed(1) + ' %');
evaluate(0, 0, 'corner view (0,0)', 0.5, 3);
{
  const med = id => { const a = []; for (let p = 0; p < W * H; p++) if (c.T.id[p] === id && c.E.disp[p] > 0) a.push(FB / c.E.disp[p]); a.sort((x, y) => x - y); return a[a.length >> 1]; };
  const wall = med(0), cA = med(2), cB = med(3);
  check('Estimated plane depths recover 6.0 / 2.2 / 2.9 m within 2 %', Math.abs(wall - 6) < .12 && Math.abs(cA - 2.2) < .044 && Math.abs(cB - 2.9) < .058, 'wall ' + wall.toFixed(3) + ', card A ' + cA.toFixed(3) + ', card B ' + cB.toFixed(3));
}

console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
