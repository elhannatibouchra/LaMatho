export function speechChunks(text, limit = 115) {
  if (!text?.trim()) return [];
  const chunks = [];
  let line = '';
  for (const word of text.trim().split(/\s+/)) {
    if (line && line.length + 1 + word.length > limit) { chunks.push(line); line = ''; }
    line += (line ? ' ' : '') + word;
  }
  if (line) chunks.push(line);
  return chunks;
}

export function coachSequence(turn, local) {
  if (!turn) return null;
  const guided = turn.guided?.stage;
  const example = turn.example;
  const pages = [];
  function add(text, visual) {
    const chunks = speechChunks(text);
    for (const chunk of chunks.length ? chunks : ['']) pages.push({text: chunk, visual});
  }
  const joined = (...parts) => [...new Set(parts.filter(Boolean))].reduce((text, part) =>
    text ? text + (/[.!?؟…]$/.test(text) ? ' ' : '. ') + part : part, '');
  add(joined(local(turn.hint), local(guided?.text), guided?.equation, guided?.verification,
    local(turn.question?.question), local(example?.question)), guided);
  if (example) {
    for (const stage of example.steps || []) add(joined(local(stage.text), stage.equation, stage.verification), stage);
    add(local(example.explanation));
  }
  return pages;
}
