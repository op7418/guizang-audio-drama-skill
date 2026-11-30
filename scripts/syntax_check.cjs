// Parse the <script> block of every composition so syntax errors surface even
// when the HyperFrames CLI cannot be run.
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const dir = path.join(__dirname, "..", "compositions");
const files = ["../index.html", ...fs.readdirSync(dir).map((f) => path.join(dir, f))];
let bad = 0;

for (const rel of files) {
  const p = path.isAbsolute(rel) ? rel : path.join(__dirname, rel);
  const src = fs.readFileSync(p, "utf8");
  const blocks = [...src.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)];
  if (!blocks.length) {
    console.log(`${path.basename(p)}: no inline script`);
    continue;
  }
  blocks.forEach((m, i) => {
    try {
      new vm.Script(m[1], { filename: `${path.basename(p)}#${i}` });
      console.log(`${path.basename(p)}#${i}: ok (${m[1].split("\n").length} lines)`);
    } catch (e) {
      bad++;
      console.log(`${path.basename(p)}#${i}: SYNTAX ${e.message}`);
    }
  });
}
console.log(bad ? `\n${bad} file(s) failed to parse` : "\nall inline scripts parse");
process.exit(bad ? 1 : 0);
