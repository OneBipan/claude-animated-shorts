// usage: node scripts/ci-render.mjs <out.mp4> [scale] [from] [to]
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import path from "node:path";
import os from "node:os";
const [out, scale = "1", from, to] = process.argv.slice(2);
const chromiumOptions = { gl: process.env.GL || "swangle" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id: "BridgeShort", chromiumOptions, timeoutInMilliseconds: 600000 });
const t0 = Date.now(); let last = -1;
await renderMedia({ composition, serveUrl, codec: "h264", crf: 18, outputLocation: out, scale: Number(scale), chromiumOptions,
  concurrency: Number(process.env.CONC || os.cpus().length), timeoutInMilliseconds: 1800000,
  frameRange: from !== undefined ? [Number(from), Number(to)] : undefined,
  onProgress: ({ renderedFrames }) => { const s = Math.floor((Date.now() - t0) / 30000); if (s !== last) { last = s; console.log("frames", renderedFrames, ((Date.now() - t0) / 1000).toFixed(0) + "s"); } } });
console.log("render done", ((Date.now() - t0) / 1000).toFixed(0) + "s");
