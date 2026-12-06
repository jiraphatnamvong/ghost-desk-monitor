// Fig 3: the prism sign up close, in millimetres. The servo stands upright on the box top on a square of foam tape;
// its round horn is pressed on the splined shaft; a printed-card prism, open at the top, sits on the horn (glued under
// its doubled bottom cap) and turns about the upright shaft like a lighthouse. A click slides it apart up the shaft:
// the prism off the horn, the horn off the shaft, the servo off its tape, so every joint shows.
//
// x runs toward the box's right end, y toward the room, z up from the box top; the shaft is the z axis. Servo sizes are
// a standard-size servo's (body 40 x 20 x 38 mm, ears 54 mm tip to tip, shaft 10 mm from one end); measure your
// TD-7120MG and change SERVO if it differs.
import * as k from "./kit/iso-kit.mjs";
import * as G from "./kit/lathe.mjs";

const RAD = Math.PI / 180;
const SIDE = 70, R_IN = SIDE / (2 * Math.sqrt(3)), R_OUT = SIDE / Math.sqrt(3);
const TAPE = 1.5; // double-sided foam tape under the servo
const SERVO = { x0: -10, x1: 30, w: 20, z0: TAPE, z1: TAPE + 38, earZ: TAPE + 26.5, earT: 2.5, earX0: -17, earX1: 37 };
const HORN = { z: SERVO.z1 + 6.2, disc: 2.5, r: 11.5, hub: 4.5, holeR: 8 }; // z: underside of the disc
const CAP = { z: HORN.z + HORN.disc, t: 0.8 }; // two card triangles glued together
const PRISM = { z0: CAP.z + CAP.t, h: 100 };
const PIN = { at: 30, z: PRISM.z0 + 10, len: 15 }; // a toothpick out of the corner between FREE and IN USE
const POST = { r: 50, at: 48, h: 70 }; // a skewer piece standing in the box top, 18° past the pin at FREE
export const MOVE = { prism: 55, horn: 30, servo: 12 };

export function figSign(theme) {
  const WIDTH = 640, HEIGHT = 560;
  const P = k.fitProjection(
    [[-80, -62, -24], [80, -62, -24], [-80, 62, -24], [80, 62, -24], [-42, -42, PRISM.z0 + PRISM.h + MOVE.prism], [42, 42, PRISM.z0 + PRISM.h + MOVE.prism]],
    WIDTH, HEIGHT, { pad: 16, azimuth: 40, elevation: 24 },
  );
  const at = (p) => k.iso(p, P);
  const V = G.viewOf(P);
  const S = (paths, style) => k.solidSvg(paths, style);
  const L = (d, style) => k.lineSvg(d, style);
  const D = (points, style) => k.dotsSvg(points, style);
  const UP = [0, 0, 1];
  const box = (x0, x1, y0, y1, z0, z1, style, r = 0.6, steps = 3) => S(k.slabOf({ x: x0, y: y0, w: x1 - x0, d: y1 - y0, r }, z0, z1 - z0, P, steps), style);
  const upAt = (x, y, z) => G.frameAlong([x, y, z], UP);
  const post3 = (r, deg, z) => [r * Math.cos(deg * RAD), r * Math.sin(deg * RAD), z];
  const radial = (deg) => [Math.cos(deg * RAD), Math.sin(deg * RAD), 0];
  const line = (pts, style) => L(k.pathOf(pts.map(at)), style);
  const planeMatrix = (o, u, v) => {
    const O = at(o), U = at(G.add3(o, u)), Vv = at(G.add3(o, v));
    const f = (n) => Math.round(n * 1000) / 1000;
    return `matrix(${f(U[0] - O[0])} ${f(U[1] - O[1])} ${f(Vv[0] - O[0])} ${f(Vv[1] - O[1])} ${f(O[0])} ${f(O[1])})`;
  };
  const part = (name, ...svg) => `<g data-piece="${name}">${svg.join("")}</g>`;

  // ---------------------------------------------------------------- a slice of the box top and the foam tape
  const plinth = { x: -80, y: -62, w: 160, d: 124, r: 3 };
  const still = [
    part("box", `<path class="iso-halo" d="${k.haloOf(plinth, -24, 24, P)}"/>`, S(k.slabOf(plinth, -24, 24, P, 4, 1), { tone: "mid", inner: L(k.sideSeam(plinth, -8, P, 4), { tone: "faint" }) }),
      // packing tape along the top, seen either side of the servo
      ...[-24, 24].map((x) => L(k.lineOnTop([x, -62], [x, 62], 0, P), { tone: "faint" }))),
    part("tape", box(-13, 33, -12, 12, 0, TAPE, { tone: "lo", crease: "none" }, 1)),
  ];

  // ---------------------------------------------------------------- the servo, its ears, label and lead
  const body = (z0, z1) => box(SERVO.x0, SERVO.x1, -SERVO.w / 2, SERVO.w / 2, z0, z1, { tone: "mid" }, 1, 3);
  const label = (() => {
    const y = SERVO.w / 2 + 0.05;
    const q = [[-6, y, SERVO.z0 + 6], [26, y, SERVO.z0 + 6], [26, y, SERVO.earZ - 4], [-6, y, SERVO.earZ - 4]];
    return `<path d="${k.pathOf(q.map(at), true)}" style="fill:var(--anatomy-top);stroke:var(--anatomy-lo);stroke-width:var(--anatomy-weight)"/>` +
      k.faceTextSvg(planeMatrix([-4, y, SERVO.earZ - 9], [1, 0, 0], [0, 0, -1]), "TD-7120MG", { size: 4.2, tone: "mid" }) +
      [0, 1].map((i) => line([[-4, y, SERVO.earZ - 14 - i * 4], [18 - i * 6, y, SERVO.earZ - 14 - i * 4]], { tone: "faint", free: true })).join("");
  })();
  const ears = box(SERVO.earX0, SERVO.earX1, -SERVO.w / 2, SERVO.w / 2, SERVO.earZ, SERVO.earZ + SERVO.earT, { tone: "mid" }, 1, 3) +
    D([[-13.5, -5], [-13.5, 5], [33.5, -5], [33.5, 5]].map(([x, y]) => at([x, y, SERVO.earZ + SERVO.earT])), { size: 0.6, tone: "lo" });
  const shaft =
    S(G.disc(0, 2, 6, upAt(0, 0, SERVO.z1), P), { tone: "mid" }) + // output boss
    S(G.disc(2, 6, 2.9, upAt(0, 0, SERVO.z1), P), { tone: "hi" }) + // splined shaft
    L(G.spokesOf(upAt(0, 0, SERVO.z1 + 6), 0, 1.2, 2.9, 12, P), { tone: "faint" }) +
    D([at([0, 0, SERVO.z1 + 6])], { size: 0.5, tone: "mid" }); // the centre-screw hole
  // the lead: three wires out of a gland at the servo's right end, down to the box top and along it to the plug
  const wireY = [-1.7, 0, 1.7];
  const gland = box(SERVO.x1, SERVO.x1 + 4, -3.5, 3.5, SERVO.z0 + 3, SERVO.z0 + 9, { tone: "lo" }, 0.8);
  const lead = wireY.map((dy, i) => line([[SERVO.x1 + 4, dy, SERVO.z0 + 6], [SERVO.x1 + 7, dy, SERVO.z0 + 6], [SERVO.x1 + 10, dy, TAPE + 1.2], [62, dy, 1.3]], { tone: ["lo", "mid", "hi"][i] })).join("");
  const plug = box(62, 76, -4.2, 4.2, 0, 7, { tone: "lo" }, 0.8) + D(wireY.map((dy) => at([76.05, dy * 1.4, 3.5])), { size: 0.55, tone: "hi" });
  const servo = part("servo", body(SERVO.z0, SERVO.earZ), gland, part("ears", ears), body(SERVO.earZ + SERVO.earT, SERVO.z1), label, shaft);
  const servoLead = part("lead", lead, plug);

  // ---------------------------------------------------------------- the horn
  const hornF = upAt(0, 0, HORN.z);
  const horn = part("horn",
    S(G.disc(-3.7, 0, HORN.hub, hornF, P), { tone: "hi", lit: true }),
    S(G.disc(0, HORN.disc, HORN.r, hornF, P), { tone: "hi", lit: true }),
    D(Array.from({ length: 6 }, (_, i) => at(G.pointOf(hornF, HORN.disc, HORN.holeR, (i * 60 + 30) * RAD))), { size: 0.45, tone: "mid" }),
    D([at([0, 0, HORN.z + HORN.disc])], { size: 0.7, tone: "lo" })); // the centre screw

  // ---------------------------------------------------------------- the prism: doubled bottom cap, card tube, open top
  const PF = G.frameOf([0, 0, 0], UP, [1, 0, 0], [0, 1, 0]);
  const tri = [30, 150, 270].map((a) => [R_OUT * Math.cos(a * RAD), R_OUT * Math.sin(a * RAD)]); // corners at FREE
  const z1 = PRISM.z0 + PRISM.h;
  const faces = [];
  const SIGN = [["IN USE", 0, "pink"], ["AWAY", 120, "yellow"], ["FREE", 240, "green"]];
  for (const [word, sAt, colour] of SIGN) {
    const N = radial(90 + 240 - sAt);
    const facing = G.dot3(N, V);
    if (facing <= 0.02) continue;
    const right = G.cross3(N, UP); // the reader's right on that face
    const c = G.add3([0, 0, PRISM.z0 + PRISM.h / 2], G.mul3(N, R_IN + 0.1));
    const pt = (u, v) => G.add3(G.add3(c, G.mul3(right, u)), [0, 0, v]);
    const half = SIDE / 2 - 3, tall = 46.5;
    faces.push(`<path class="sign-face" data-c="${colour}" d="${k.pathOf([pt(-half, tall), pt(half, tall), pt(half, -tall), pt(-half, -tall)].map(at), true)}"/>`);
    if (facing > 0.3) {
      faces.push(k.faceTextSvg(planeMatrix(pt(0, 16), right, [0, 0, -1]), word, { size: 13, tone: "hi", anchor: "middle" }));
      faces.push(k.faceTextSvg(planeMatrix(pt(0, -2), right, [0, 0, -1]), "D01", { size: 7, tone: "hi", anchor: "middle" }));
    }
  }
  const topTri = tri.map(([x, y]) => at([x, y, z1]));
  const inner = tri.map(([x, y]) => at([x * 0.96, y * 0.96, z1]));
  const prism = part("prism",
    S(G.prismOf(PF, tri, CAP.z, CAP.z + CAP.t / 2, P), { tone: "mid" }),
    S(G.prismOf(PF, tri, CAP.z + CAP.t / 2, PRISM.z0, P), { tone: "mid" }),
    S(G.prismOf(PF, tri, PRISM.z0, z1, P), { tone: "hi" }),
    `<path d="${k.pathOf(inner, true)}" style="fill:var(--anatomy-shade-0);stroke:var(--anatomy-mid);stroke-width:var(--anatomy-weight)"/>`,
    L(k.pathOf(topTri, true), { tone: "hi" }),
    ...faces);
  const pin = part("pin",
    S(G.disc(0, PIN.len + 1.5, 1.1, G.frameAlong(post3(R_OUT - 1.5, PIN.at, PIN.z), radial(PIN.at)), P), { tone: "hi", lit: true }));

  // ---------------------------------------------------------------- the stop post, glued into the box top
  const foot = post3(POST.r, POST.at, 0);
  const post = part("post",
    S(G.disc(0, 1.2, 4, G.frameAlong(foot, UP), P), { tone: "lo", crease: "none" }),
    S(G.disc(0, POST.h, 1.6, G.frameAlong(foot, UP), P), { tone: "hi", lit: true }));
  const postFront = G.dot3(foot, V) > 0;

  // ---------------------------------------------------------------- painter's order: bottom up, the post where the camera sees it
  const mover = (name, by, ...svg) => `<g data-move="${name}" data-dx="${k.axisVector(P, by)[0].toFixed(2)}" data-dy="${k.axisVector(P, by)[1].toFixed(2)}" style="transition:transform 1s cubic-bezier(.3,.7,.2,1)">${svg.join("")}</g>`;
  const body3 = [
    ...still,
    ...(postFront ? [] : [post]),
    mover("servo", [0, 0, MOVE.servo], servoLead, servo),
    mover("horn", [0, 0, MOVE.horn], horn),
    mover("prism", [0, 0, MOVE.prism], prism, pin),
    ...(postFront ? [post] : []),
  ];
  const svg = k.figureSvg({
    width: WIDTH, height: HEIGHT,
    label: "The prism sign close up: the TD-7120MG servo stands upright on a square of double-sided foam tape on the box top, shaft up. Its round horn is pressed on the splined shaft. A triangular prism of printed card, open at the top, sits on the horn, glued under its doubled bottom cap, with the green FREE face toward the viewer. A toothpick pin out of one corner of the prism meets a skewer post standing in the box top as a stop. The servo lead runs along the box top to a 3-pin plug.",
    body: body3,
  });
  const live = `
{
  const stage = document.querySelector('[data-fig="sign"]');
  const movers = stage.querySelectorAll("[data-move]");
  const readout = stage.closest(".iso-figure").querySelector("[data-readout]");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  if (still.matches) movers.forEach((g) => (g.style.transition = "none"));
  let apart = false;
  function set(next) {
    apart = next;
    movers.forEach((g) => { g.style.transform = apart ? "translate(" + g.dataset.dx + "px," + g.dataset.dy + "px)" : "translate(0px,0px)"; });
    readout.textContent = apart ? "apart · up the shaft" : "assembled · prism on horn, horn on shaft";
    stage.setAttribute("aria-pressed", apart ? "true" : "false");
  }
  stage.addEventListener("click", () => set(!apart));
  stage.addEventListener("keydown", (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); set(!apart); } });
  set(location.hash === "#sign-apart");
}
`;
  const plateHtml = k.plateHtml({
    fig: "Fig 3",
    title: "The sign up close",
    hint: "Click: slide it apart",
    readout: "assembled · prism on horn, horn on shaft",
    keys: [
      { mark: "raised", label: `Prism: printed card, three ${SIDE / 10} × ${PRISM.h / 10} cm faces, doubled bottom cap, open top` },
      { mark: "lit", label: "Horn: the servo's round horn, glued under the bottom cap, pressed on the shaft; centre screw through the open top" },
      { mark: "raised", label: "Servo TD-7120MG standing on the box top on foam tape and a bead of glue" },
      { mark: "flat", label: "Stop: a toothpick pin in a prism corner, a skewer post in the box top" },
      { mark: "dim", label: "Servo lead: three wires to a 3-pin plug, on to the node's servo header" },
    ],
    caption: `What holds what: the prism is glued to the horn, the horn is pressed onto the servo's splined shaft and locked by its centre screw, the servo stands on foam tape on the box top. The shaft stands upright, so gravity cannot turn the prism: it needs no careful balancing, only centring so it does not wobble. A long thin screwdriver reaches the centre screw through the open top. The corners swing ${R_OUT.toFixed(1)} mm from the shaft; the pin reaches ${(R_OUT + PIN.len).toFixed(0)} mm and meets the post, ${POST.r} mm out, 18° past FREE. Servo sizes are those of a standard-size servo: measure yours.`,
    body: `<div class="iso-stage" data-fig="sign" tabindex="0" role="button" aria-pressed="false" aria-label="The sign close up: press to slide it apart up the shaft or put it back">${svg}</div>`,
  });
  void theme;
  return { plate: plateHtml, live };
}
