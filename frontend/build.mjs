// Bundles the panel into one ES module inside the integration, where Home Assistant serves it from.
//   node build.mjs                 build into the integration
//   node build.mjs --watch         rebuild on every change
//   node build.mjs --outfile PATH  build elsewhere, for script/lint-check to compare with the committed bundle
import path from "node:path";

import * as esbuild from "esbuild";

const here = import.meta.dirname;
const outfileIndex = process.argv.indexOf("--outfile");

const options = {
  entryPoints: [path.join(here, "src/wardrobe-panel.ts")],
  outfile:
    outfileIndex === -1
      ? path.join(here, "../custom_components/wardrobe/frontend/wardrobe-panel.js")
      : path.resolve(process.argv[outfileIndex + 1]),
  bundle: true,
  format: "esm",
  target: "es2022",
  minify: true,
  legalComments: "eof",
  logLevel: outfileIndex === -1 ? "info" : "warning",
};

if (process.argv.includes("--watch")) {
  const context = await esbuild.context(options);
  await context.watch();
} else {
  await esbuild.build(options);
}
