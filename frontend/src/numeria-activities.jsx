import { useApp } from './context';

function FractionStrip({ parts, count, toggle, label }) {
  return <div className="fraction-strip" dir="ltr" style={{ gridTemplateColumns: 'repeat(' + parts + ', 1fr)' }}>
    {Array.from({ length: parts }, (_, index) => toggle
      ? <button key={index} type="button" className="fraction-part" aria-pressed={count[index]}
        aria-label={label(index + 1)} onClick={() => toggle(index)}><bdi>1/{parts}</bdi></button>
      : <span key={index} className="fraction-part" data-filled={index < count}>1/{parts}</span>)}
  </div>;
}

export function manipulationState(visual, state) {
  if (visual === 'fraction_strips') return {
    halves_count: state.halves.filter(Boolean).length, quarters_count: state.quarters.filter(Boolean).length,
  };
  return state;
}

export function NumeriaManipulation({ visual, state, update, interactive }) {
  const { t } = useApp();
  const button = (key, onClick, disabled, suffix) => <button type="button" className="button small cobalt"
    disabled={!interactive || disabled} onClick={onClick}>{t(key)}{suffix}</button>;
  if (visual === 'base10_trade') {
    return <div className="numeria-model">
      <div className="numeria-places"><span>{t('ten')} <bdi>{state.tens}</bdi></span><span>{t('one')} <bdi>{state.ones}</bdi></span></div>
      <output aria-live="polite" className="model-result" dir="ltr">{state.tens} × 10 + {state.ones} = {state.tens * 10 + state.ones}</output>
      {interactive && <div className="activity-actions">
        {button('addOne', () => update({ ...state, ones: state.ones + 1, added_ones: state.added_ones + 1 }), state.added_ones >= 8)}
        {button('tradeTen', () => update({ ...state, tens: state.tens + 1, ones: state.ones - 10 }), state.ones < 10)}
      </div>}
    </div>;
  }
  if (visual === 'equal_share') {
    return <div className="numeria-model">
      <p aria-live="polite">{t('stockCount', {n: state.stock})}</p>
      <div className="numeria-places">{state.baskets.map((count, index) => <div key={index}>
        <span>{t('basketNumber', {n: index + 1})} <bdi>{count}</bdi></span>
        {interactive && <button type="button" className="button small cobalt" disabled={state.stock === 0}
          aria-label={t('fillBasket', {n: index + 1})}
          onClick={() => update({ stock: state.stock - 1, baskets: state.baskets.map((n, i) => n + Number(i === index)) })}>+1</button>}
      </div>)}</div>
    </div>;
  }
  if (visual === 'fraction_strips') {
    const selected = manipulationState(visual, state);
    return <div className="numeria-model">
      {Object.entries(state).map(([key, parts]) => <FractionStrip key={key} parts={parts.length}
        count={interactive ? parts : parts.filter(Boolean).length}
        label={n => t('fractionCell', {n, total: parts.length})}
        toggle={interactive ? index => update({...state, [key]: parts.map((on, i) => i === index ? !on : on)}) : null}/>)}
      <output aria-live="polite" className="model-result" dir="ltr">{selected.halves_count}/2 · {selected.quarters_count}/4</output>
    </div>;
  }
  return <div className="numeria-model">
    <div className="numeria-places">{Object.entries(state).map(([place, count]) => <div key={place}>
      <span>{t(place === 'whole' ? 'one' : place)} <bdi>{count}</bdi></span>
      {interactive && <div className="activity-actions">{[-1, 1].map(change => <button key={change} type="button"
        className="button small cobalt" aria-label={t(change === 1 ? 'increasePlace' : 'decreasePlace', {place: t(place === 'whole' ? 'one' : place)})}
        disabled={count + change < 0 || count + change > 9} onClick={() => update({...state, [place]: count + change})}>
        <bdi dir="ltr">{change === 1 ? '+1' : '−1'}</bdi>
      </button>)}</div>}
    </div>)}</div>
    <div className="decimal-grid" aria-hidden="true">{Array.from({length: 100}, (_, index) =>
      <span key={index} data-filled={index < state.tenths * 10 + state.hundredths}/>)}</div>
    <output aria-live="polite" className="model-result" dir="ltr">{state.whole}.{state.tenths}{state.hundredths}</output>
  </div>;
}

const symbols = {add: '+', subtract: '−', multiply: '×', divide_exact: '÷', division_remainder: '÷',
  fraction_add: '+', fraction_subtract: '−', decimal_add: '+', decimal_subtract: '−'};

function FractionRepresentation({ style, count, parts, common }) {
  if (style === 'pizza') return <div className="coach-pizza" aria-hidden="true"
    style={{'--portion': count / parts + 'turn', '--slice': 1 / parts + 'turn'}}/>;
  if (style === 'beads') return <div className="coach-beads" aria-hidden="true">
    {Array.from({length: common}, (_, index) => <span key={index}
      data-filled={index < count * (common / parts)}/>)}
  </div>;
  if (style === 'line') return <div className="coach-numberline" aria-hidden="true">
    <bdi>0</bdi><span className="coach-mark" style={{left: count / parts * 100 + '%'}}/><bdi>1</bdi>
  </div>;
  return <FractionStrip parts={parts} count={count}/>;
}

export function NumeriaExerciseVisual({ interaction }) {
  if (!['integer_columns', 'decimal_columns', 'fraction_pair', 'group_calculation'].includes(interaction.kind)) return null;
  const [a, b] = interaction.values;
  const sign = symbols[interaction.operation] || '□';
  if (interaction.kind === 'fraction_pair') {
    const denominators = interaction.values.map(value => Number(value.split('/')[1]));
    let common = denominators[0];
    while (common % denominators[1]) common += denominators[0];
    return <div className="numeria-model" dir="ltr">
    {interaction.values.map((value, index) => {
      const [count, parts] = value.split('/').map(Number);
      return <div key={index}><bdi>{value}</bdi>
        <FractionRepresentation style={interaction.representation} count={count} parts={parts} common={common}/>
      </div>;
    })}
  </div>;
  }
  if (interaction.kind === 'group_calculation') {
    const groups = Number(sign === '×' ? a : b);
    return <div className="numeria-model" dir="ltr">
      <bdi>{a} {sign} {b}</bdi>
      <div className="numeria-groups" aria-hidden="true">
        {Array.from({length: Math.min(groups, 50)}, (_, index) => <span key={index}>{sign === '×' ? b : '□'}</span>)}
      </div>
    </div>;
  }
  const decimal = interaction.kind === 'decimal_columns';
  const width = decimal ? Math.max(...interaction.values.map(value => value.split('.')[0].length)) + 3
    : Math.max(a.length, b.length);
  return <div className="numeria-columns" dir="ltr" style={{'--places': width}}>
    {interaction.values.map((value, row) => {
      const [whole, fraction = ''] = value.split('.');
      const aligned = decimal ? whole.padStart(width - 3, ' ') + '.' + fraction.padEnd(2, '0') : whole.padStart(width, ' ');
      return <div key={row}><bdi>{row === 1 ? sign : ''}</bdi>
        {[...aligned].map((char, column) => <bdi key={column} data-active={width - column - 1 === interaction.active}>{char}</bdi>)}
      </div>;
    })}
  </div>;
}
