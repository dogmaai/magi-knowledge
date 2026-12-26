// Dependency-free OKF frontmatter parser shared by the TypeScript workbench
// server and the Python conformance tests. Keep this file plain JavaScript so
// CI can execute it with the Node runtime already present on the runner.

function rejectUnsupportedAnchorOrAlias(s) {
  if (!s || s.startsWith('"') || s.startsWith("'")) return;
  const firstToken = s.split(/\s+/, 1)[0];
  if (firstToken.startsWith('&') || firstToken.startsWith('*')) {
    throw new Error('YAML anchors and aliases are unsupported');
  }
}

function coerceScalar(raw) {
  const s = raw.trim();
  if ((s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'"))) {
    return s.slice(1, -1);
  }
  const low = s.toLowerCase();
  if (low === 'true' || low === 'false') {
    return low === 'true';
  }
  if (low === 'null' || low === '~' || low === '') {
    return null;
  }
  if (/^-?\d+$/.test(s)) {
    return parseInt(s, 10);
  }
  if (/^-?\d+\.\d+$/.test(s)) {
    return parseFloat(s);
  }
  return s;
}

function splitTopLevel(inner) {
  const parts = [];
  let depth = 0;
  let quote = null;
  let buf = '';
  for (const ch of inner) {
    if (quote) {
      if (ch === quote) quote = null;
    } else if (ch === '"' || ch === "'") {
      quote = ch;
    } else if (ch === '{' || ch === '[') {
      depth += 1;
    } else if (ch === '}' || ch === ']') {
      depth -= 1;
    } else if (ch === ',' && depth === 0) {
      parts.push(buf);
      buf = '';
      continue;
    }
    buf += ch;
  }
  if (buf.length > 0 || parts.length > 0) {
    parts.push(buf);
  }
  return parts;
}

function parseValue(raw) {
  const s = raw.trim();
  rejectUnsupportedAnchorOrAlias(s);
  if (s.startsWith('[') && s.endsWith(']')) {
    const inner = s.slice(1, -1).trim();
    if (!inner) return [];
    return splitTopLevel(inner).map((part) => parseValue(part));
  }
  if (s.startsWith('{') && s.endsWith('}')) {
    const inner = s.slice(1, -1).trim();
    const out = {};
    if (!inner) return out;
    for (const part of splitTopLevel(inner)) {
      const idx = part.indexOf(':');
      if (idx === -1) {
        throw new Error(`malformed flow mapping entry: ${part.trim()}`);
      }
      const key = part.slice(0, idx).trim();
      const val = part.slice(idx + 1);
      out[key] = parseValue(val);
    }
    return out;
  }
  return coerceScalar(s);
}

const BLOCK_KEY_RE = /^[A-Za-z_][A-Za-z0-9_.-]*\s*:(?:\s|$)/;

function splitBlockKeyValue(content, lineno) {
  if (!BLOCK_KEY_RE.test(content)) {
    throw new Error(`malformed frontmatter line ${lineno}: ${JSON.stringify(content)}`);
  }
  const idx = content.indexOf(':');
  return [content.slice(0, idx).trim(), content.slice(idx + 1).trim()];
}

function parseNestedMappingValue(entries, index, indent, value) {
  if (value) {
    return [parseValue(value), index];
  }
  if (index < entries.length && entries[index].indent > indent) {
    return parseBlockNode(entries, index, entries[index].indent);
  }
  return [null, index];
}

function parseBlockMapping(entries, index, indent) {
  const out = {};
  while (index < entries.length) {
    const { indent: lineIndent, content, lineno } = entries[index];
    if (lineIndent < indent) break;
    if (lineIndent > indent) {
      throw new Error(`unexpected indentation at frontmatter line ${lineno}: ${JSON.stringify(content)}`);
    }
    if (content === '-' || content.startsWith('- ')) {
      throw new Error(`cannot mix sequence items into a mapping at frontmatter line ${lineno}`);
    }
    const [key, value] = splitBlockKeyValue(content, lineno);
    index += 1;
    const parsed = parseNestedMappingValue(entries, index, indent, value);
    out[key] = parsed[0];
    index = parsed[1];
    if (index < entries.length && entries[index].indent > indent) {
      throw new Error(`unexpected nested block after scalar mapping value at frontmatter line ${entries[index].lineno}`);
    }
  }
  return [out, index];
}

function parseBlockSequence(entries, index, indent) {
  const out = [];
  while (index < entries.length) {
    const { indent: lineIndent, content, lineno } = entries[index];
    if (lineIndent < indent) break;
    if (lineIndent > indent) {
      throw new Error(`unexpected indentation at frontmatter line ${lineno}: ${JSON.stringify(content)}`);
    }
    if (!(content === '-' || content.startsWith('- '))) {
      throw new Error(`cannot mix mapping entries into a sequence at frontmatter line ${lineno}`);
    }

    const rest = content.slice(1).trim();
    index += 1;
    if (!rest) {
      let item = null;
      if (index < entries.length && entries[index].indent > indent) {
        const parsed = parseBlockNode(entries, index, entries[index].indent);
        item = parsed[0];
        index = parsed[1];
      }
      out.push(item);
      continue;
    }

    if (!BLOCK_KEY_RE.test(rest)) {
      const item = parseValue(rest);
      if (index < entries.length && entries[index].indent > indent) {
        throw new Error(`unexpected nested block after scalar sequence item at frontmatter line ${entries[index].lineno}`);
      }
      out.push(item);
      continue;
    }

    const effectiveIndent = indent + 2;
    const item = {};
    const [key, value] = splitBlockKeyValue(rest, lineno);
    const firstValue = parseNestedMappingValue(entries, index, effectiveIndent, value);
    item[key] = firstValue[0];
    index = firstValue[1];

    while (index < entries.length && entries[index].indent === effectiveIndent) {
      const continuation = entries[index];
      if (continuation.content === '-' || continuation.content.startsWith('- ')) {
        throw new Error(`unexpected nested sequence item at frontmatter line ${continuation.lineno}`);
      }
      const [contKey, contValue] = splitBlockKeyValue(continuation.content, continuation.lineno);
      index += 1;
      const parsedCont = parseNestedMappingValue(entries, index, effectiveIndent, contValue);
      item[contKey] = parsedCont[0];
      index = parsedCont[1];
    }
    if (index < entries.length && entries[index].indent > effectiveIndent) {
      throw new Error(`unexpected indentation in sequence mapping at frontmatter line ${entries[index].lineno}`);
    }
    out.push(item);
  }
  return [out, index];
}

function parseBlockNode(entries, index, indent) {
  const content = entries[index].content;
  if (content === '-' || content.startsWith('- ')) {
    return parseBlockSequence(entries, index, indent);
  }
  return parseBlockMapping(entries, index, indent);
}

export function parseFrontmatter(text) {
  if (!text.startsWith('---')) {
    throw new Error("missing opening '---' frontmatter delimiter");
  }
  const lines = text.split(/\r?\n/);
  if (lines[0].trim() !== '---') {
    throw new Error("first line must be exactly '---'");
  }

  const fmLines = [];
  let bodyStart = null;
  for (let i = 1; i < lines.length; i++) {
    if (lines[i].trim() === '---') {
      bodyStart = i + 1;
      break;
    }
    fmLines.push(lines[i]);
  }
  if (bodyStart === null) {
    throw new Error("missing closing '---' frontmatter delimiter");
  }

  const entries = [];
  fmLines.forEach((line, offset) => {
    if (!line.trim() || line.trimStart().startsWith('#')) return;
    const indentText = line.slice(0, line.length - line.trimStart().length);
    if (indentText.includes('\t')) {
      throw new Error(`tab indentation is unsupported at frontmatter line ${offset + 2}`);
    }
    entries.push({ indent: indentText.length, content: line.trim(), lineno: offset + 2 });
  });

  let fm = {};
  if (entries.length > 0) {
    const parsed = parseBlockNode(entries, 0, entries[0].indent);
    if (parsed[1] !== entries.length) {
      throw new Error(`unexpected indentation at frontmatter line ${entries[parsed[1]].lineno}`);
    }
    if (!parsed[0] || typeof parsed[0] !== 'object' || Array.isArray(parsed[0])) {
      throw new Error('frontmatter must be a mapping');
    }
    fm = parsed[0];
  }

  const body = lines.slice(bodyStart).join('\n');
  return { frontmatter: fm, body };
}
