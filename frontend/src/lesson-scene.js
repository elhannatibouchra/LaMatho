export const lessonVisualKinds = new Set([
  'place_digits', 'number_cards', 'number_line', 'integer_columns', 'array_grid', 'area_grid',
  'group_calculation', 'multiplication_columns', 'fraction_pair', 'hundred_grid', 'decimal_columns',
  'turn_square', 'polygon_lengths', 'unit_ladder', 'shape_compare', 'circle_disk', 'solid_model', 'clock_line',
]);

// Frames keep the same keys and public data as the validated lesson. The lesson navigator
// and a future companion adapter can address a frame without changing its calculations.
export function lessonFrames(concept) {
  return [...concept.stages.map((stage, index) => ({
    ...stage, id: `${concept.id}/${index}`, kind: 'demonstration',
    opening: index === 0 ? [concept.introduction, concept.problem] : [],
  })), {id: `${concept.id}/practice`, kind: 'practice', practice: concept.practice}];
}

export function columnQuantities(visual, revealed) {
  if (visual?.kind !== 'integer_columns' || visual.states?.length !== 2) return null;
  const [ones, tens] = visual.states;
  if (visual.operation === 'add') {
    if (visual.visible_step < 0) return {rows: visual.values.map(Number).map(n => [Math.floor(n / 10), n % 10])};
    const pending = visual.visible_step === 0 && !revealed;
    const grouped = ones.carry_out > 0 && !pending;
    return {rows: [[tens.left_before[1] + tens.right[1] + (grouped ? ones.carry_out : 0),
      pending ? ones.left_before[0] + ones.right[0] : ones.digit]],
    exchange: grouped ? 'bundle' : pending && ones.carry_out > 0 ? 'pending' : undefined};
  }
  if (visual.visible_step < 0) return {rows: visual.values.map(Number).map(n => [Math.floor(n / 10), n % 10])};
  if (visual.visible_step === 0 && ones.transfers.length) {
    const digits = revealed ? ones.left_after : ones.left_before;
    return {rows: [[digits[1], digits[0]]], exchange: revealed ? 'unbundle' : undefined, previousOnes: ones.left_before[0]};
  }
  if (visual.visible_step >= visual.states.length) return {rows: [[tens.digit, ones.digit]]};
  return null;
}

export function distribution(visual) {
  const [left, right] = visual.values;
  if (visual.operation === 'multiply') return {groups: left, size: right, remainder: 0, total: left * right};
  return {groups: visual.sharing ? right : visual.quotient, size: visual.sharing ? visual.quotient : right,
    remainder: visual.remainder, total: left};
}
