// Read every image of a split with Tesseract (tesseract.js, English + Arabic models).
//   node baselines/ocr_tesseract.mjs data/test baselines/predictions/tesseract.text.jsonl
import fs from "node:fs";
import path from "node:path";
import { createWorker } from "tesseract.js";

const [dir, out] = process.argv.slice(2);
const rows = fs.readFileSync(path.join(dir, "metadata.jsonl"), "utf8").trim().split("\n").map((l) => JSON.parse(l));
const done = new Set(fs.existsSync(out) ? fs.readFileSync(out, "utf8").trim().split("\n").filter(Boolean).map((l) => JSON.parse(l).id) : []);
const worker = await createWorker(["eng", "ara"]);
let n = 0;
for (const r of rows) {
  if (done.has(r.id)) continue;
  const { data } = await worker.recognize(path.join(dir, r.file_name));
  fs.appendFileSync(out, JSON.stringify({ id: r.id, text: data.text }) + "\n");
  if (++n % 20 === 0) console.log(n);
}
await worker.terminate();
console.log("done", n);
