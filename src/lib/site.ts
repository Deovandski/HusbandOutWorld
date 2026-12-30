/* The website's own facts for the page around the content. They come from content/site.json, which tools/build.py
   reads too. */
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import cfg from "../../content/site.json" with { type: "json" };

export const CFG = cfg;
const ROOT = process.cwd();

const versions = new Map<string, string>();
/** /css/site.css -> /css/site.css?v=<content hash>, so a browser never pairs a new page with an old cached stylesheet. */
export function asset(url: string): string {
  let v = versions.get(url);
  if (v === undefined) {
    const file = join(ROOT, "site", url);
    v = existsSync(file) ? createHash("sha1").update(readFileSync(file)).digest("hex").slice(0, 10) : "";
    versions.set(url, v);
  }
  return v ? `${url}?v=${v}` : url;
}

/** Sort key for A-to-Z lists: ignores case, accents and punctuation. alpha_key() in tools/build.py is the same: change both. */
const alphaKey = (s: string) => s.normalize("NFKD").toLowerCase().replace(/[^a-z0-9 ]/g, "").trim();

export interface NavItem { label: string; href: string; /** Asks before it switches to Behind The Scenes (site/js/app.js). */ asksBts?: boolean }

/** The header's main menu: Home, then A to Z, then The Writers' Room, set apart because it asks first. */
export const NAV: NavItem[] = [
  { label: "Home", href: "/" },
  ...[
    { label: "Blog", href: "/blog/" },
    { label: "Gallery", href: "/gallery/" },
    { label: "Glossary", href: "/glossary/" },
    { label: "Interactive World Map", href: "/lore/map/" },
    { label: "Novel", href: "/novel/" },
    { label: "Playground", href: "/playground/" },
    { label: "Tech Specs", href: "/tech-specs/" },
    { label: CFG.calendar.title, href: CFG.calendar.url },
    { label: "Webcomic", href: "/webcomic/" },
    { label: "World Lore", href: "/lore/" }
  ].sort((a, b) => (alphaKey(a.label) < alphaKey(b.label) ? -1 : 1)),
  { label: "The Writers' Room", href: "/writers-room/", asksBts: true }
];

/** The Language choices, each written in its own language: the languages of content/site.json that have a folder. */
export const LANGUAGES = [
  { code: "en", htmlLang: "en", name: "English" },
  ...CFG.languages
    .map(({ code }) => ({ code, file: join(ROOT, "content", "i18n", code, "meta.json") }))
    .filter(({ file }) => existsSync(file))
    .map(({ code, file }) => {
      const meta = JSON.parse(readFileSync(file, "utf8")) as { name?: string; html_lang?: string };
      return { code, htmlLang: meta.html_lang ?? code, name: meta.name ?? code };
    })
];
