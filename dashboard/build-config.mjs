// Writes config.js for a hosted build (Vercel runs this as the build command; see vercel.json).
// config.js is git-ignored, so a build from the repository has none: it comes from the project's
// environment variables instead (Vercel -> Project -> Settings -> Environment Variables):
//
//   SUPABASE_URL          https://<project>.supabase.co
//   SUPABASE_ANON_KEY     the anon (public) key, never the service_role key
//   DISCORD_INVITE_URL    optional, https://discord.gg/... (invite to the warnings channel)
//   ROOM_NAME             optional, default "Reading room"
//   DESKS                 optional, JSON, default [{"id":1,"name":"D01"},{"id":2,"name":"D02"}]
//
// Without SUPABASE_URL it leaves an existing config.js alone (your laptop), or copies config.example.js so
// the page shows its own "Set up the dashboard" steps. Node 18+, no packages.
import { existsSync, copyFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, "config.js");
const env = process.env;

if (!env.SUPABASE_URL) {
  if (!existsSync(out)) copyFileSync(join(here, "config.example.js"), out);
  console.log("build-config: no SUPABASE_URL set, config.js left as it is");
  process.exit(0);
}
if (!env.SUPABASE_ANON_KEY) {
  console.error("build-config: SUPABASE_URL is set but SUPABASE_ANON_KEY is not");
  process.exit(1);
}

let desks = [
  { id: 1, name: "D01" },
  { id: 2, name: "D02" },
];
if (env.DESKS) {
  try {
    desks = JSON.parse(env.DESKS);
  } catch {
    console.error(`build-config: DESKS is not valid JSON: ${env.DESKS}`);
    process.exit(1);
  }
}

const config = {
  supabaseUrl: env.SUPABASE_URL.trim(),
  supabaseAnonKey: env.SUPABASE_ANON_KEY.trim(),
  discordInviteUrl: (env.DISCORD_INVITE_URL || "").trim(),
  room: env.ROOM_NAME || "Reading room",
  desks,
  co2Warn: 1000,
};
writeFileSync(out, `// Written by build-config.mjs from the host's environment variables.\nwindow.GHOST_DESK = ${JSON.stringify(config, null, 2)};\n`);
console.log(`build-config: config.js written for ${config.supabaseUrl}, ${desks.length} desks`);
