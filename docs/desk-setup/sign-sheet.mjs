// A4 drawing sheet of Fig 3 (the prism sign up close), printed with the anatomy kit's print script:
//   node <anatomy>/scripts/print.mjs docs/desk-setup/sign-sheet.mjs --format drawing --png
// Build the light page first: node docs/desk-setup/build.mjs --light
const fig = '[data-fig="sign"]';
const piece = (...ids) => ids.map((id) => `${fig} [data-piece="${id}"]`).join(", ");
const toggle = [["key", " ", fig], ["wait", 600]]; // Space on the focused figure (a click can land off-screen)

export default {
  page: "desk-setup-light.html",
  out: "sign",
  layers: `${fig} > svg`,
  rasterSelector: fig,
  reduced: true,
  views: {
    rest: {},
    apart: { actions: toggle, reset: toggle },
  },

  name: "Prism sign",
  title: "Prism sign: what holds what",
  number: "GD-03",
  tagline: "A printed-card prism on an upright servo",
  question: "What holds the prism up, and what holds the servo?",
  lead: "The servo stands upright on the box top, held by a square of double-sided foam tape and a bead of glue. Its round horn is pressed onto the splined shaft. The prism is a tube of printed card, cut out of the A4 net in docs/desk-setup/prism-net/prism-net-a4.pdf and folded; its doubled bottom cap is glued onto the horn. No foam board and no screws.",
  quote: "Prism → horn → shaft → servo → tape → box top",
  numbers: [
    ["70", "mm", "prism side"],
    ["40.4", "mm", "corner swing radius"],
    ["120", "°", "turn between faces"],
    ["18", "°", "stop past FREE"],
  ],
  spec: [
    ["Prism", "printed colour card, 3 faces 70 × 100 mm, open top"],
    ["Bottom cap", "two 70 mm card triangles glued together"],
    ["Servo", "TD-7120MG, 0–270°, standard size, shaft up"],
    ["Fixing", "double-sided foam tape + a bead of glue; horn glued to the cap"],
    ["Stop", "toothpick pin in a corner, skewer post 50 mm from the shaft"],
    ["Faces", "0° IN USE · 120° AWAY · 240° FREE"],
    ["Net", "docs/desk-setup/prism-net/prism-net-a4.pdf"],
  ],
  why: {
    title: "Why stand it upright?",
    text: "With the shaft upright, gravity pulls along the shaft, not around it, so the prism cannot turn by itself and needs no careful balancing. The servo just stands on the box top: no side plate, no hole to cut, no screws.",
  },

  parts: [
    { id: "prism", name: "Prism", say: "Printed card tube, open at the top; the doubled bottom cap is glued onto the horn.", select: piece("prism") },
    { id: "horn", name: "Round horn", say: "Glued under the bottom cap; presses onto the shaft, centre screw through the open top.", select: piece("horn") },
    { id: "servo", name: "Servo TD-7120MG", say: "Turns the horn to 0°, 120° and 240° for the three faces.", select: piece("servo", "ears") },
    { id: "tape", name: "Foam tape", say: "A square of double-sided foam tape under the servo, plus a bead of glue around its foot.", select: piece("tape") },
    { id: "pin", name: "Stop pin", say: "A toothpick glued into one corner, 10 mm up; it turns with the prism.", select: piece("pin") },
    { id: "post", name: "Stop post", say: "A 90 mm piece of skewer pushed into the box top and glued; the pin meets it past FREE.", select: piece("post") },
    { id: "lead", name: "Servo lead", say: "Three wires to a 3-pin plug for the node's servo header.", select: piece("lead") },
    { id: "box", select: piece("box") },
  ],

  main: { view: "apart", hide: ["box"] },
  inset: { label: "Assembled", view: "rest", hide: ["box"] },
  steps: [
    { view: "apart", title: "Fold the prism", text: "Cut the net out with scissors, fold on the lines, glue the side tab, then glue the two bottom triangles together and on.", focus: ["prism"] },
    { view: "apart", title: "Glue horn to cap", text: "Centre the round horn on the cap's printed centre mark and glue it on.", focus: ["horn", "prism"] },
    { view: "apart", title: "Stand the servo", text: "A square of foam tape on the box-top centre, the servo on it with the shaft up, a bead of glue around its foot.", focus: ["servo", "tape"] },
    { view: "rest", title: "Press horn on shaft", text: "Type 0 on the node, press the prism's horn onto the shaft with IN USE toward the room, then tighten the centre screw through the open top.", focus: ["horn", "servo"] },
    { view: "rest", title: "Pin meets post", text: "Toothpick in a corner, skewer post 18° past where the pin stops at FREE: the sign cannot turn too far.", focus: ["pin", "post"] },
  ],
  details: [
    { view: "apart", title: "Horn and cap", text: "The horn is glued under the doubled cap; its centre screw locks it on the shaft.", around: ["horn"], focus: ["horn"] },
    { view: "apart", title: "Servo on tape", text: "Foam tape and glue hold the servo upright: no screws.", around: ["servo", "tape"], focus: ["tape"] },
    { view: "rest", title: "The stop", text: "The toothpick pin meets the skewer post just past FREE.", around: ["pin", "post"], focus: ["pin", "post"] },
  ],
};
