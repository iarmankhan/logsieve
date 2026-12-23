export function render(lines, keep) {
  const output = [];
  let pos = 0;
  for (const i of keep) {
    if (i > pos) output.push(`[… ${i - pos} lines omitted …]`);
    output.push(lines[i]);
    pos = i + 1;
  }
  if (pos < lines.length) output.push(`[… ${lines.length - pos} lines omitted …]`);
  return output.length ? output.join('\n') + '\n' : '';
}
