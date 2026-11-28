import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { REPO_ROOT } from "../src/paths.js";

type Entry = { api: string; contest: string; recorded: boolean };

describe("ca-sos-results --list (California results recorder's contest map)", () => {
  const list = JSON.parse(execFileSync("node", ["tools/research/ca-sos-results.mjs", "--list"], { cwd: REPO_ROOT, encoding: "utf8" })) as Entry[];

  it("maps every U.S. House district, plus the statewide offices, BOE and the two Assembly seats", () => {
    const house = list.filter((e) => e.api.startsWith("us-rep/district/"));
    expect(house).toHaveLength(52);
    for (let n = 1; n <= 52; n++) expect(house).toContainEqual(expect.objectContaining({ api: `us-rep/district/${n}`, contest: `2026-ca-general/us-house-ca-${n}` }));
    expect(list.map((e) => e.contest)).toEqual(expect.arrayContaining(["2026-ca-general/governor", "2026-ca-general/board-of-equalization-4", "2026-ca-general/state-assembly-19"]));
    expect(new Set(list.map((e) => e.contest)).size).toBe(list.length);
  });

  it("marks a contest recorded only when its contest record exists (others are skipped, not fetched)", () => {
    for (const e of list) expect(e.recorded).toBe(fs.existsSync(path.join(REPO_ROOT, "data", "contests", `${e.contest}.json`)));
    expect(list.find((e) => e.api === "us-rep/district/11")?.recorded).toBe(true);
  });
});
