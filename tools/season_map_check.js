// Tries the steps of site/js/season-map.js on the 180 worked examples of Vraki Atlas (content/seasons/examples.json).
//   node tools/season_map_check.js
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { steps } = require('../site/js/season-map.js');
const read = (name) => JSON.parse(readFileSync(join(__dirname, '..', 'content', 'seasons', name), 'utf8'));
const S = steps(read('seasons.json')), all = read('examples.json').look;
const bad = all.filter(([day, from, to, part]) => {
  const got = S.look(day);
  return got.from !== from || got.to !== to || Math.abs(got.part - part) > 1e-3;
});
if (!all.length || bad.length) {
  console.error(`${bad.length} of ${all.length} days are wrong: ${JSON.stringify(bad.slice(0, 5))}`);
  process.exit(1);
}
console.log(`season map: ${all.length} days as in Vraki Atlas`);
