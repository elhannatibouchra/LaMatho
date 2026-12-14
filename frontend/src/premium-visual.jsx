import { useEffect, useState } from 'react';
import { Icon, ShapeArt } from './art';
import { useApp } from './context';
import { Fractions, Groups, mathLocale, MultiplicationColumns, NumberCards } from './premium-numeria';
import { ReadButton, Text } from './ui';
import { BaseTenScene, ConversionScene, GroupScene, SquareScene } from './lesson-illustrations';
import { columnQuantities } from './lesson-scene';

export function ColumnTrace({ visual, visible = visual.visible_step, transfer = null }) {
  const { locale, t } = useApp();
  const states = visual.states;
  const width = states.length;
  const shown = states.slice(0, Math.max(0, visible + 1));
  const current = shown.at(-1);
  const additional = shown.length === width && Boolean(current?.carry_out);
  const columns = Array.from({length: width + Number(additional)}, (_, i) => width + Number(additional) - 1 - i);
  const decimal = visual.scale === 100;
  const partial = transfer !== null && current?.transfers.length > transfer;
  const left = partial ? (current.transfers[transfer - 1]?.after || current.left_before)
    : current?.left_after || states[0].left_before;
  const changed = new Set(shown.flatMap(entry => (entry === current && partial ? entry.transfers.slice(0, transfer) : entry.transfers)
    .flatMap(step => [step.from_column, step.to_column])));
  const place = i => (decimal && i < 2 ? ['hundredth', 'tenth'][i] :
    ['one', 'ten', 'hundred', 'thousand', 'tenThousand', 'hundredThousand'][i - (decimal ? 2 : 0)]) || 'placeColumn';
  const separator = i => decimal && i === 2 && <span className="trace-separator">{locale === 'en' ? '.' : ','}</span>;
  const sign = visual.operation.endsWith('add') ? '+' : '−';
  return <div className="premium-column-trace" dir="ltr" role="group" aria-label={visual.values.map(value => mathLocale(value, locale)).join(' ' + sign + ' ')}>
    <div className="premium-column-grid" style={{'--trace-width': columns.length}}>
      <span/>{columns.map(i => <small key={i} dir="auto">{t(place(i))}</small>)}
      <span/>{columns.map(i => <span key={i} className="trace-annotation" data-column={i} aria-live="polite">
        {sign === '+' ? shown[i - 1]?.carry_out || '' : changed.has(i) ? left[i] : ''}
      </span>)}
      <span/>{columns.map(i => <bdi key={i} className={'trace-digit' + (changed.has(i) ? ' trace-crossed' : '')}>{states[0].left_before[i] ?? ''}{separator(i)}</bdi>)}
      <span>{sign}</span>{columns.map(i => <bdi key={i} className="trace-digit">{states[0].right[i] ?? ''}{separator(i)}</bdi>)}
      <span className="trace-rule"/>
      <span/>{columns.map(i => <bdi key={i} className="trace-result" data-column={i}>
        {i === width ? (visible >= width ? current.carry_out : '□') : i === visible && partial ? '□' : shown[i]?.digit ?? '□'}
        {separator(i)}
      </bdi>)}
    </div>
    {current?.transfers.length > 0 && (transfer === null || transfer > 0) && <ol className="trace-transfers">
      {current.transfers.slice(0, transfer ?? current.transfers.length).map((move, i) => <li key={i}>
        <strong>1</strong> {t(place(move.from_column))} → <strong>10</strong> {t(place(move.to_column))}
        <bdi> ({move.before[move.from_column]} → {move.after[move.from_column]}; {move.before[move.to_column]} → {move.after[move.to_column]})</bdi>
      </li>)}
    </ol>}
  </div>;
}

function SquareBoundary({ lengths, marked = 0 }) {
  const labels = [[60, 12], [109, 62], [60, 113], [11, 62]];
  const edges = [[24,24,96,24],[96,24,96,96],[96,96,24,96],[24,96,24,24]];
  return <svg viewBox="0 0 120 120" className="premium-boundary" role="img" aria-label={lengths.map(n => n + ' cm').join(' · ')}>
    {edges.map(([x1,y1,x2,y2], i) => <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} data-marked={i < marked}/>)}
    {labels.map(([x,y], i) => <text key={i} x={x} y={y} textAnchor="middle">{lengths[i]}</text>)}
  </svg>;
}

export function PremiumVisual({ visual }) {
  const { t } = useApp();
  if (visual.trace_version === 2) return <ColumnTrace visual={visual}/>;
  switch (visual.kind) {
    case 'polygon_lengths': return <SquareBoundary lengths={visual.lengths} marked={visual.marked}/>;
    case 'teaching_bundles': return <div className="pilot-tokens" dir="ltr" aria-label={visual.quantity + ' → ' + visual.remaining}>
      {Array.from({length: visual.quantity}, (_, i) => <span key={i} className={i < visual.quantity - visual.remaining ? 'trace-grouped' : ''}/>)}
      <bdi>{visual.quantity} → {visual.remaining}</bdi>
    </div>;
    case 'teaching_counts': return <div className="numeria-places" dir="ltr">{visual.values.map((quantity, i) =>
      <div className="pilot-tokens" key={i} aria-label={String(quantity)}>
        {Array.from({length: quantity}, (_, n) => <span key={n}/>)}<bdi>{quantity}</bdi>
      </div>)}</div>;
    case 'teaching_jump_start': return <div className="unit-path" dir="ltr">
      <bdi>{visual.start}</bdi><Icon name="right" size={22}/><bdi>□</bdi>
    </div>;
    case 'teaching_shapes': return <div className="coach-figures">{['square', 'rectangle', 'rhombus'].map(shape =>
      <div key={shape}><ShapeArt figure={{shape, turn: 0}} angles={shape !== 'rhombus'}/><span>{t(shape + 'Figure')}</span></div>)}</div>;
    case 'teaching_perimeter': return visual.method === 'trace' ? <SquareBoundary lengths={Array(4).fill(visual.side)} marked={4}/>
      : <div className={'premium-ribbon ' + (visual.method === 'pairs' ? 'pairs' : '')} dir="ltr">
        {[0, 1, 2, 3].map(i => <bdi key={i}>{visual.side} cm</bdi>)}</div>;
    case 'teaching_segments': return <div dir="ltr">
      <bdi>{visual.from} → {visual.to}</bdi>
      <div className="premium-segments" aria-hidden="true">{Array.from({length: 10}, (_, i) => <span key={i}/>)}</div>
    </div>;
    case 'teaching_factor': return <div className="unit-path" dir="ltr">
      <bdi>1 {visual.larger}</bdi><Icon name="right" size={22}/><bdi>{visual.factor} {visual.smaller}</bdi>
    </div>;
    default: return null;
  }
}

export function PremiumActionStage({ stage, onAction, scene, onCue }) {
  const { local, t, locale } = useApp();
  const [count, setCount] = useState(0);
  const [wrong, setWrong] = useState(false);
  const [selected, setSelected] = useState([]);
  const visual = stage.visual;
  const action = stage.action.kind;
  const changes = visual.states?.[visual.visible_step]?.transfers.length || 0;
  const needed = action === 'trace_sides' ? visual.lengths.length :
    action === 'sort_cards' || action === 'partition_equal' ? visual.values.length :
    action === 'multiply_columns' ? visual.rows.reduce((total, row) => total + row.columns.length, 1) : Math.max(1, changes);
  const done = count >= needed;
  function advance() {
    const next = count + 1;
    setCount(next);
    if (next >= needed) onAction();
  }
  function choose(pick, expected) {
    setWrong(pick !== expected);
    if (pick === expected) {
      setSelected([...selected, pick]);
      advance();
    }
  }
  const instruction = {sort_cards: 'sortSmallest', partition_equal: 'partitionBoth', build_groups: 'selectGroupSize',
    reveal_column: changes ? 'prepareExchange' : 'prepareColumn'}[action];
  const text = !done && instruction ? t(instruction) : local(stage.text);
  const calculation = action === 'multiply_columns' && count > 0 && !done
    ? visual.rows.flatMap(row => row.columns)[count - 1] : null;
  const partialEquation = calculation &&
    calculation.left + ' × ' + calculation.right + (calculation.carry_in ? ' + ' + calculation.carry_in : '') + ' = ' +
    (calculation.digit + 10 * calculation.carry_out);
  const equation = mathLocale(done ? stage.equation : partialEquation, locale);
  const verification = done && mathLocale(stage.verification, locale);
  const quantities = scene && columnQuantities(visual, done);
  const directExchange = !done && quantities && (quantities.exchange === 'pending' || changes > 0);
  const units = quantities?.rows.length === 1 ? quantities.rows[0] : null;
  const read = [text, units && t('lessonTensAndOnes', {tens: units[0], ones: units[1]}), equation, verification].filter(Boolean).join('. ');
  useEffect(() => { onCue?.(read); }, [read, onCue]);
  return <div className="lesson-stage" data-action={action}>
    {!scene && <p><Text value={text}/></p>}
    {scene && !done && instruction && <strong>{t(instruction)}</strong>}
    {action === 'reveal_column' && <>
      <ColumnTrace visual={visual} visible={changes ? visual.visible_step : visual.visible_step - Number(!done)} transfer={changes ? count : null}/>
      {scene && <BaseTenScene visual={visual} revealed={done}
        exchange={directExchange ? {run: advance, label: changes ? 'pilotExchange' : 'revealColumn'} : undefined}/>}
      {!directExchange && (!scene || !done) && <button type="button" className="button small cobalt" disabled={done} onClick={advance}>
        {t(changes ? 'pilotExchange' : 'revealColumn')}
      </button>}
    </>}
    {action === 'inspect_shape' && <>
      {scene ? <SquareScene visual={visual} turn={(45 * count) % 360} onRotate={advance}/> : <>
        <div className="tile-board"><ShapeArt figure={{shape: 'square', turn: (visual.angle + 45 * count) % 180}} angles/></div>
        <button type="button" className="button small cobalt" onClick={advance}>{t('turnSquare')}</button>
      </>}
    </>}
    {action === 'trace_sides' && <>
      <SquareBoundary lengths={visual.lengths} marked={count}/>
      <button type="button" className="button small cobalt" disabled={done} onClick={advance}>{t('traceNextSide')}</button>
      <output dir="ltr">{count} / {visual.lengths.length}</output>
    </>}
    {action === 'move_unit' && <>
      <div className="pilot-unit-ladder" dir="ltr">{visual.units.map(unit => <button type="button" key={unit}
        className="choice premium-unit-choice" data-from={unit === visual.from}
        data-to={done && unit === visual.to} aria-pressed={done && unit === visual.to}
        disabled={done} onClick={() => { if (unit === visual.to) { setWrong(false); advance(); } else setWrong(true); }}>{unit}</button>)}</div>
      <p role="status">{wrong ? t('chooseNeighbour') : t(done ? 'wellDone' : 'selectUnit')}</p>
      {scene && <ConversionScene visual={visual} revealed={done}/>}
    </>}
    {action === 'sort_cards' && <>
      <NumberCards values={visual.values} used={selected} onSelect={pick => choose(pick, visual.ordered[count])}/>
      <output className="model-result" dir="ltr">{selected.join(' < ')}</output>
      {wrong && <p role="status">{t('sortSmallest')}</p>}
    </>}
    {action === 'partition_equal' && <Fractions visual={visual} repartition={selected} toggle={index => {
      setSelected([...selected, index]);
      advance();
    }}/>}
    {action === 'build_groups' && <>
      {scene ? <><bdi dir="ltr">{visual.values.join(visual.operation === 'multiply' ? ' × ' : ' ÷ ')}</bdi>
        <GroupScene visual={visual} ready={done}/></> : <Groups visual={visual} ready={done}/>}
      {!done && <NumberCards values={[Math.max(1, visual.values[1] - 1), visual.values[1], visual.values[1] + 1]}
        onSelect={pick => choose(pick, visual.values[1])}/>}
      {wrong && <p role="status">{t('selectGroupSize')}</p>}
    </>}
    {action === 'multiply_columns' && <>
      <MultiplicationColumns visual={visual} count={count}/>
      <button type="button" className="button small cobalt" disabled={done} onClick={advance}>
        {t(count === needed - 1 ? 'addPartialProducts' : 'revealColumn')}
      </button>
    </>}
    {equation && <p className="model-result" dir="ltr">{equation}</p>}
    {verification && <bdi dir="ltr">{verification}</bdi>}
    {!scene && <ReadButton text={read}/>}
  </div>;
}
