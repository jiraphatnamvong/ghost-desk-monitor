// Copy this file to config.js (same folder) and fill it in. config.js is in .gitignore.
// The anon key is meant to be public: the database's row-level security (cloud/schema.sql) lets it
// read rows and flip the demo switch, nothing else. Never put the service_role key here.
window.GHOST_DESK = {
  // Supabase: Project Settings -> API
  supabaseUrl: "https://your-project.supabase.co",
  supabaseAnonKey: "your-anon-key",

  // Discord server invite link to the warnings channel, e.g. https://discord.gg/AbCdEfG
  // (right-click the channel -> Invite People -> Edit invite link: expire after "Never", then Copy).
  // Leave it "" to hide the "Join the Discord channel" button and the second QR code on the desk cards.
  discordInviteUrl: "",

  room: "Reading room",
  // One entry per desk node; id = NODE_ID in firmware/node/config.h
  desks: [
    { id: 1, name: "D01" },
    { id: 2, name: "D02" },
  ],

  // CO2 above this is shown as "air the room" (ppm). 1000 is a common indoor guideline.
  co2Warn: 1000,
};
