import { chunkText } from "./speak.js";

test("chunkText keeps short text whole and splits long text at sentence ends", () => {
  expect(chunkText("చిన్న వాక్యం.")).toEqual(["చిన్న వాక్యం."]);
  const long = Array.from({ length: 12 }, (_, i) => `ఇది ${i} వ వాక్యం, చాలా పొడవైన మాటలు ఉన్నాయి ఇందులో.`).join("\n");
  const parts = chunkText(long, 200);
  expect(parts.length).toBeGreaterThan(1);
  expect(parts.every((p) => p.length <= 260)).toBe(true);
  expect(parts.join(" ").replace(/\s+/g, "")).toBe(long.replace(/\s+/g, ""));
});

test("chunkText handles Telugu/Kannada full stops and never returns empty", () => {
  expect(chunkText("")).toEqual([""]);
  expect(chunkText("ఒకటి। రెండు। మూడు।", 8).length).toBe(3);
});
