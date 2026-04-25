import * as esbuild from "esbuild"

async function main() {
  await esbuild.build({
    entryPoints: ["src/index.tsx"],
    outfile: "playground/mafs.browser.js",
    platform: "browser",
    bundle: true,
    sourcemap: true,
    format: "esm",
    external: ["react", "react-dom"],
    target: ["es2020"],
    logLevel: "info",
  })
}

main().catch((e) => {
  console.error(e)
  process.exit(1)
})


