import { stripVTControlCharacters } from 'node:util';

const pathPattern =
  /(?:^|[^\w./-])((?:[\w@.+-]+\/){0,32}(?:[\w.+-]+\.(?:[cm]?[jt]sx?|pyi?|rb|rs|go|java|kt|kts|gradle|xml|sh|cs|cpp|cc|c|h|hpp|m|swift|exs?|scala|php|vue|svelte|dart|css|scss|jsonc?|ya?ml|toml|cfg|ini|txt|lock|mdx?|rst|sql|proto|tf|ipynb|html|pl|lua|zig|hs|r|jl|clj|tsv|csv|cmake|lean|bash|ps1|resx|jsonl|graphql|hxx|cxx|props|csproj|sln|mod|sum|fs|fsx|query|bzl|nix|v|sv|asm|pm|rake|erb)|Makefile|Dockerfile|Gemfile|Jenkinsfile|\.gitignore))(?=$|[^\w./-])/gi;
const extensionless =
  /(?:\bFile ["']|(?:^|\s)(?:bash|sh|python3?|ruby|node|\.\/)\s*)((?:[\w.-]+\/)+[\w-]+)(?=["'\s]|$)/;
const failed =
  /\b(?:fail(?:ed|ure|ures)?|error|fatal|exception|assertionerror|panic|traceback|mismatch|invalid|not found|cannot|unexpected)\b/i;
const formatter =
  /(?:would (?:re)?format|reformatted|incorrectly sorted|needs formatting|\[warn\]|needs to be formatted|formatting issues|diff in )/i;
const diff = /^(?:\+\+\+ |--- |diff --git )/;
const trace = /(?:\bFile ["']|, line \d+|:\d+: in |\bat .*:\d+:\d+\)?$)/;
const coordinate = /[.:]\d+(?::\d+)?\b|\(\d+,\d+\)|##\[error\]file=/;
const tooling =
  /(?:site-packages|node_modules|dist-packages|\.venv|\.cargo\/registry|vendor\/|hostedtoolcache|\.gradle\/caches)/;
const noise =
  /(?:^\s*(?:Downloading|Installing|Collecting|Requirement already|Resolving|Cached|Successfully installed|Post job cleanup)|##\[(?:group|endgroup|debug)\]|\b(?:PASSED|SKIPPED)\b)/i;

function clean(raw) {
  return stripVTControlCharacters(raw)
    .split(/\r?\n/)
    .map((line) =>
      line
        .replace(/^\ufeff?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z /, '')
        .replace(/\/(?:home|Users)\/runner\/work\/([^/\s]+)\/\1\//g, '')
        .replace(
          /(?:file:\/{3})?[A-Za-z]:[\\/]a[\\/]([^\\/\s]+)[\\/]\1[\\/]/g,
          '',
        )
        .replace(/\/tmp\/build-via-sdist-[\w-]+\/[\w.-]+\//g, '')
        .replace(/\/github\/workspace\//g, '')
        .trimEnd(),
    );
}

function signals(line) {
  return [failed, formatter, diff, trace, coordinate, noise].map((re) =>
    Number(re.test(line)),
  );
}

export function inspect(raw) {
  const lines = clean(raw);
  if (!lines.at(-1)) lines.pop();
  const flags = lines.map(signals);
  const files = new Map();
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const scanned = line
      .slice(0, 2048)
      .replace(/\\/g, '/')
      .replace(/\/(?:site|dist)-packages\//g, ' ')
      .replace(/CMakeFiles\/[\w.-]+\.dir\/?/g, ' ')
      .replace(/\.o\b/g, '')
      .replace(/(?:^|[^\s]+\/)\.github\/workflows\//g, ' .github/workflows/');
    const matches = [...scanned.matchAll(pathPattern)];
    const executable = extensionless.exec(scanned);
    if (executable) matches.push(executable);
    for (const match of matches) {
      let name = match[1].replace(/^\.\//, '');
      if (flags[i][2]) name = name.replace(/^[ab]\//, '');
      if (/^(?:node|angular|react|vue|next)\.js$/i.test(name)) continue;
      if (name.startsWith('../') || name.length > 256) continue;
      if (!files.has(name)) files.set(name, []);
      const occurrences = files.get(name);
      if (occurrences.at(-1) !== i) occurrences.push(i);
    }
  }
  // Some tools run in a subdirectory and print paths relative to it.
  // Match a suffix only if a unique longer checkout path occurs in the log.
  const aliases = new Map();
  for (const name of files.keys()) {
    for (let i = name.indexOf('/'); i >= 0; i = name.indexOf('/', i + 1)) {
      const suffix = name.slice(i + 1);
      if (!files.has(suffix) || !suffix.includes('/')) continue;
      aliases.set(suffix, aliases.has(suffix) ? null : name);
    }
  }
  const candidates = new Map();
  for (const [name, ids] of files) {
    let priority = -Infinity,
      best = -1;
    for (const i of ids) {
      const [failure, format, patch, frame, location, noisy] = flags[i];
      const nearby =
        flags[i - 1]?.[0] || flags[i + 1]?.[0] || flags[i + 2]?.[0] || 0;
      const weight =
        5 * failure +
        10 * format +
        10 * patch +
        5 * frame +
        6 * location -
        10 * noisy +
        3 * nearby;
      // Break ties in favor of the last occurrence.
      if (weight >= priority) {
        priority = weight;
        best = i;
      }
    }
    const distance = lines.length - ids.at(-1);
    const line = lines[best];
    const score =
      priority +
      Math.min(Math.log2(ids.length), 3) -
      Math.log2(distance + 1) * 0.45 -
      15 * Number(tooling.test(name)) +
      Number(name.includes('/')) +
      8 * Number(/^(?:\+\+\+ b|--- a)\//.test(line)) +
      12 *
        Number(
          /\b(?:would reformat|reformatted|incorrectly sorted)\b/i.test(line),
        ) -
      4 * Number(/\/(?:site|dist)-packages\//.test(line));
    candidates.set(name, { best, score });
  }
  for (const [suffix, full] of aliases) {
    if (!full) continue;
    const c = candidates.get(full);
    const short = candidates.get(suffix);
    c.score = Math.max(c.score, short.score + 2);
    c.alias = short.best;
    short.score -= 2;
  }
  return { lines, flags, candidates: [...candidates.values()] };
}
