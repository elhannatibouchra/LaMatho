import { useApp } from './context';

const placeNames = ['one', 'ten', 'hundred', 'thousand', 'tenThousand', 'hundredThousand'];

export function mathLocale(text, locale) {
  return typeof text === 'string' && locale !== 'en' ? text.replace(/([0-9])\.(?=[0-9])/g, '$1,') : text;
}

function PlaceTable({ visual }) {
  const { t } = useApp();
  return <div className="place-table" dir="ltr">
    {Array.from(visual.digits, (digit, index) => {
      const column = visual.digits.length - index - 1;
      const place = 10 ** column;
      return <div key={place} data-active={visual.highlight_place === place}>
        <small dir="auto">{t(placeNames[column] || 'placeColumn')}</small>
        <bdi>{digit}</bdi>
        {visual.parts && <bdi>{Number(digit) * place}</bdi>}
      </div>;
    })}
  </div>;
}

export function NumberCards({ values, onSelect, used = [] }) {
  return <div className="premium-number-cards" dir="ltr">
    {values.map((number, index) => onSelect
      ? <button key={index} type="button" className="choice" disabled={used.includes(number)} onClick={() => onSelect(number)}>{number}</button>
      : <bdi className="choice" key={index}>{number}</bdi>)}
  </div>;
}

function NumberLine({ visual }) {
  const { locale } = useApp();
  const labels = visual.labels || visual.values.map(String);
  const values = visual.values;
  const start = Math.min(...values);
  const end = Math.max(...values);
  return <div className="premium-numberline" dir="ltr" aria-label={labels.map(label => mathLocale(label, locale)).join(', ')}>
    {values.map((number, index) => <bdi key={index} data-highlight={visual.highlight === number}
      style={{'--position': ((number - start) / (end - start || 1)) * 100 + '%', '--offset': index % 2}}>
      {mathLocale(labels[index], locale)}
    </bdi>)}
  </div>;
}

export function Fractions({ visual, repartition = [], toggle }) {
  const { t } = useApp();
  const quantity = (number, total) => <div className="premium-fraction-bar" role="img" aria-label={number + '/' + total}
    style={{gridTemplateColumns: 'repeat(' + total + ', minmax(0, 1fr))'}}>
    {Array.from({length: total}, (_, index) => <span data-filled={index < number} key={index}/>)}
  </div>;
  return <div className="premium-fraction-pair" dir="ltr">
    {visual.values.map((value, index) => {
      const divided = (visual.common && !toggle) || repartition.includes(index);
      const [before, pieces] = value.split('/').map(Number);
      const [count, total] = divided ? [visual.common_numerators[index], visual.common_denominator] : [before, pieces];
      return <div key={index}>
        <bdi>{value}{divided && value !== count + '/' + total && ' = ' + count + '/' + total}</bdi>
        {visual.kind === 'fraction_line' ? <NumberLine visual={{values: [0, count, total], labels: ['0', count + '/' + total, '1'], highlight: count}}/>
          : quantity(count, total)}
        {toggle && <button type="button" className="button small ghost" disabled={divided} onClick={() => toggle(index)}>
          {t('splitFraction', {n: index + 1})}
        </button>}
      </div>;
    })}
    {visual.result_parts !== undefined && <div>
      <bdi>{visual.result_parts}/{visual.common_denominator}</bdi>
      {Array.from({length: Math.max(1, Math.ceil(visual.result_parts / visual.common_denominator))}, (_, index) =>
        <div key={index}>{quantity(Math.min(visual.common_denominator, visual.result_parts - index * visual.common_denominator), visual.common_denominator)}</div>)}
    </div>}
  </div>;
}

function DecimalGrids({ visual }) {
  const { locale, t } = useApp();
  return <div className="premium-grids" dir="ltr">
    {visual.hundredths.map((value, index) => <div key={index}>
      <bdi>{mathLocale(visual.values[index], locale)}</bdi>
      <small dir="auto">{t('wholeUnits', {n: Math.floor(value / 100)})}</small>
      <div className="decimal-grid" role="img" aria-label={value % 100 + '/100'}>
        {Array.from({length: 100}, (_, cell) => <span key={cell} data-filled={cell < value % 100}/>)}
      </div>
    </div>)}
  </div>;
}

export function Groups({ visual, ready = true }) {
  const { t } = useApp();
  const [a, b] = visual.values;
  const multiply = visual.operation === 'multiply';
  const rows = multiply ? a : visual.sharing ? b : visual.quotient ?? 0;
  const per = multiply ? b : visual.sharing ? visual.quotient : b;
  const array = visual.kind === 'array_grid' || visual.kind === 'area_grid';
  const dots = array && rows * per <= 100;
  return <div className="premium-groups" dir="ltr">
    <bdi>{a} {multiply ? '×' : '÷'} {b}</bdi>
    {ready && rows > 0 && <>
      <small dir="auto">{t('modelGroups', {n: rows, size: per})}</small>
      <div aria-hidden="true" className={dots ? 'premium-array' : 'numeria-groups'} style={{'--groups-cols': per}}>
        {Array.from({length: dots ? rows * per : rows}, (_, index) => <span key={index}>{dots ? '' : per}</span>)}
      </div>
    </>}
    {ready && visual.remainder != null && <small dir="auto">{t('modelRemainder', {n: visual.remainder})}</small>}
  </div>;
}

export function MultiplicationColumns({ visual, count = Infinity }) {
  const [a, b] = visual.values;
  const width = String(a * b).length;
  const places = Array.from({length: width}, (_, index) => width - index - 1);
  const rowValues = visual.rows.map((entry, index) => {
    const offset = visual.rows.slice(0, index).reduce((sum, row) => sum + row.columns.length, 0);
    return {...entry, index, offset, shown: Math.min(entry.columns.length, Math.max(0, count - offset))};
  });
  const totalSteps = visual.rows.reduce((sum, row) => sum + row.columns.length, 0);
  const digitAt = (value, i) => String(value).at(-1 - i) ?? '';
  return <div className="premium-column-trace" dir="ltr" role="group" aria-label={a + ' × ' + b}>
    <div className="premium-column-grid" style={{'--trace-width': width}}>
      <span/>{places.map(i => <bdi className="trace-digit" key={i}>{digitAt(a, i)}</bdi>)}
      <span>×</span>{places.map(i => <bdi className="trace-digit" key={i}>{digitAt(b, i)}</bdi>)}
      <span className="trace-rule"/>
      {rowValues.map(({index, offset, columns, shown, amount}) => {
        const active = count > offset && count <= offset + columns.length;
        return <div className="multiplication-row" key={index}>
          {active && <><span/>{places.map(i => <span className="trace-annotation" data-column={i} key={i}>
            {i > index && i - index <= shown ? columns[i - index - 1]?.carry_out || '' : ''}
          </span>)}</>}
          <span>{index ? '+' : ''}</span>
          {places.map(i => <bdi className="trace-result" key={i}>
            {shown === columns.length ? digitAt(amount, i) : i < index && shown ? 0 : columns[i - index] && i - index < shown
              ? columns[i - index].digit : '□'}
          </bdi>)}
        </div>;
      })}
      {visual.result !== undefined && count > totalSteps && <>
        <span className="trace-rule"/><span>=</span>{places.map(i => <bdi className="trace-result" key={i}>{digitAt(visual.result, i)}</bdi>)}
      </>}
    </div>
  </div>;
}

export function NumeriaLessonVisual({ visual }) {
  switch (visual.kind) {
    case 'place_digits': return <PlaceTable visual={visual}/>;
    case 'number_cards': return <NumberCards values={visual.ordered || visual.values}/>;
    case 'number_line': return <NumberLine visual={visual}/>;
    case 'group_calculation':
    case 'array_grid':
    case 'area_grid': return <Groups visual={visual}/>;
    case 'fraction_pair':
    case 'fraction_line': return <Fractions visual={visual}/>;
    case 'hundred_grid': return <DecimalGrids visual={visual}/>;
    case 'multiplication_columns': return <MultiplicationColumns visual={visual}/>;
    default: return null;
  }
}
