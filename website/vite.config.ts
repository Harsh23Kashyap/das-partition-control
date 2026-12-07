import { defineConfig, type Plugin } from "vite";
import { readFileSync } from "node:fs";

interface Claim { id: string; text: string; label: string }

// Claim sentences are written into the static HTML at build time from claims.json, so the text needs no data request
// and the site gate scans every number in it. build/check_projection.py compares each one back.
function claimText(): Plugin {
  const claims = (JSON.parse(readFileSync(new URL("../claims.json", import.meta.url), "utf8")) as { claims: Claim[] }).claims;
  const byId = new Map(claims.map((c) => [c.id, c]));
  const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  return {
    name: "claim-text",
    transformIndexHtml(html) {
      return html.replace(/<p class="claim" data-claim="(C\d+)"><\/p>/g, (_m, id: string) => {
        const c = byId.get(id);
        if (!c) throw new Error(`unknown claim ${id}`);
        return `<p class="claim" data-claim="${id}"><span class="ctext">${esc(c.text)}</span> <span class="cid">${id}, ${esc(c.label)}</span></p>`;
      });
    },
  };
}

// SITE_BASE is the path the host serves the site under; Codex sets it at deploy time.
export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [claimText()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
