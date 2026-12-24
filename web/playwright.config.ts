import { defineConfig } from "@playwright/test";
import { mkdtempSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { join, resolve } from "node:path";

// A real `memex serve` on the offline scripted provider (e2e/provider), in a
// throwaway home and working directory, serving the built bundle (dist/).
const PORT = Number(process.env.MEMEX_E2E_PORT ?? 8765);
export const TOKEN = "e2e-token";
const scratch = process.env.MEMEX_E2E_DIR ?? mkdtempSync(join(tmpdir(), "memex-web-e2e-"));
process.env.MEMEX_E2E_DIR = scratch; // the workers re-read this config: the same directory
const work = join(scratch, "work");
const repo = resolve(import.meta.dirname, "..");
// The server gets its own HOME, so the skills, agents and settings of whoever runs
// the tests (~/.claude, ~/.agents) stay out of it; uv keeps its real cache and Pythons.
const userHome = join(scratch, "user");
const uvDirs = {
  UV_CACHE_DIR: process.env.UV_CACHE_DIR ?? join(homedir(), ".cache", "uv"),
  UV_PYTHON_INSTALL_DIR:
    process.env.UV_PYTHON_INSTALL_DIR ?? join(homedir(), ".local", "share", "uv", "python"),
};

export default defineConfig({
  testDir: "e2e",
  timeout: 60_000,
  expect: { timeout: 15_000 },
  workers: 1,
  reporter: [["list"]],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    viewport: { width: 1280, height: 800 },
    trace: "retain-on-failure",
  },
  webServer: {
    command:
      `mkdir -p ${work} ${join(scratch, "home")} ${userHome} && cd ${work} && ` +
      `uv run --project ${repo} --all-extras --with-editable ${join(repo, "web/e2e/provider")} ` +
      `memex serve --port ${PORT} --web ${join(repo, "web/dist")}`,
    url: `http://127.0.0.1:${PORT}/`,
    timeout: 180_000,
    reuseExistingServer: false,
    stdout: "ignore",
    env: {
      ...uvDirs,
      HOME: userHome,
      MEMEX_HOME: join(scratch, "home"),
      MEMEX_STORE: `sqlite:///${join(scratch, "store.db")}`,
      MEMEX_MODEL: "claude-sonnet-4-5",
      MEMEX_PROVIDER: "web_e2e",
      MEMEX_SERVER_TOKEN: TOKEN,
      MEMEX_WEB_E2E_DIR: work,
    },
  },
});
