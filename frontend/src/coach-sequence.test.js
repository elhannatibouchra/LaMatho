import { expect, test } from 'vitest';
import { coachSequence, speechChunks } from './coach-sequence';

test('long multilingual explanations retain all words and stay in reading order', () => {
  const text = ('Observe les 10 unités et explique ton échange. لاحظ الوحدات في كل مجموعة. ').repeat(9).trim();
  const chunks = speechChunks(text);
  expect(chunks.length).toBeGreaterThan(4);
  expect(chunks.every(chunk => chunk.length <= 115)).toBe(true);
  expect(chunks.join(' ')).toBe(text);
});

test('an example keeps its validated visual with its matching speech', () => {
  const visual = {kind:'teaching_bundles'};
  const turn = {hint:'Start here', example:{question:'Try a new sum.', explanation:'Check your result.',
    steps:[{visual, text:'Group the ones.', equation:'10 + 2 = 12'}]}};
  const pages = coachSequence(turn, value => value);
  expect(pages.map(page => page.text)).toEqual(['Start here. Try a new sum.', 'Group the ones. 10 + 2 = 12', 'Check your result.']);
  expect(pages[1].visual.visual).toBe(visual);
});
