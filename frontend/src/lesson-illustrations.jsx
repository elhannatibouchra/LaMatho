import { useState } from 'react';
import { Icon } from './art';
import { useApp } from './context';
import { columnQuantities, distribution } from './lesson-scene';
import { mathLocale } from './premium-numeria';

export function BaseTenScene({ visual, revealed = true, exchange }) {
  const { t } = useApp();
  const board = columnQuantities(visual, revealed);
  if (!board) return null;
  return <div key={board.exchange} className="scene-base-ten" dir="ltr" data-exchange={board.exchange}>
    {board.rows.map(([tens, ones], row) => <div className="scene-quantity-row" key={row}>
      {[[tens, 'lessonTens'], [ones, 'lessonOnes']].map(([count, label]) => {
        const interactive = exchange && label === (visual.operation === 'add' ? 'lessonOnes' : 'lessonTens');
        const tiles = <><span aria-hidden="true" className="scene-quantity-pieces" data-place={label}>
            {Array.from({length: count}, (_, i) => <i key={i}
              data-bundle={label === 'lessonOnes' && (board.exchange === 'pending' && i < 10 || board.exchange === 'unbundle' && i >= board.previousOnes)}/>)}</span>
          <bdi dir="auto">{t(label, {n: count})}</bdi></>;
        return interactive ? <button key={label} type="button" className="scene-quantity scene-direct-target" onClick={exchange.run}
          aria-label={t(exchange.label)}><span className="scene-object-action"><Icon name="right" size={19}/></span>{tiles}</button>
          : <div key={label} className="scene-quantity" aria-label={t(label, {n: count})}>{tiles}</div>;
      })}
    </div>)}
    {board.exchange && <bdi className="scene-exchange-rule" dir="ltr">
      {board.exchange === 'unbundle' ? '1 × 10 → 10 × 1' : '10 × 1 → 1 × 10'}
    </bdi>}
  </div>;
}

function PlacePieces({ columns, selected, onSelect }) {
  const { t } = useApp();
  const column = columns[selected];
  return <div className="scene-place-study" dir="ltr">
    <div className="place-table" role="group" aria-label={t('lessonSelectPlace')}>
      {columns.map(({ digit, name, place }, i) => <button key={place} type="button" className="choice" aria-pressed={i === selected}
        onClick={() => onSelect(i)}><small dir="auto">{t(name)}</small><bdi>{digit}</bdi></button>)}
    </div>
    <div className="scene-place-description" key={column.place}>
      <div className="scene-place-pieces" aria-hidden="true">{Array.from({length: column.digit}, (_, i) =>
        <span key={i} style={{'--piece': i}}>{column.place}</span>)}</div>
      <bdi className="model-result">{column.digit} × {column.place} = {column.part}</bdi>
    </div>
  </div>;
}

export function WholePlaces({ visual }) {
  const names = ['one', 'ten', 'hundred', 'thousand', 'tenThousand', 'hundredThousand'];
  const columns = Array.from(visual.digits, (digit, index) => {
    const power = visual.digits.length - 1 - index;
    const place = 10 ** power;
    return {digit: Number(digit), name: names[power] || 'placeColumn', place, part: Number(digit) * place};
  });
  const [selected, select] = useState(() => Math.max(0, columns.findIndex(column => column.place === visual.highlight_place)));
  return <PlacePieces columns={columns} selected={selected} onSelect={select}/>;
}

export function DecimalPlaces({ visual }) {
  const { locale, t } = useApp();
  const [selected, setSelected] = useState(0);
  const places = ['one', 'tenth', 'hundredth'];
  const parts = value => [Math.floor(value / 100), Math.floor(value / 10) % 10, value % 10];
  const value = visual.hundredths[selected];
  const [whole, tenths, hundredths] = parts(value);
  const fraction = tenths * 10 + hundredths;
  const start = Math.min(...visual.hundredths) - 1;
  const end = Math.max(...visual.hundredths) + 1;
  return <div className="scene-decimal" dir="ltr">
    <div className="place-table" role="group" aria-label={t('lessonSelectNumber')}>
      {visual.values.map((label, i) => <button type="button" className="choice" key={i} aria-pressed={i === selected}
        onClick={() => setSelected(i)}>{mathLocale(label, locale)}</button>)}
    </div>
    <div className="scene-decimal-display" key={value}>
      <dl>{parts(value).map((digit, index) => <div key={places[index]}><dt dir="auto">{t(places[index])}</dt><dd>{digit}</dd></div>)}</dl>
      <div className="decimal-grid" role="img" aria-label={fraction + '/100'}>
        {Array.from({length: 100}, (_, i) => <span key={i} data-filled={i < fraction}/>)}</div>
      <bdi className="model-result">{whole} + {tenths}/10 + {hundredths}/100 = {mathLocale((value / 100).toFixed(2), locale)}</bdi>
    </div>
    <div className="premium-numberline" aria-label={t('lessonDecimalLine')}>
      {visual.hundredths.map((number, i) => <bdi key={i} data-highlight={i === selected}
        style={{'--position': ((number - start) / (end - start)) * 100 + '%', '--offset': i % 2}}>
        {mathLocale((number / 100).toFixed(2), locale)}</bdi>)}
    </div>
  </div>;
}

export function GroupScene({ visual, ready = true }) {
  const { t } = useApp();
  const { groups, size, remainder, total } = distribution(visual);
  const [shown, setShown] = useState(null);
  const visible = ready ? shown ?? groups : 0;
  const outside = total - visible * size;
  const individual = groups * size <= 96;
  return <div className="scene-group-study" dir="ltr">
    <div className="scene-group-model" key={visible} aria-label={t('modelGroups', {n: visible, size})}>
      {Array.from({length: individual ? visible : Math.min(visible, 8)}, (_, index) => <span key={index} style={{'--piece':index}}>
        {individual ? Array.from({length: size}, (_, i) => <i key={i}/>) : <bdi>{size}</bdi>}
      </span>)}
      {!individual && visible > 8 && <bdi>+ {visible - 8} × {size}</bdi>}
    </div>
    <output className="model-result">{visible} × {size}{outside > 0 && ` + ${outside}`} = {total}</output>
    {ready && <div className="scene-inline-actions" dir="auto">
      <button type="button" className="button small ghost" disabled={!visible} onClick={() => setShown(visible - 1)}>{t('lessonRemoveGroup')}</button>
      <button type="button" className="button small ghost" disabled={visible >= groups} onClick={() => setShown(visible + 1)}>{t('lessonAddGroup')}</button>
      {visible === groups && remainder > 0 && <small>{t('modelRemainder', {n: remainder})}</small>}
    </div>}
  </div>;
}

const vertices = [[28,28],[92,28],[92,92],[28,92]];
const corners = ['M28 39h11V28', 'M81 28v11h11', 'M92 81H81v11', 'M39 92V81H28'];

export function SquareScene({ visual, turn = 0, onRotate }) {
  const { t } = useApp();
  const [marked, mark] = useState(4);
  const count = visual.count || 1;
  const label = {vertices: 'lessonVertices', right_angles: 'lessonRightAngles', equal: 'lessonEqualSides'}[visual.property] || 'lessonSides';
  const drawing = <span className="scene-square-grid" data-single={count === 1} key={marked}>
      {Array.from({length:count}, (_, item) => <svg viewBox="0 0 120 120" key={item} aria-hidden="true">
        <g transform={`rotate(${visual.angle + turn} 60 60)`}>
          <rect x="28" y="28" width="64" height="64" rx="1"/>
          {vertices.map(([x,y], i) => {
            const [x2,y2] = vertices[(i + 1) % 4];
            return <g key={i} data-marked={i < marked} style={{'--piece': i}}>
              {visual.property === 'vertices' ? <circle cx={x} cy={y} r="4"/> : visual.property === 'right_angles' ? <path d={corners[i]}/>
                : <line x1={x} x2={x2} y1={y} y2={y2}/>}
              {(!visual.property || visual.property === 'equal') && <path transform={`translate(${(x+x2)/2} ${(y+y2)/2}) rotate(${90*i})`} d="M0 -5v10"/>}
              {!visual.property && <path d={corners[i]}/>}
            </g>;
          })}
        </g>
      </svg>)}
    </span>;
  return <div className="scene-square-study">
    {onRotate ? <button type="button" className="scene-direct-target scene-square-rotate" onClick={onRotate}
      aria-label={t('turnSquare')} title={t('turnSquare')}>{drawing}<span className="scene-object-action"><Icon name="replay"/></span></button> : drawing}
    <output dir="auto">{t(label, {n: marked})}{count > 1 && <bdi dir="ltr"> · {count} × {marked} = {count * marked}</bdi>}</output>
    <button type="button" className="button small ghost" onClick={() => mark((marked + 1) % 5)} aria-label={t('lessonMarkSquare')}
      title={t('lessonMarkSquare')}><Icon name="target" size={20}/></button>
  </div>;
}

export function RulerScene() {
  const { t } = useApp();
  const [length, setLength] = useState(10);
  return <div className="scene-ruler" dir="ltr">
    <div className="scene-ruler-surface">
    <svg viewBox="0 0 240 69" aria-hidden="true">
      <rect x="20" y="23" width={length * 20} height="7" rx="2" className="scene-ruler-object"/>
      <rect x="14" y="34" width="212" height="31" rx="4"/>
      {Array.from({length: 11}, (_, i) => <line key={i} x1={20+i*20} x2={20+i*20} y1="34" y2={i % 5 === 0 ? 48 : 42}/>)}
      <text x="20" y="60">0</text><text x="218" y="60" textAnchor="end">1 cm</text>
      <circle cx={20+length*20} cy="19" r="5" className="scene-ruler-handle"/>
    </svg>
    <input aria-label={t('lessonMeasure')} aria-valuetext={length + ' mm'} type="range" dir="ltr" min="0" max="10" value={length}
      onChange={event => setLength(Number(event.target.value))}/>
    </div>
    <output>{length} mm{length === 10 && ' = 1 cm'}</output>
  </div>;
}

export function ConversionScene({ visual, revealed }) {
  if (!visual.factor) return null;
  const smaller = visual.units.indexOf(visual.to) > visual.units.indexOf(visual.from);
  return <div className="scene-conversion" dir="ltr" data-converted={revealed} data-operation={smaller ? 'split' : 'join'}>
    <bdi>{visual.value_before} {visual.from}</bdi><Icon name="right" size={22}/>
    <div className="scene-conversion-pieces" key={String(revealed)} aria-hidden="true">{Array.from({length:visual.factor}, (_, i) =>
      <i key={i} style={{'--piece': i}}/>)}</div>
    {revealed && <bdi>{smaller ? '×' : '÷'} {visual.factor}</bdi>}
    <bdi>{revealed ? visual.value_after : '□'} {visual.to}</bdi>
  </div>;
}
