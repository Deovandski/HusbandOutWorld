// Astro draws the website's English pages out of what tools/build.py hands over in .pages/ (see src/lib/handed-over.ts).
// tools/build.py runs it, then adds the base path, the fourteen translations and everything else, so there's no
// address or base path here.
import { defineConfig } from "astro/config";

const dev = process.argv.includes("dev");

export default defineConfig({
  outDir: "./.pages/html",
  // site/css, site/js and site/fonts are copied by tools/build.py; `npm run dev` serves them straight from the folder
  publicDir: dev ? "./site" : "./.pages/none",
  trailingSlash: "ignore",
  build: { format: "directory" },   // every page is <address>/index.html
  compressHTML: false               // the space between two words stays what the components say
});
