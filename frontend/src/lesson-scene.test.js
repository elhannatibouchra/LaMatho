import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { lessonFrames, lessonVisualKinds, columnQuantities, distribution } from './lesson-scene';

function content(course, level) {
  const base = new URL('../../content/premium/v1/lessons/', import.meta.url);
  return JSON.parse(readFileSync(new URL(`${course}/level-${level}.json`, base), 'utf8'));
}

describe('the lesson scene plan', () => {
  it.each([['N01', 24], ['N02', 12], ['N03', 12], ['N04', 12], ['N05', 9], ['G01', 18], ['M01', 19]])(
    '%s preserves the source explanations and maps every stage to a visual', (course, total) => {
      const concepts = [1, 2, 3].flatMap(level => content(course, level).concepts);
      expect(concepts).toHaveLength(total);
      for (const concept of concepts) {
        const frames = lessonFrames(concept);
        expect(frames).toHaveLength(concept.stages.length + 1);
        expect(new Set(frames.map(frame => frame.id)).size).toBe(frames.length);
        expect(frames[0].opening).toEqual([concept.introduction, concept.problem]);
        expect(frames.at(-1).kind).toBe('practice');
        concept.stages.forEach((stage, index) => {
          expect(frames[index]).toMatchObject(stage);
          expect(lessonVisualKinds.has(stage.visual.kind)).toBe(true);
          for (const locale of ['fr','en','ar']) expect(stage.text[locale].trim()).not.toBe('');
        });
        expect(JSON.stringify(frames)).not.toMatch(/[\u0660-\u0669\u06f0-\u06f9]/);
      }
    },
  );

  it('conserves 42 while regrouping the reference addition and retains the original carry', () => {
    const card = content('N02', 1).concepts.find(item => item.id === '1.1');
    const addition = card.stages[1].visual;
    expect(addition.values).toEqual(['27', '15']);
    expect(columnQuantities(addition, false)).toMatchObject({rows: [[3,12]], exchange: 'pending'});
    expect(columnQuantities(addition, true)).toMatchObject({rows: [[4,2]], exchange: 'bundle'});
    expect(addition.states[0].carry_out).toBe(1);
    expect(card.stages.at(-1).visual.result).toBe('42');
  });

  it('exchanges a ten without changing the starting amount', () => {
    const card = content('N02', 1).concepts.find(item => item.id === '1.3');
    const sub = card.stages[1].visual;
    expect(columnQuantities(sub, false).rows).toEqual([[8,4]]);
    expect(columnQuantities(sub, true)).toMatchObject({rows: [[7,14]], exchange: 'unbundle'});
  });

  it('keeps the group size, count and remainder consistent across all N03 stages', () => {
    for (const level of [1,2,3]) {
      const visuals = content('N03', level).concepts.flatMap(concept => concept.stages.map(stage => stage.visual));
      for (const visual of visuals.filter(item => ['array_grid','area_grid','group_calculation'].includes(item.kind))) {
        const result = distribution(visual);
        expect(result.groups * result.size + result.remainder).toBe(result.total);
      }
    }
  });
});
