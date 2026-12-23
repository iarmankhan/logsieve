import { render } from './render.mjs';

const chars = 16000;
const tail = 140;

export function pack({ lines, flags, candidates }) {
  if (!lines.length) return '';
  const ranked = candidates.toSorted((a, b) => b.score - a.score);
  const kept = new Set();
  let left = chars;
  function add(i, reserve = 0) {
    if (i < 0 || i >= lines.length || kept.has(i)) return;
    // Estimate a gap marker per isolated span, refunding it when spans join.
    const cost =
      lines[i].length +
      1 +
      (1 - Number(kept.has(i - 1)) - Number(kept.has(i + 1))) * 24;
    if (cost > left - reserve) return;
    kept.add(i);
    left -= cost;
  }
  // Try the newest lines first, skipping ones that do not fit. Reserve 43% for file evidence,
  // surrounding lines, and the first and last diagnostic messages.
  for (let i = lines.length - 1; i >= Math.max(0, lines.length - tail); i--) {
    add(i, chars * 0.43);
  }
  const anchors = [];
  for (const c of ranked.slice(0, 24)) {
    anchors.push(c.best);
    if (c.alias !== undefined) anchors.push(c.alias);
  }
  const errors = [];
  for (let i = 0; i < lines.length; i++)
    if (flags[i][0] && !flags[i][5]) errors.push(i);
  anchors.push(...errors.slice(0, 8), ...errors.slice(-10));
  for (const d of [0, 1, -1, 2, -2, 3, -3, 4]) {
    for (const i of anchors) add(i + d);
  }
  for (let i = lines.length - 1; i >= Math.max(0, lines.length - 200); i--)
    add(i);
  return render(
    lines,
    [...kept].sort((a, b) => a - b),
  );
}
