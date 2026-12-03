// rigmath.js — pure vector/quaternion math for the SCP-096 rig (no three.js dependency, so it can be unit-tested in node).
// Loaded as a classic script in the page: exposes window.RM. In node (tests) it also sets module.exports.
(function (root) {
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const len = (a) => Math.hypot(a[0], a[1], a[2]);
  const norm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

  // quaternions are [x, y, z, w]
  function qFromUnitVectors(a, b) {
    const d = dot(a, b);
    if (d > 0.999999) return [0, 0, 0, 1];
    if (d < -0.999999) {
      const ax = Math.abs(a[0]) < 0.9 ? [1, 0, 0] : [0, 1, 0];
      const k = norm(cross(a, ax));
      return [k[0], k[1], k[2], 0];
    }
    const c = cross(a, b), w = 1 + d, n = Math.hypot(c[0], c[1], c[2], w);
    return [c[0] / n, c[1] / n, c[2] / n, w / n];
  }
  function qMul(a, b) {
    return [
      a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
      a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
      a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
      a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]
    ];
  }
  const qInv = (q) => [-q[0], -q[1], -q[2], q[3]];
  function qRot(q, v) {
    const qv = [q[0], q[1], q[2]];
    const t = mul(cross(qv, v), 2);
    return add(add(v, mul(t, q[3])), cross(qv, t));
  }

  // Two-bone IK in the parent's local frame.
  // s: shoulder position, p: target, L1/L2: bone lengths, pole: preferred elbow direction.
  // Bones hang along local -Y at rest. Returns the local quaternions for the shoulder and elbow joints.
  const DOWN = [0, -1, 0];
  function ik2(s, p, L1, L2, pole) {
    let d = sub(p, s);
    let dist = len(d);
    const dir = dist > 1e-6 ? mul(d, 1 / dist) : [0, -1, 0];
    dist = Math.min(Math.max(dist, Math.abs(L1 - L2) + 1e-3), L1 + L2 - 1e-3);
    const a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist);
    const h = Math.sqrt(Math.max(L1 * L1 - a * a, 0));
    let pp = sub(pole, mul(dir, dot(pole, dir)));
    if (len(pp) < 1e-4) pp = cross(dir, [0, 0, 1]);
    pp = norm(pp);
    const reach = add(s, mul(dir, dist));
    const elbow = add(add(s, mul(dir, a)), mul(pp, h));
    const upper = norm(sub(elbow, s));
    const fore = norm(sub(reach, elbow));
    const qs = qFromUnitVectors(DOWN, upper);
    const foreLocal = qRot(qInv(qs), fore);
    const qe = qFromUnitVectors(DOWN, foreLocal);
    return { qs, qe, elbow, wrist: reach };
  }
  // Forward kinematics check (used by tests): wrist position from the quaternions.
  function fk2(s, qs, qe, L1, L2) {
    const e = add(s, qRot(qs, [0, -L1, 0]));
    const w = add(e, qRot(qMul(qs, qe), [0, -L2, 0]));
    return { elbow: e, wrist: w };
  }

  const RM = { add, sub, mul, dot, cross, len, norm, qFromUnitVectors, qMul, qInv, qRot, ik2, fk2 };
  if (typeof window !== 'undefined') window.RM = RM;
  if (typeof module !== 'undefined' && module.exports) module.exports = RM;
  else if (root) root.RM = RM;
})(typeof globalThis !== 'undefined' ? globalThis : this);
