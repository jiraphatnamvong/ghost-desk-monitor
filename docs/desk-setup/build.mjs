// Figs: where the Ghost-Desk test desk stands and how the node tower is built (replaces the 18 Nov library-desk figure).
// Fig 1 is the whole desk in a student room with every part in its place;
// Fig 2 is the node tower close up (a box carrying the node on its front face and the prism sign on top),
// which comes apart on a click so every piece can be seen.
//
//   node docs/desk-setup/build.mjs           writes desk-setup.html (dark)
//   node docs/desk-setup/build.mjs --light   writes desk-setup-light.html
//
// World units are centimetres: x along the desk (left to right as you sit), y from the wall toward the chair, z up from
// the floor. The tower's turn and lean, the ToF distances and the radar gate in the page are computed here from the
// same geometry the drawing uses. Desk size is estimated from a photo of the desk; measure yours and change DESK.
// Built with the anatomy kit (kit/iso-kit.mjs, kit/lathe.mjs, vendored).
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./kit/iso-kit.mjs";
import * as G from "./kit/lathe.mjs";
import { figSign } from "./sign.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const theme = process.argv.includes("--light") ? "light" : "dark";
const RAD = Math.PI / 180;

// ================================================================ the model (cm)

const DESK = { x: -78, y: 0, w: 156, d: 55, r: 1 };
const DESK_TOP = 75;
const DESK_T = 2.5;
const LAPTOP = { x: -33, y: 20, w: 36, d: 24 };
const PAD = { x: 10, y: 24, w: 46, d: 30, r: 1.5 };
const SEAT_X = -8; // you sit in front of the laptop, a little toward the mouse
const CHEST = [SEAT_X, DESK.y + DESK.d + 22, 85]; // front of a seated chest, 22 cm in front of the desk edge
const CHAIR_DY = 25; // the chair and person of the first desk figure, moved to this desk
const CHAIR_BACK_Y = 79.5 + CHAIR_DY;

// The tower: a parcel box 20 x 12 cm, 22 cm tall, at the spot where the mirror stood.
const BOX = { w: 20, d: 12, h: 22 };
const TOWER_AT = [30, 12];
const toChest = [CHEST[0] - TOWER_AT[0], CHEST[1] - TOWER_AT[1]];
const TOWER_RANGE = Math.hypot(...toChest);
const YAW = Math.atan2(-toChest[0], toChest[1]); // turn so the box's front faces the chest

// The node: the breadboard on two velcro strips straight on the box front, its bottom edge 6 cm above the desk, so the
// sensors look straight ahead at about chest height (no plate, no wedge, no lean).
const BOARD_L = 16.5, BOARD_H = 5.5, BOARD_T = 0.85;
const BOARD_Z0 = 6; // bottom edge above the desk top
const BOARD_V = BOARD_Z0 + BOARD_H / 2; // board centre above the desk top
const VELCRO_T = 0.25;

// The sign: the servo stands upright on the box top, its shaft over the centre; a printed-card prism (7 cm sides,
// 10 cm tall, open top) sits on the servo's round horn and turns about a vertical axis, like a lighthouse.
const SIDE = 7;
const R_IN = SIDE / (2 * Math.sqrt(3));
const R_OUT = SIDE / Math.sqrt(3);
const TAPE_T = 0.15; // the square of double-sided foam tape under the servo
const SERVO_Z0 = BOX.h + TAPE_T;
const SERVO_Z1 = SERVO_Z0 + 3.8; // body top; the shaft sits 1 cm from the body's left end
const EAR_Z = SERVO_Z0 + 2.65; // underside of the ears (0.25 thick)
const HORN_Z = SERVO_Z1 + 0.62; // underside of the horn's disc (0.25 thick); its hub sits on the splined shaft below
const CAP_Z = HORN_Z + 0.25; // the doubled bottom cap, glued on the horn
const PRISM_Z0 = CAP_Z + 0.12;
const PRISM_Z1 = PRISM_Z0 + 10;
const FACE_AT = { "IN USE": 0, AWAY: 120, FREE: 240 }; // servo angle that shows each face toward the room
const PIN_Z = PRISM_Z0 + 1; // toothpick pin: out of one corner, 1 cm up, 1.5 cm past the corner
const PIN_LEN = 1.5;
const POST = { r: 5, at: 48, h: 7 }; // skewer post: 5 cm from the shaft, 18° past the pin at FREE, 7 cm tall

// ================================================================ shared geometry helpers

const lin = (o, ...terms) => terms.reduce((p, [v, s]) => [p[0] + v[0] * s, p[1] + v[1] * s, p[2] + v[2] * s], [...o]);
const rect = (u0, u1, v0, v1) => [[u0, v0], [u1, v0], [u1, v1], [u0, v1]];

function towerSpace(origin, yaw) {
  const ex = [Math.cos(yaw), Math.sin(yaw), 0];
  const ey = [-Math.sin(yaw), Math.cos(yaw), 0];
  const ez = [0, 0, 1];
  const W = ([x, y, z]) => lin(origin, [ex, x], [ey, y], [ez, z]);
  const dir = ([x, y, z]) => lin([0, 0, 0], [ex, x], [ey, y], [ez, z]);
  return { ex, ey, ez, W, dir };
}

// ================================================================ the tower, built in any camera

function tower(P, T, { tags = false, face: words = "FREE" } = {}) {
  const at = (p) => k.iso(p, P);
  const S = (paths, style) => k.solidSvg(paths, style);
  const L = (d, style) => k.lineSvg(d, style);
  const D = (points, style) => k.dotsSvg(points, style);
  const seg = (a, b) => k.segment(a, b, P);
  const up = T.ez;
  const V = G.viewOf(P);
  // an upright box in tower space
  const block = (x0, x1, y0, y1, z0, z1) => G.prismOf(G.frameOf(T.W([0, 0, 0]), up, T.ex, T.ey), rect(x0, x1, y0, y1), z0, z1, P);
  // around the sign's turning axis: r from the shaft at plan angle deg (0 = toward the box's right, 90 = toward its front)
  const pl = (r, deg, z) => T.W([r * Math.cos(deg * RAD), r * Math.sin(deg * RAD), z]);
  const radial = (deg) => T.dir([Math.cos(deg * RAD), Math.sin(deg * RAD), 0]);
  // text or a tape tag lying in a plane through o with axes u (right) and v (down)
  const planeMatrix = (o, u, v) => {
    const O = at(o), U = at(lin(o, [u, 1])), Vv = at(lin(o, [v, 1]));
    const f = (n) => Math.round(n * 1000) / 1000;
    return `matrix(${f(U[0] - O[0])} ${f(U[1] - O[1])} ${f(Vv[0] - O[0])} ${f(Vv[1] - O[1])} ${f(O[0])} ${f(O[1])})`;
  };
  const tag = (o, u, v, n, w = 2.6, h = 1.8) => {
    if (!tags) return "";
    const c = [o, lin(o, [u, w]), lin(o, [u, w], [v, h]), lin(o, [v, h])].map(at);
    return `<g class="tape"><path class="tape-fill" d="${k.pathOf(c, true)}"/>` +
      k.faceTextSvg(planeMatrix(lin(o, [u, w / 2], [v, h * 0.74]), u, v), String(n), { size: 1.35, tone: "hi", anchor: "middle" }) + "</g>";
  };
  const g = { base: [], servo: [], prism: [], post: [], front: [], wires: [], postFront: true };

  // ---- 1 box on 4 foam-tape pads (2)
  for (const [x, y] of [[-8.5, -4.5], [8.5, -4.5], [-8.5, 4.5], [8.5, 4.5]]) g.base.push(S(block(x - 1.2, x + 1.2, y - 1.2, y + 1.2, -0.0, 0.1), { tone: "lo", crease: "none" }));
  g.base.push(S(block(-BOX.w / 2, BOX.w / 2, -BOX.d / 2, BOX.d / 2, 0.1, BOX.h), { tone: "mid" }));
  // packing tape over the top flaps and down the front and back, and the flap seam
  const tapeLine = (pts) => L(k.pathOf(pts.map((p) => at(T.W(p)))), { tone: "faint" });
  for (const x of [-2.4, 2.4]) g.base.push(tapeLine([[x, -BOX.d / 2, BOX.h - 5], [x, -BOX.d / 2, BOX.h], [x, BOX.d / 2, BOX.h], [x, BOX.d / 2, BOX.h - 5]]));
  g.base.push(tapeLine([[-2.4, BOX.d / 2, BOX.h - 5], [2.4, BOX.d / 2, BOX.h - 5]]));
  g.base.push(tapeLine([[-BOX.w / 2, 0, BOX.h], [-2.4, 0, BOX.h]]), tapeLine([[2.4, 0, BOX.h], [BOX.w / 2, 0, BOX.h]]));
  // a printed shipping-label patch on the right side: three rule lines standing for its print
  for (let i = 0; i < 3; i++) g.base.push(L(seg(T.W([BOX.w / 2, 3.5, 7 - i * 1.1]), T.W([BOX.w / 2, -1.5 + i * 1.2, 7 - i * 1.1])), { tone: "faint", free: true }));
  g.base.push(tag(T.W([-BOX.w / 2 + 1.2, BOX.d / 2 + 0.02, 5.2]), T.ex, [0, 0, -1], 1));
  g.base.push(tag(T.W([-BOX.w / 2 - 3.6, BOX.d / 2 + 0.6, 0.12]), T.ex, T.ey, 2, 2.6, 1.8));
  // the square of double-sided foam tape the servo stands on
  g.base.push(S(block(-1.2, 3.2, -1.2, 1.2, BOX.h, BOX.h + TAPE_T), { tone: "lo", crease: "none" }));

  // ---- 6 the stop post: a 9 cm piece of skewer pushed through the box top and glued, standing 7 cm
  const postFoot = pl(POST.r, POST.at, BOX.h);
  g.post.push(S(G.disc(0, 0.12, 0.42, G.frameAlong(postFoot, up), P), { tone: "lo", crease: "none" })); // the glue at its foot
  g.post.push(S(G.disc(0, POST.h, 0.16, G.frameAlong(postFoot, up), P), { tone: "hi", lit: true }));
  g.postFront = G.dot3(G.sub3(postFoot, T.W([0, 0, BOX.h])), V) > 0;
  g.base.push(tag(T.W([2.6, BOX.d / 2 + 0.02, BOX.h - 0.6]), T.ex, [0, 0, -1], 6, 2.4, 1.7)); // on the box front, under the post

  // ---- 4 the servo standing on the tape, shaft up over the box-top centre; ears halfway up; lead out of its right end
  g.servo.push(S(block(-1, 3, -1, 1, SERVO_Z0, EAR_Z), { tone: "mid" }));
  g.servo.push(S(block(2.75, 3.3, -0.35, 0.35, SERVO_Z0 + 0.2, SERVO_Z0 + 0.7), { tone: "lo" })); // the lead's gland
  g.servo.push(S(block(-1.7, 3.7, -1, 1, EAR_Z, EAR_Z + 0.25), { tone: "mid" }));
  g.servo.push(D([[-1.35, -0.5], [-1.35, 0.5], [3.35, -0.5], [3.35, 0.5]].map(([x, y]) => at(T.W([x, y, EAR_Z + 0.25]))), { size: 0.3, tone: "lo" }));
  g.servo.push(S(block(-1, 3, -1, 1, EAR_Z + 0.25, SERVO_Z1), { tone: "mid" }));
  // the label on its front face, as three rule lines
  for (let i = 0; i < 3; i++) g.servo.push(L(seg(T.W([1.0, 1.02, SERVO_Z0 + 2.2 - i * 0.55]), T.W([2.7 - i * 0.35, 1.02, SERVO_Z0 + 2.2 - i * 0.55])), { tone: "faint", free: true }));
  g.servo.push(tag(T.W([-0.9, 1.02, EAR_Z - 0.25]), T.ex, [0, 0, -1], 4, 1.6, 1.4));
  // output boss and splined shaft, then the round horn on it
  g.servo.push(S(G.disc(0, 0.2, 0.6, G.frameAlong(T.W([0, 0, SERVO_Z1]), up), P), { tone: "mid" }));
  g.servo.push(S(G.disc(0.23, HORN_Z - SERVO_Z1, 0.45, G.frameAlong(T.W([0, 0, SERVO_Z1]), up), P), { tone: "hi" }));
  g.servo.push(S(G.disc(0, 0.25, 1.15, G.frameAlong(T.W([0, 0, HORN_Z]), up), P), { tone: "hi", lit: true }));

  // ---- 5 the prism: printed card, open at the top, its doubled bottom cap glued on the horn
  const tri = [30, 150, 270].map((a) => [R_OUT * Math.cos(a * RAD), R_OUT * Math.sin(a * RAD)]); // corners at FREE
  const PF = G.frameOf(T.W([0, 0, 0]), up, T.ex, T.ey);
  g.prism.push(S(G.prismOf(PF, tri, CAP_Z, CAP_Z + 0.06, P), { tone: "mid" }));
  g.prism.push(S(G.prismOf(PF, tri, CAP_Z + 0.06, PRISM_Z0, P), { tone: "mid" }));
  g.prism.push(S(G.prismOf(PF, tri, PRISM_Z0, PRISM_Z1, P), { tone: "hi" }));
  // the open top: the inside of the tube inside the card's thin wall
  const topTri = tri.map(([x, y]) => at(T.W([x, y, PRISM_Z1])));
  const inner = tri.map(([x, y]) => at(T.W([x * 0.94, y * 0.94, PRISM_Z1])));
  g.prism.push(`<path d="${k.pathOf(inner, true)}" style="fill:var(--anatomy-shade-0);stroke:var(--anatomy-mid);stroke-width:var(--anatomy-weight)"/>`);
  g.prism.push(L(k.pathOf(topTri, true), { tone: "hi" }));
  // the faces: colour and word on each face the camera sees, at the servo angle of each state shown
  const SIGN = { "IN USE": "pink", AWAY: "yellow", FREE: "green" };
  const list = Array.isArray(words) ? words : [words];
  for (const shown of list) {
    const s = FACE_AT[shown];
    const when = Array.isArray(words) ? ` data-when="${shown === "IN USE" ? "seated" : "empty"}"` : "";
    const out = [];
    for (const word of Object.keys(SIGN)) {
      const N = radial(90 + s - FACE_AT[word]);
      const facing = G.dot3(N, V);
      if (facing <= 0.02) continue;
      const right = G.cross3(N, up); // the reader's right on that face (the projection draws x to the right from the front)
      const c = lin(T.W([0, 0, (PRISM_Z0 + PRISM_Z1) / 2]), [N, R_IN + 0.02]);
      const half = SIDE / 2 - 0.3, tall = 4.65;
      const quad = [lin(c, [right, -half], [up, tall]), lin(c, [right, half], [up, tall]), lin(c, [right, half], [up, -tall]), lin(c, [right, -half], [up, -tall])].map(at);
      out.push(`<path class="sign-face" data-c="${SIGN[word]}" d="${k.pathOf(quad, true)}"/>`);
      if (facing > 0.3) {
        out.push(k.faceTextSvg(planeMatrix(lin(c, [up, 1.6]), right, [0, 0, -1]), word, { size: 1.35, tone: "hi", anchor: "middle" }));
        out.push(k.faceTextSvg(planeMatrix(lin(c, [up, -0.2]), right, [0, 0, -1]), "D01", { size: 0.8, tone: "hi", anchor: "middle" }));
      }
    }
    // the stop pin turns with the prism: out of the corner between FREE and IN USE
    const pinAt = 30 + (s - 240);
    out.push(S(G.disc(0, PIN_LEN + 0.15, 0.13, G.frameAlong(pl(R_OUT - 0.15, pinAt, PIN_Z), radial(pinAt)), P), { tone: "hi", lit: true }));
    g.prism.push(when ? `<g${when}>${out.join("")}</g>` : out.join(""));
  }
  g.prism.push(tag(lin(T.W([0, 0, PRISM_Z0 + 3.0]), [radial(90), R_IN + 0.03], [T.ex, -1.9]), T.ex, [0, 0, -1], 5, 1.7, 1.5));

  // ---- 3 the node: velcro strips, then the breadboard straight on the box front
  const PL = G.frameOf(T.W([0, BOX.d / 2, BOARD_V]), T.ey, T.ex, up); // u along the board, v up, s out of the box
  const on = (u, v, s) => lin(PL.o, [PL.u, u], [PL.v, v], [PL.a, s]);
  const boxOn = (u0, u1, v0, v1, s0, s1) => G.prismOf(PL, rect(u0, u1, v0, v1), s0, s1, P);
  for (const u of [-6.6, 4.2]) g.front.push(S(boxOn(u, u + 2.4, -2.4, 2.4, 0, VELCRO_T), { tone: "lo", crease: "none" }));
  const b = VELCRO_T; // board back
  const face = (u, v, s = 0) => on(u, v, b + BOARD_T + s);
  g.front.push(S(boxOn(-BOARD_L / 2, BOARD_L / 2, -BOARD_H / 2, BOARD_H / 2, b, b + BOARD_T), { tone: "hi", crease: "faint" }));
  for (const v of [-2.25, -1.9, 1.9, 2.25]) g.front.push(L(seg(face(-BOARD_L / 2, v), face(BOARD_L / 2, v)), { tone: "faint" }));
  g.front.push(L(seg(face(-BOARD_L / 2, 0), face(BOARD_L / 2, 0)), { tone: "faint" }));
  const holes = [];
  for (let u = -7.6; u <= 7.6; u += 0.5) for (const v of [-1.5, -1.0, -0.5, 0.5, 1.0, 1.5]) holes.push(at(face(u, v)));
  g.front.push(D(holes, { size: 0.16, tone: "lo" }));
  const part = (u0, u1, v0, v1, s0, s1, style) => S(boxOn(u0, u1, v0, v1, b + BOARD_T + s0, b + BOARD_T + s1), style);
  // FireBeetle 2 with its module shield and USB-C
  g.front.push(part(-7.9, -2.2, -1.3, 1.3, 0, 0.35, { tone: "mid" }));
  g.front.push(part(-6.6, -4.4, -0.9, 0.9, 0.35, 0.6, { tone: "mid" }));
  g.front.push(part(-8.4, -7.6, -0.45, 0.45, 0.05, 0.35, { tone: "lo" }));
  g.front.push(D([-7.4, -6.9, -6.4, -5.9, -5.4, -4.9, -4.4, -3.9, -3.4, -2.9].map((u) => at(face(u, -1.1, 0.35))), { size: 0.2, tone: "lo" }));
  // C1 standing out of the board, the servo plug, the DC jack leads
  const capF = G.frameAlong(face(-1.2, -1.4), T.ey);
  g.front.push(S(G.disc(0, 2.1, 0.62, capF, P), { tone: "lo" }));
  g.front.push(part(0.0, 1.1, -2.3, -1.8, 0, 0.7, { tone: "lo" }));
  // LD2410 radar, VL53L1X distance sensor
  g.front.push(part(1.6, 4.4, -1.7, 1.7, 0, 0.18, { tone: "mid" }));
  g.front.push(part(1.9, 4.1, -0.8, 0.8, 0.3, 0.45, { tone: "hi", lit: true }));
  for (const u of [2.3, 3.0, 3.7]) g.front.push(L(G.circleOf(G.frameAlong(face(u, 0.15, 0.45), T.ey), 0, 0.22, P, 12), { tone: "lit" }));
  g.front.push(part(5.5, 6.9, -0.5, 1.3, 0, 0.18, { tone: "mid" }));
  g.front.push(S(G.disc(0, 0.12, 0.22, G.frameAlong(face(6.2, 0.4, 0.18), T.ey), P), { tone: "lo", lit: true }));
  // the camera on its ribbon, bent down toward the desk and chair
  const camA = T.dir([0, Math.cos(42 * RAD), -Math.sin(42 * RAD)]);
  const camO = face(-1.2, 1.9, 0.5);
  const CAM = G.frameOf(camO, camA, T.ex, G.cross3(camA, T.ex).map((x) => -x));
  g.front.push(L(seg(face(-1.2, 1.2, 0.36), camO), { tone: "mid" }));
  g.front.push(S(G.prismOf(CAM, rect(-0.45, 0.45, -0.45, 0.45), 0, 0.45, P), { tone: "mid" }));
  g.front.push(S(G.disc(0.45, 0.85, 0.3, CAM, P), { tone: "lo", lit: true }));
  g.front.push(tag(face(4.9, -0.7, 0.01), PL.u, PL.v.map((x) => -x), 3, 2.4, 1.6));

  // ---- leads: the servo lead from its gland along the box top and down the box's right side to the board's servo
  // plug; the DC lead from the board's top left down the box's left side to the power strip
  const servoLead = [T.W([3.3, 0, SERVO_Z0 + 0.45]), T.W([BOX.w / 2 - 0.3, 0, BOX.h + 0.1]), T.W([BOX.w / 2 + 0.15, 0.6, BOX.h - 1.5]), T.W([BOX.w / 2 + 0.15, 3.5, 14]), T.W([BOX.w / 2 + 0.15, BOX.d / 2 + 0.2, BOARD_Z0 + 1]), face(0.55, -2.05, 0.7)].map(at);
  g.wires.push(k.wireSvg(servoLead[0], servoLead[servoLead.length - 1], { via: servoLead.slice(1, -1), tone: "mid", size: 0.8 }));
  const dcLead = [face(-1.6, 2.6, 0.2), on(-9.2, 3.4, 0.6), T.W([-BOX.w / 2 - 0.4, BOX.d / 2 + 1.2, 1.2]), T.W([-BOX.w / 2 - 4.5, BOX.d / 2 + 4, 0.2])].map(at);
  return {
    g,
    radar: face(3.0, 0, 0.45),
    tof: face(6.2, 0.4, 0.3),
    lens: G.pointOf(CAM, 0.85, 0, 0),
    boardCentre: face(0, 0),
    normal: T.ey,
    dcLead,
  };
}

// painter's order of the tower's groups: the stop post goes behind or in front of the sign, as the camera sees it
const towerLayers = (g) => [g.base, ...(g.postFront ? [g.servo, g.prism, g.post] : [g.post, g.servo, g.prism]), g.front, g.wires];

// ================================================================ Fig 2: the tower close up

function figTower() {
  const WIDTH = 640, HEIGHT = 520;
  const T0 = towerSpace([0, 0, 0], 0);
  const P = k.fitProjection(
    [[-18, -10, -2.5], [18, -10, -2.5], [-18, 18, -2.5], [18, 18, -2.5], [-10, -4, 50], [10, 4, 50], [0, 16, 22]],
    WIDTH, HEIGHT, { pad: 20, azimuth: 58, elevation: 28 },
  );
  const at = (p) => k.iso(p, P);
  const tw = tower(P, T0, { tags: true, face: "FREE" });
  const desk = { x: -18, y: -10, w: 36, d: 28, r: 1.2 };
  const base = [
    `<path class="iso-halo" d="${k.haloOf(desk, -2.5, 2.5, P)}"/>`,
    k.solidSvg(k.slabOf(desk, -2.5, 2.5, P, 4, 0.8), { tone: "lo" }),
    // masking-tape outline of the box's spot on the desk
    k.lineSvg(k.planOutline({ x: -BOX.w / 2 - 0.6, y: -BOX.d / 2 - 0.6, w: BOX.w + 1.2, d: BOX.d + 1.2, r: 0.2 }, 0.02, P, 2), { tone: "mid", dashed: true }),
  ];
  const lead = tw.dcLead;
  const dc = k.wireSvg(lead[0], lead[lead.length - 1], { via: lead.slice(1, -1), tone: "mid", size: 0.8 });
  const shift = (by, inner, name) => `<g data-part="${name}" data-apart="${k.translateAlong(P, by)}" style="transition:transform .9s cubic-bezier(.3,.7,.2,1)">${inner}</g>`;
  const body = [
    ...base,
    `<g data-part="base">${tw.g.base.join("")}</g>`,
    ...(tw.g.postFront ? [] : [tw.g.post.join("")]),
    shift([0, 0, 5], tw.g.servo.join(""), "servo"),
    shift([0, 0, 13], tw.g.prism.join(""), "prism"),
    ...(tw.g.postFront ? [tw.g.post.join("")] : []),
    shift([0, 8, 0], tw.g.front.join(""), "front"),
    `<g data-wires style="transition:opacity .5s ease">${tw.g.wires.join("")}${dc}</g>`,
  ];
  const svg = k.figureSvg({
    width: WIDTH, height: HEIGHT,
    label: "The node tower: a parcel box on foam-tape pads; on its front the node breadboard sits straight on two velcro strips, with its radar, distance sensor and camera; on its top a servo stands upright on a square of foam tape, and a printed-card triangular prism sign, open at the top, sits on the servo's round horn and turns about a vertical axis. A toothpick pin out of one prism corner meets a skewer post standing in the box top. Numbered tape tags mark each part.",
    body,
  });
  const live = `
{
  const stage = document.querySelector('[data-fig="tower"]');
  const parts = stage.querySelectorAll("[data-part]");
  const wires = stage.querySelector("[data-wires]");
  const readout = stage.closest(".iso-figure").querySelector("[data-readout]");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  let apart = false;
  // SVG transform attributes do not animate, so each part moves with a CSS transform carrying its offset
  parts.forEach((p) => {
    const m = /translate\\(([-\\d.]+) ([-\\d.]+)\\)/.exec(p.dataset.apart || "");
    p.dataset.dx = m ? m[1] : "0";
    p.dataset.dy = m ? m[2] : "0";
    if (still.matches) p.style.transition = "none";
  });
  function set(next) {
    apart = next;
    parts.forEach((p) => { p.style.transform = apart ? "translate(" + p.dataset.dx + "px," + p.dataset.dy + "px)" : "translate(0px,0px)"; });
    wires.style.opacity = apart ? "0" : "1";
    readout.textContent = apart ? "apart · every piece lifted off its seat" : "assembled · as it stands on the desk";
    stage.setAttribute("aria-pressed", apart ? "true" : "false");
  }
  stage.addEventListener("click", () => set(!apart));
  stage.addEventListener("keydown", (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); set(!apart); } });
  set(location.hash === "#apart");
}
`;
  const plate = k.plateHtml({
    fig: "Fig 2",
    title: "The node tower",
    hint: "Click: take it apart",
    readout: "assembled · as it stands on the desk",
    keys: [
      { mark: "raised", label: "1 Box: cardboard parcel box 20 × 12 × 22 cm, a book inside for weight" },
      { mark: "flat", label: "2 Pads: double-sided foam tape under the box; masking-tape outline on the desk" },
      { mark: "raised", label: `3 Node: the breadboard on two velcro strips, straight on the box front, bottom edge ${BOARD_Z0} cm above the desk` },
      { mark: "raised", label: "4 Servo TD-7120MG standing on the box top, shaft up, on foam tape and a bead of glue" },
      { mark: "raised", label: `5 Prism: printed card, three ${SIDE} × 10 cm faces, doubled bottom cap glued onto the round horn, open top` },
      { mark: "lit", label: "6 Stop: a toothpick pin in a prism corner, a skewer post in the box top" },
      { mark: "dim", label: "Servo lead down the box's right side to the board's plug · DC lead to the power strip" },
    ],
    caption: `The box carries everything, so the tower moves as one piece and the sensors keep their aim. The board sits straight on the box front with no lean: its bottom edge ${BOARD_Z0} cm above the desk puts the sensors at about chest height, so they look straight at a seated chest and, with the chair empty, at the chair's back. The sign is a printed-card prism that turns about an upright axis on the servo's horn: gravity cannot turn it, so it needs no balancing, and it weighs only a few grams. Its corners swing ${R_OUT.toFixed(2)} cm from the shaft, inside the box top. A toothpick out of one corner meets a skewer post ${POST.r} cm from the shaft, 18° past FREE, so the sign can't turn further than it should. No foam board, no screws: the servo stands on foam tape, and velcro lets the board lift off for a repair; the circuit stays on its breadboard, taped and tied down for moving.`,
    body: `<div class="iso-stage" data-fig="tower" tabindex="0" role="button" aria-pressed="false" aria-label="Node tower: press to take it apart or put it back together">${svg}</div>`,
  });
  return { plate, live };
}

// ================================================================ Fig 1: the whole desk

function figDesk() {
  const WIDTH = 640, HEIGHT = 520;
  const FLOOR = { x: -82, y: -4, w: 164, d: 118, r: 3 };
  const WALL_H = 112;
  const P = k.fitProjection(
    [[-82, -4, WALL_H], [82, -4, WALL_H], [-82, 114, 0], [82, 114, 0], [82, -4, 0], [SEAT_X, 90, 126]],
    WIDTH, HEIGHT, { pad: 6, azimuth: 50, elevation: 38 },
  );
  const at = (p) => k.iso(p, P);
  const S = (paths, style) => k.solidSvg(paths, style);
  const L = (d, style) => k.lineSvg(d, style);
  const D = (points, style) => k.dotsSvg(points, style);
  const seg = (a, b) => k.segment(a, b, P);
  const V = G.viewOf(P);
  const depth = (p) => G.dot3(p, V);
  const T = towerSpace([TOWER_AT[0], TOWER_AT[1], DESK_TOP], YAW);
  const tw = tower(P, T, { face: ["IN USE", "FREE"] });

  // numbers from the drawn geometry
  const hitY = (o, d, y) => { const t = (y - o[1]) / d[1]; return { t, p: lin(o, [d, t]) }; };
  const N = tw.normal;
  const tofPerson = hitY(tw.tof, N, CHEST[1]);
  const tofEmpty = hitY(tw.tof, N, CHAIR_BACK_Y);
  const radarPerson = hitY(tw.radar, N, CHEST[1]);
  const gate = Math.floor(radarPerson.t / 75);
  const GW_AT = [-43.5, 9, DESK_TOP];
  const gwOff = Math.acos(G.dot3(G.unit3([GW_AT[0] - tw.radar[0], GW_AT[1] - tw.radar[1], 0]), G.unit3([N[0], N[1], 0]))) / RAD;
  const TEXT = {
    seated: `seated · ToF ${(tofPerson.t / 100).toFixed(2)} m · radar gate ${gate} · IN USE`,
    empty: `empty · ToF ${(tofEmpty.t / 100).toFixed(2)} m to the chair back · FREE`,
  };

  // flat masking-tape tag with a number, lying on a top surface
  const tagTop = (x, y, z, n) => {
    const c = [[x, y], [x + 8, y], [x + 8, y + 5.5], [x, y + 5.5]].map(([a, b2]) => at([a, b2, z + 0.05]));
    return `<g class="tape"><path class="tape-fill" d="${k.pathOf(c, true)}"/>${k.faceTextSvg(k.topMatrix([x + 4, y + 4.3], z + 0.06, P, "x"), String(n), { size: 4.6, tone: "hi", anchor: "middle" })}</g>`;
  };

  // ---- room: floor, wall with its socket plate
  const room = [];
  room.push(`<path class="iso-halo" d="${k.haloOf(FLOOR, -3, 3, P)}"/>`);
  room.push(S(k.slabOf(FLOOR, -3, 3, P, 6, 0.8), { tone: "lo" }));
  for (const x of [-46, -6, 34, 74]) room.push(L(k.lineOnTop([x, FLOOR.y + 4], [x, FLOOR.y + FLOOR.d], 0, P), { tone: "faint" }));
  for (const y of [36, 76]) room.push(L(k.lineOnTop([FLOOR.x, y], [FLOOR.x + FLOOR.w, y], 0, P), { tone: "faint" }));
  const wall = { x: -86, y: -4, w: 172, d: 4, r: 0 };
  room.push(S(k.slabOf(wall, 0, WALL_H, P, 2), { tone: "mid", inner: L(k.sideSeam(wall, 8, P, 2), { tone: "faint" }) }));
  const sock = { x: 44, y: -0.4, w: 16, d: 0.4, r: 0 };
  room.push(S(k.slabOf({ x: 44, y: 0, w: 16, d: 0.5, r: 0.3 }, 88, 8, P, 2), { tone: "hi" }));
  for (const x of [48, 56]) room.push(S(k.cylinder(x, 0.6, 1.6, 90.5, 0.01, P, 16), { tone: "lo", crease: "none" }));
  void sock;

  // ---- desk: top, side panels, drawer on the left, open shelf with a basket on the right
  const deskParts = [];
  const panel = (x) => S(k.slabOf({ x, y: DESK.y + 1, w: 2, d: DESK.d - 2, r: 0.3 }, 0, DESK_TOP - DESK_T, P, 2), { tone: "mid" });
  deskParts.push(panel(-77), panel(28));
  deskParts.push(S(k.slabOf({ x: 30, y: 2, w: 46, d: 51, r: 0.3 }, 40, 2, P, 2), { tone: "lo" })); // shelf
  const basket = { x: 36, y: 22, w: 28, d: 28, r: 1 };
  deskParts.push(S(k.slabOf(basket, 42, 10, P, 4, 0.3), { tone: "hi", inner: L(k.sideSeam(basket, 47, P, 4), { tone: "faint" }) }));
  deskParts.push(panel(75));
  const drawer = { x: -75, y: 52, w: 103, d: 3, r: 0.3 };
  deskParts.push(S(k.slabOf(drawer, 58, DESK_TOP - DESK_T - 58, P, 2), { tone: "mid" }));
  deskParts.push(S(k.slabOf({ x: -27, y: 54.5, w: 8, d: 1.2, r: 0.5 }, 64, 1.2, P, 3), { tone: "hi" }));
  deskParts.push(S(k.slabOf(DESK, DESK_TOP - DESK_T, DESK_T, P, 4, 1.0), { tone: "mid", inner: L(k.sideSeam(DESK, DESK_TOP - 1.1, P, 4), { tone: "faint" }) }));

  // ---- on the desk, back to front
  const items = [];
  // protein tub at the back left
  items.push({ at: [-64, 12, 85], svg: S(k.cylinder(-64, 12, 9, DESK_TOP, 19, P, 40), { tone: "mid" }) + S(k.cylinder(-64, 12, 9.4, DESK_TOP + 19, 3, P, 40, 0.4), { tone: "hi" }) + L(k.sideArc(-64, 12, 9.4, DESK_TOP + 20.5, P), { tone: "faint" }) });
  // gateway breadboard with its three room sensors, USB-C to the laptop's left side
  const gw = (() => {
    const bb = { x: -52, y: 6, w: 17, d: 6, r: 0.4 };
    const z = DESK_TOP + 0.85, o = [];
    o.push(`<path class="iso-halo" d="${k.haloOf(bb, DESK_TOP, 1, P)}" style="filter:blur(3px)"/>`);
    o.push(S(k.slabOf(bb, DESK_TOP, 0.85, P, 2, 0.2), { tone: "hi" }));
    o.push(L(k.lineOnTop([bb.x, bb.y + 3], [bb.x + bb.w, bb.y + 3], z, P), { tone: "faint" }));
    o.push(S(k.slabOf({ x: bb.x + 0.4, y: bb.y + 1.1, w: 6.3, d: 2.6, r: 0.2 }, z, 0.35, P, 2), { tone: "mid" }));
    o.push(S(k.slabOf({ x: bb.x + 8.3, y: bb.y + 1.4, w: 1.6, d: 1.9, r: 0.1 }, z, 0.2, P, 2), { tone: "mid" }));
    o.push(S(k.cylinder(bb.x + 9.1, bb.y + 2.4, 0.48, z + 0.2, 0.6, P, 16), { tone: "lo" }));
    o.push(S(k.slabOf({ x: bb.x + 11, y: bb.y + 1.2, w: 1.5, d: 2.1, r: 0.1 }, z, 0.2, P, 2), { tone: "mid" }));
    o.push(S(k.slabOf({ x: bb.x + 14.6, y: bb.y + 1.4, w: 1.6, d: 1.6, r: 0.1 }, z, 0.25, P, 2), { tone: "mid" }));
    o.push(k.wireSvg(at([bb.x + 6.7, bb.y + 2.4, z + 0.2]), at([LAPTOP.x, 30, DESK_TOP + 1.1]), { via: [at([bb.x + 7.4, bb.y + 2.4, DESK_TOP + 0.3]), at([-36, 14, DESK_TOP + 0.3]), at([-35, 30, DESK_TOP + 0.3])], tone: "mid", size: 0.8 }));
    o.push(tagTop(-50, 14, DESK_TOP, 2));
    return o.join("");
  })();
  items.push({ at: [-43, 9, 77], svg: gw });
  // laptop: base with keys and trackpad, lid leaning back
  const lap = (() => {
    const o = [];
    const base = { ...LAPTOP, r: 1 };
    o.push(`<path class="iso-halo" d="${k.haloOf(base, DESK_TOP, 1, P)}" style="filter:blur(3px)"/>`);
    o.push(S(k.slabOf(base, DESK_TOP, 2, P, 3, 0.4), { tone: "mid" }));
    const keys = [];
    for (let r = 0; r < 5; r++) for (let c = 0; c < 15; c++) keys.push(at([LAPTOP.x + 3.6 + c * 2, LAPTOP.y + 3 + r * 1.9, DESK_TOP + 2]));
    o.push(D(keys, { size: 0.32, tone: "lo" }));
    o.push(L(k.planOutline({ x: LAPTOP.x + 12, y: LAPTOP.y + 14.2, w: 12, d: 7.5, r: 0.6 }, DESK_TOP + 2, P, 3), { tone: "faint" }));
    const lean = 14 * RAD;
    const F = G.frameOf([LAPTOP.x + LAPTOP.w / 2, LAPTOP.y + 0.6, DESK_TOP + 2], [0, Math.cos(lean), Math.sin(lean)], [1, 0, 0], [0, -Math.sin(lean), Math.cos(lean)]);
    o.push(S(G.prismOf(F, rect(-18, 18, 0, 23), -0.6, 0, P), { tone: "mid" }));
    o.push(S(G.prismOf(F, rect(-17, 17, 1.6, 22), 0, 0.05, P), { tone: "lo", crease: "none" }));
    o.push(tagTop(-28, 46, DESK_TOP, 4));
    return o.join("");
  })();
  items.push({ at: [-15, 30, 80], svg: lap });
  // mousepad and mouse
  items.push({ at: [33, 40, 75.2], svg: S(k.slabOf(PAD, DESK_TOP, 0.3, P, 4), { tone: "lo" }) + L(k.planOutline(k.insetPlan(PAD, 0.6), DESK_TOP + 0.3, P, 4), { tone: "faint" }) + S(k.slabOf({ x: 27, y: 32, w: 6, d: 10, r: 3 }, DESK_TOP + 0.3, 2.6, P, 6, 0.6), { tone: "hi" }) });
  // power strip at the right end, the node's adapter in it, its lead up to the wall socket and to the tower
  const strip = (() => {
    const o = [];
    const s = { x: 60, y: 8, w: 6, d: 34, r: 0.8 };
    o.push(S(k.slabOf(s, DESK_TOP, 3.4, P, 3, 0.4), { tone: "hi" }));
    for (let i = 0; i < 5; i++) o.push(D([at([62, 20 + i * 4.5, DESK_TOP + 3.4]), at([64, 20 + i * 4.5, DESK_TOP + 3.4])], { size: 0.35, tone: "lo" }));
    o.push(S(k.slabOf({ x: 59.6, y: 12.5, w: 6.8, d: 4.6, r: 0.6 }, DESK_TOP + 3.4, 4.2, P, 3, 0.3), { tone: "hi" }));
    o.push(tagTop(67, 28, DESK_TOP, 3));
    return o.join("");
  })();
  items.push({ at: [63, 25, 77], svg: strip });
  const leads =
    k.wireSvg(at([63, 8, DESK_TOP + 1.5]), at([48, 0.6, 92]), { via: [at([63, 3, DESK_TOP + 0.3]), at([49, 1, DESK_TOP + 0.3])], tone: "mid", size: 0.8 }) +
    k.wireSvg(at([59.6, 14.8, DESK_TOP + 5]), at(T.W([-BOX.w / 2 - 0.6, -BOX.d / 2 - 1.5, 0.3])), { via: [at([57, 14.8, DESK_TOP + 0.3]), at(T.W([BOX.w / 2 + 2, -BOX.d / 2 - 1.5, 0.3]))], tone: "mid", size: 0.8 });
  // the tower, its tape outline and its tag
  const towerSvg = [
    L(k.pathOf([[-10.6, -6.6], [10.6, -6.6], [10.6, 6.6], [-10.6, 6.6]].map(([x, y]) => at(T.W([x, y, 0.03]))), true), { tone: "mid", dashed: true }),
    // the prism and the servo's frame swap in the painter's order with the end of the sign the camera sees
    ...towerLayers(tw.g).map((list) => list.join("")),
    tagTop(44, 12, DESK_TOP, 1),
  ].join("");
  items.push({ at: [TOWER_AT[0], TOWER_AT[1], 86], svg: leads + `<g data-tower>${towerSvg}</g>` });

  // ---- chair, person and the beams
  const chairParts = [], personParts = [];
  const CX = SEAT_X, CY = CHAIR_DY;
  const seat = { x: CX - 20, y: 44 + CY, w: 40, d: 40, r: 3 };
  for (const [x, y] of k.corners(seat, 3)) chairParts.push({ at: [x, y, 20], svg: S(k.cylinder(x, y, 1.4, 0, 43, P, 16), { tone: "mid" }) });
  chairParts.push({ at: [CX, 64 + CY, 30], svg: S(k.slabOf({ x: CX - 17, y: 62.5 + CY, w: 34, d: 2, r: 0.6 }, 28, 2, P, 2), { tone: "lo" }) });
  chairParts.push({ at: [CX, 64 + CY, 44.5], svg: S(k.slabOf(seat, 43, 3, P, 6, 0.6), { tone: "mid", inner: L(k.sideSeam(seat, 44.5, P, 6), { tone: "faint" }) }) });
  for (const x of [-17, 17]) chairParts.push({ at: [CX + x, 81 + CY, 66], svg: S(k.slabOf({ x: CX + x - 1.4, y: 80 + CY, w: 2.8, d: 2.8, r: 0.6 }, 46, 42, P, 3), { tone: "mid" }) });
  chairParts.push({ at: [CX, 81.5 + CY, 75], svg: S(k.slabOf({ x: CX - 18, y: CHAIR_BACK_Y, w: 36, d: 2.4, r: 1 }, 62, 24, P, 4, 0.6), { tone: "mid" }) });
  // floor tape: an L at each front leg, where the empty chair goes
  const floorTape = [];
  for (const sx of [-1, 1]) {
    const x = CX + sx * 20, y = 44 + CY;
    floorTape.push(L(k.onTop([[x - sx * 5, y - 1], [x + sx * 1, y - 1], [x + sx * 1, y + 5]], 0.05, P), { tone: "hi" }));
  }
  floorTape.push(tagTop(CX - 34, 47 + CY, 0, 5));
  const add = (p, svg) => personParts.push({ at: [p[0] + CX, p[1] + CY, p[2]], svg });
  const PS = (plan, z, h, steps, bevel) => S(k.slabOf({ ...plan, x: plan.x + CX, y: plan.y + CY }, z, h, P, steps, bevel), { tone: "hi" });
  for (const x of [-8, 8]) {
    add([x, 25, 2], S(k.slabOf({ x: x - 4 + CX, y: 17 + CY, w: 8, d: 13, r: 2.5 }, 0, 4, P, 4, 0.3), { tone: "lo" }));
    add([x, 29, 24], PS({ x: x - 3.4, y: 25.5, w: 6.8, d: 6.8, r: 2.5 }, 4, 41, 5));
    add([x, 42, 50], PS({ x: x - 4.2, y: 25, w: 8.4, d: 33, r: 3.2 }, 45, 11, 6, 0.4));
  }
  add([0, 61, 75], PS({ x: -15, y: 52, w: 30, d: 18, r: 6 }, 49, 52, 8, 0.8));
  add([0, 61, 104], S(k.cylinder(CX, 61 + CY, 4, 101, 5, P, 20), { tone: "hi" }));
  add([0, 60, 116], S(G.sphereOf([CX, 60 + CY, 116], 10, P), { tone: "hi" }));
  for (const x of [-19, 19]) {
    add([x, 60, 86], PS({ x: x - 3.2, y: 56.5, w: 6.4, d: 7, r: 2.6 }, 76, 22, 5));
    add([x, 40, 78], PS({ x: x - 3.2, y: 22, w: 6.4, d: 38, r: 2.6 }, DESK_TOP + 0.2, 5.6, 5, 0.3));
    add([x, 18, 77], PS({ x: x - 3, y: 13, w: 6, d: 9, r: 2.4 }, DESK_TOP + 0.2, 3.2, 5));
  }
  const cone = (origin, axis, length, half, fill) => {
    const F = G.frameAlong(origin, axis);
    const rim = Array.from({ length: 40 }, (_, i) => G.pointOf(F, length, length * Math.tan(half), (i / 40) * Math.PI * 2));
    return `<path d="${k.pathOf(G.hullOf([at(origin), ...rim.map(at)]), true)}" style="fill:var(--anatomy-lit);fill-opacity:${fill};stroke:none"/>`;
  };
  const beams = (state) => {
    const hit = state === "seated" ? tofPerson.p : tofEmpty.p;
    const o = [cone(tw.radar, N, Math.min(75, radarPerson.t), 0.36, state === "seated" ? 0.08 : 0.045)];
    o.push(L(seg(tw.tof, hit), { tone: "lit" }), D([at(tw.tof), at(hit)], { size: 0.7, tone: "lit" }));
    for (const p of [[DESK.x + DESK.w - 20, DESK.d, DESK_TOP], [DESK.x + 22, DESK.d, DESK_TOP], [CX - 20, 84 + CY, 46], [CX + 20, 84 + CY, 46]]) o.push(L(seg(tw.lens, p), { tone: "lo", dotted: true }));
    return o.join("");
  };
  const scene = (state) => [...chairParts, ...(state === "seated" ? personParts : []), { at: [CX, 40, 90], svg: beams(state) }]
    .sort((a, b) => depth(a.at) - depth(b.at)).map((i) => i.svg).join("");

  const svg = k.figureSvg({
    width: WIDTH, height: HEIGHT,
    label: "A long desk against a wall. The laptop sits left of centre with the mousepad to its right; a protein tub and the gateway breadboard stand at the back left, the gateway cabled to the laptop; a power strip lies at the right end with the node's adapter in it. The node tower, a box with the node on its front and the prism sign on top, stands at the back just right of the laptop, turned toward the chair. Numbered tape tags mark each part.",
    body: [
      room.join(""),
      deskParts.join(""),
      floorTape.join(""),
      items.sort((a, b) => depth(a.at) - depth(b.at)).map((i) => i.svg).join(""),
      `<g data-scene="seated" style="opacity:0">${scene("seated")}</g>`,
      `<g data-scene="empty">${scene("empty")}</g>`,
    ],
  });
  const live = `
{
  const stage = document.querySelector('[data-fig="desk"]');
  const seated = stage.querySelector('[data-scene="seated"]');
  const empty = stage.querySelector('[data-scene="empty"]');
  const signs = stage.querySelectorAll("[data-when]");
  const readout = stage.closest(".iso-figure").querySelector("[data-readout]");
  const TEXT = ${JSON.stringify(TEXT)};
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  let state = "empty", timer = 0, visible = false, touring = !still.matches;
  for (const g of [seated, empty]) g.style.transition = still.matches ? "none" : "opacity 0.9s ease";
  function show(next) {
    state = next;
    seated.style.opacity = next === "seated" ? "1" : "0";
    empty.style.opacity = next === "empty" ? "1" : "0";
    signs.forEach((s) => { s.style.opacity = s.dataset.when === next ? "1" : "0"; s.style.transition = still.matches ? "none" : "opacity 0.6s ease 0.5s"; });
    readout.textContent = TEXT[next];
    stage.setAttribute("aria-pressed", next === "seated" ? "true" : "false");
  }
  function tour() { clearTimeout(timer); if (touring && visible) timer = setTimeout(() => { show(state === "seated" ? "empty" : "seated"); tour(); }, 4200); }
  function toggle() { touring = false; clearTimeout(timer); show(state === "seated" ? "empty" : "seated"); timer = setTimeout(() => { touring = !still.matches; tour(); }, 9000); }
  stage.addEventListener("click", toggle);
  stage.addEventListener("keydown", (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); toggle(); } });
  new IntersectionObserver((entries) => { visible = entries[entries.length - 1].isIntersecting; if (visible) tour(); else clearTimeout(timer); }, { rootMargin: "80px 0px" }).observe(stage);
  if (location.hash === "#seated" || location.hash === "#empty") touring = false;
  show(location.hash === "#seated" ? "seated" : "empty");
}
`;
  const plate = k.plateHtml({
    fig: "Fig 1",
    title: "Your desk",
    hint: "Click: sit down / leave",
    readout: TEXT.empty,
    keys: [
      { mark: "raised", label: `1 Node tower at the mirror's old spot, turned ${(YAW / RAD).toFixed(0)}° toward your chair` },
      { mark: "raised", label: "2 Gateway at the back left, USB-C to the laptop" },
      { mark: "raised", label: "3 Power strip: the node's 5 V adapter" },
      { mark: "raised", label: "4 Laptop: runs record.py over the gateway's USB" },
      { mark: "flat", label: "5 Floor tape: where the empty chair goes" },
      { mark: "lit", label: "Radar and distance beam from the node to your chest" },
      { mark: "dotted", label: "Camera view: desk top and chair seat" },
    ],
    caption: `Desk size is estimated from your photo (${DESK.w} × ${DESK.d} cm, ${DESK_TOP} cm high); measure yours and the numbers follow. The tower stands ${(TOWER_RANGE / 100).toFixed(2)} m from your chest across the desk, beside the laptop screen rather than behind it, so nothing on the desk blocks the beam. The distance sensor reads ${(tofPerson.t / 100).toFixed(2)} m to your chest and ${(tofEmpty.t / 100).toFixed(2)} m to the empty chair's back, a ${((tofEmpty.t - tofPerson.t) / 10).toFixed(0)} cm jump (the firmware needs 15); you sit in radar gate ${gate} (${gate * 0.75}–${(gate + 1) * 0.75} m). The gateway is ${gwOff.toFixed(0)}° off the radar's axis, outside its ±60° field. The mirror leaves the desk: its metal backing reflects radar and laser.`,
    body: `<div class="iso-stage" data-fig="desk" tabindex="0" role="button" aria-pressed="false" aria-label="Your desk: press to sit down or leave">${svg}</div>`,
  });
  return { plate, live, numbers: { tofPerson: tofPerson.t, tofEmpty: tofEmpty.t, radar: radarPerson.t, gate, gwOff } };
}

// ================================================================ page

const f1 = figDesk();
const f2 = figTower();
const f3 = figSign(theme);
const extraCss = `<style>
.tape-fill{fill:var(--anatomy-tape);stroke:var(--anatomy-mid);stroke-width:var(--anatomy-weight)}
.sign-face{stroke:none;fill-opacity:.78}
.sign-face[data-c="green"]{fill:#3fae6a}.sign-face[data-c="pink"]{fill:#e0709f}.sign-face[data-c="yellow"]{fill:#e3b93c}
.iso{--anatomy-tape:#5b5237}
.iso[data-theme="light"]{--anatomy-tape:#efe3b8}
.iso-figure+.iso-figure{margin-top:56px}
</style>`;
const file = theme === "light" ? "desk-setup-light.html" : "desk-setup.html";
const kitSource = readFileSync(join(HERE, "kit", "iso-kit.mjs"), "utf8").replace(/^export /gm, "");
writeFileSync(join(HERE, file), k.pageHtml({ title: "Ghost-Desk: where the node stands", theme, body: extraCss + f1.plate + f2.plate + f3.plate, script: kitSource + f1.live + f2.live + f3.live }));
// --embed <dir>: also write one compact page per figure (desk, tower, sign) for the info site to show in an
// iframe, in the site's own paper-and-toner palette with no page margins. Built from the light theme.
const embedAt = process.argv.indexOf("--embed");
if (embedAt > 0 && theme === "light") {
  const dir = process.argv[embedAt + 1];
  // The plate, corner labels, legend and edges copy the site's own figure rules (site/app/globals.css, "the
  // figures draw in the page's own toner"), so an embedded figure is indistinguishable from a native one: same
  // 2px toner box, Sarabun labels, padding and edge weight. The figure's own outer margin is removed, so its top
  // lines up with the text beside it and the frame measures its full height.
  const siteCss = `<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700&display=swap">
<style>
html{color-scheme:light;background:#f8f9fb}
body.iso{background:#f8f9fb;margin:0;font-family:"Sarabun","Leelawadee UI",Tahoma,sans-serif}
.iso-page{width:100%;margin:0}
.iso .iso-figure{margin:0}
.iso[data-theme="light"]{--anatomy-page:#f8f9fb;--anatomy-card:#f8f9fb;--anatomy-paper:#f8f9fb;--anatomy-face:#ffffff;
--anatomy-top:#fdfdfe;--anatomy-lit-top:#ffffff;--anatomy-lit-shade:#eceef2;--anatomy-hi:#1b1c1e;--anatomy-mid:#5d6168;
--anatomy-lo:#8f949c;--anatomy-faint:#c3c8cf;--anatomy-lit:#000000;--anatomy-text:#1b1c1e;--anatomy-muted:#474a4f;
--anatomy-shade-0:#d7dbe2;--anatomy-shade-1:#e1e4ea;--anatomy-shade-2:#e9ecf0;--anatomy-shade-3:#f1f3f6;--anatomy-weight:1px}
.iso .iso-plate{border:2px solid #1b1c1e;border-radius:0;box-shadow:none;background:#f8f9fb;padding:46px 14px 52px;container-type:inline-size}
.iso .iso-plate-corner{font-family:"Sarabun","Leelawadee UI",Tahoma,sans-serif;font-size:12.5px;letter-spacing:.02em;text-transform:none}
.iso .iso-plate-corner[data-corner="fig"],.iso .iso-plate-corner[data-corner="readout"]{font-weight:700;color:#1b1c1e}
@container (max-width:560px){.iso .iso-plate-corner[data-corner="hint"]{display:none}}
.iso .iso-legend{font-family:"Sarabun","Leelawadee UI",Tahoma,sans-serif;font-size:14px}
.iso .iso-svg .iso-edge{stroke-width:1.4px}
</style>`;
  for (const [name, fig, title] of [["desk", f1, "Your desk"], ["tower", f2, "The node tower"], ["sign", f3, "The sign up close"]]) {
    writeFileSync(join(dir, `${name}.htm`), k.pageHtml({ title: `Ghost-Desk: ${title}`, theme, body: extraCss + siteCss + fig.plate, script: kitSource + fig.live }));
  }
  console.log(`wrote desk.htm, tower.htm, sign.htm to ${dir}`);
}
const n = f1.numbers;
console.log(`wrote ${file} · turn ${(YAW / RAD).toFixed(1)}° · tower to chest ${TOWER_RANGE.toFixed(1)} cm · ToF person ${n.tofPerson.toFixed(1)} cm, empty ${n.tofEmpty.toFixed(1)} cm · radar ${n.radar.toFixed(1)} cm gate ${n.gate} · gateway ${n.gwOff.toFixed(0)}° off axis`);
