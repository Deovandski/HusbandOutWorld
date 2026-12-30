/* What tools/build.py hands over to Astro, in .pages/ (made again at every build, never committed).
   Python reads the author's documents and spreadsheets; Astro draws the pages (what a page shows is in views.ts).
   write_handover() in tools/build.py writes both files: a new field goes there and here. */
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { View } from "./views";

export interface PageLink { url: string; title: string }

export interface PageData {
  url: string;
  title: string;
  /** "Light Novel", "World Lore", "Home"… */
  section: string;
  desc: string;
  /** The page's own content: what it shows, for one of src/views/, or finished HTML. */
  content: View;
  toc: { anchor: string; title: string; layer: "public" | "bts"; kind: string }[];
  prev: PageLink | null;
  next: PageLink | null;
  /** The files in the repository that the page is built from. */
  sources: { path: string; href: string }[];
  /** On <html>, for a page with a layout of its own (the webcomic reader). */
  layout: string;
  bodyClass: string;
  css: string[];
  js: string[];
  /** schema.org data, already JSON. */
  jsonld: string;
  /** In the sitemap, llms.txt and the Markdown copies: not the 404 page or /debug/. */
  listed: boolean;
  noindex: boolean;
}

export interface SiteData {
  /** The path the site is served under, "" on its own domain. */
  base: string;
  baseUrl: string;
  linkPreview: { src: string; width: number; height: number } | null;
  /** The line about supporting the series, finished HTML: the pages that Python draws have it too. */
  supportNoteHtml: string;
  /** The Time Keeper and the Bahyum-meter, finished HTML: other websites take the same markup from /data/. */
  timeKeeper: string;
  castleMood: string;
}

function read<T>(name: string): T {
  const file = join(process.cwd(), ".pages", name);
  if (!existsSync(file)) throw new Error(`${name} isn't there. Run "python tools/build.py --no-images" first: it reads the documents.`);
  return JSON.parse(readFileSync(file, "utf8")) as T;
}

export const SITE = read<SiteData>("site.json");
export const PAGES = read<PageData[]>("pages.json");
