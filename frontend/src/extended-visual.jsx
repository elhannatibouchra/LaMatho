import { useEffect, useState } from 'react';
import { useApp } from './context';
import { mathLocale } from './premium-numeria';

const words = {
  length: ['Longueur', 'Length', 'الطول'], width: ['Largeur', 'Width', 'العرض'],
  tilt: ['Inclinaison', 'Tilt', 'الميل'], compare: ['Comparer', 'Compare', 'قارن'],
  trace: ['Tracer', 'Trace', 'تتبّع'], radius: ['Rayon', 'Radius', 'نصف القطر'],
  compass: ['Ouvrir et tracer au compas', 'Open and trace with the compass', 'افتح الفرجار وارسم'],
  turn: ['Faire tourner', 'Rotate', 'أدر الشكل'], net: ['Déplier', 'Unfold', 'افرد المجسم'],
  fold: ['Replier', 'Fold', 'اطو المجسم'], weights: ['Déplacer le poids', 'Move the weight', 'حرّك الثقل'],
  pour: ['Transvaser', 'Pour', 'انقل السائل'], advancing: ['Avancer', 'Move forward', 'تقدّم'],
  clock: ['Tourner les aiguilles', 'Move the hands', 'حرّك العقارب'],
  rows: ['Remplir une rangée', 'Fill a row', 'املأ صفاً'], split: ['Partager la grille', 'Split the grid', 'قسّم الشبكة'],
  build: ['Construire', 'Build', 'ابن الشكل'], identify: ['Repérer', 'Identify', 'حدّد'],
  square: ['Carré', 'Square', 'مربع'], circle: ['Cercle', 'Circle', 'دائرة'], disk: ['Disque', 'Disk', 'قرص'],
  rhombus: ['Losange', 'Rhombus', 'معين'], parallelogram: ['Parallélogramme', 'Parallelogram', 'متوازي أضلاع'],
};

export function extendedCourse(v) {
  if (v?.course && v.kind === 'extended') return v.course;
  if (v?.kind === 'shape_compare' || v?.kind === 'polygon_lengths' && v.shape !== 'square')
    return ['rhombus', 'parallelogram'].includes(v.shape) || /^(rhombus|para)_/.test(v.fact_id || '') ? 'G03' : 'G02';
  if (v?.kind === 'circle_disk') return 'G04';
  if (v?.kind === 'solid_model') return 'G05';
  if (v?.kind === 'unit_ladder' && v.units?.some(unit => unit === 'g' || unit === 'L' || unit === 'min'))
    return v.units.includes('g') ? 'M02' : v.units.includes('L') ? 'M03' : 'M04';
  if (v?.kind === 'clock_line') return 'M04';
  if (v?.kind === 'area_grid' && v.unit === 'cm') return 'M05';
  return null;
}

const colors = ['#3457a5', '#ae395c', '#2b7b74', '#8352a3'];
const point = ([x, y]) => `${x},${y}`;
const midpoint = ([x, y], [a, b]) => [(x + a) / 2, (y + b) / 2];
const hour = n => `${String(Math.floor(n / 60)).padStart(2, '0')}:${String(n % 60).padStart(2, '0')}`;

function Quadrilateral({v, course, step, tilt, size, other, compare, label}) {
  const rhombus = v.shape === 'rhombus' || /^rhombus|para_inclusion/.test(v.fact_id || '');
  const [length, width] = v.lengths || [8, rhombus ? 8 : 5];
  const a = length + size;
  const b = rhombus ? a : width + other;
  const scale = 136 / Math.max(a, b);
  const alpha = course === 'G02' ? Math.PI / 2 : (65 + tilt) * Math.PI / 180;
  const dx = Math.cos(alpha) * b * scale, dy = Math.sin(alpha) * b * scale;
  const x = (300 - a * scale - Math.abs(dx)) / 2 - Math.min(0, dx), y = (164 - dy) / 2;
  const corners = [[x, y + dy], [x + a * scale, y + dy], [x + a * scale + dx, y], [x + dx, y]];
  const cornersOn = course === 'G02' && (v.method === 'corners' || v.property === 'right_angles' || v.fact_id === 'rect_right');
  const parallel = v.method === 'rails' || v.method === 'opposite' || v.property === 'parallel_pairs' || /opposite|parallel/.test(v.fact_id || '');
  const ribbon = v.method === 'ribbon';
  const lengths = [a, b, a, b];
  if (ribbon) return <svg viewBox="0 0 300 164" aria-hidden="true">{lengths.map((n, i) => {
    const unit = 246 / (2 * (a + b)), start = 27 + lengths.slice(0, i).reduce((sum, k) => sum + k, 0) * unit;
    return <g key={i}><line x1={start} x2={start + n * unit} y1="87" y2="87" strokeWidth="10" stroke={colors[i]}/>
      <text x={start + n * unit / 2} y="69">{n}</text></g>;
  })}</svg>;
  return <svg viewBox="0 0 300 164" aria-hidden="true">
    {compare && <g transform="translate(13 12)">
      {course === 'G02' || v.fact_id === 'rhombus_square' ? <><rect width="31" height="31" className="extended-compare"/>
        <text x="16" y="47">{label('square')}</text></> :
        <polygon points={rhombus ? '13,0 53,0 40,25 0,25' : '9,0 34,0 25,23.3 0,23.3'} className="extended-compare"/>}
    </g>}
    <polygon points={corners.map(point).join(' ')} className="extended-fill"/>
    {corners.map((p, i) => {
      const q = corners[(i + 1) % 4], center = midpoint(p, q);
      return <g key={i}><line x1={p[0]} y1={p[1]} x2={q[0]} y2={q[1]}
        stroke={step > i ? colors[i] : parallel || v.method === 'pairs' ? colors[i % 2] : '#31566d'} strokeWidth={step > i ? 6 : 3}/>
        {cornersOn && <path d={`M${p[0]},${p[1] + (i < 2 ? -10 : 10)}h${i === 0 || i === 3 ? 10 : -10}v${i < 2 ? 10 : -10}`} className="extended-mark"/>}
        <circle cx={p[0]} cy={p[1]} r="4" fill="#263c50"/>
        {v.lengths && <text x={center[0] + (i % 2 ? i === 1 ? 17 : -17 : 0)} y={center[1] + (i % 2 ? 3 : i === 0 ? 16 : -8)}>{lengths[i]} {v.unit}</text>}
      </g>;
    })}
  </svg>;
}

function CircleBoard({v, step, size, compare, label}) {
  const radius = v.radius ?? (v.diameter ? v.diameter / 2 : 5);
  const r = Math.min(65, 44 + size * 4);
  const cx = compare ? 81 : 150, cy = 79;
  const markRadius = Boolean(v.radius || v.method === 'compass' || v.fact_id === 'radius_def' || step);
  const markDiameter = Boolean(v.diameter || v.method === 'fold' || v.fact_id === 'diameter_def');
  const filled = v.fact_id?.startsWith('disk') || v.fact_id === 'circle_boundary_disk' || compare;
  return <svg viewBox="0 0 300 164" aria-hidden="true">
    <circle cx={cx} cy={cy} r={r} fill={filled && !compare ? '#bde5fc' : 'none'} stroke="#31566d" strokeWidth="3"/>
    {step > 0 && <circle cx={cx} cy={cy} r={r} fill="none" stroke="#ae395c" strokeWidth="4" pathLength="100" strokeDasharray="100" className="extended-circle-trace"/>}
    {compare && <><circle cx="220" cy={cy} r={r} className="extended-compare"/>
      <text x={cx} y="157">{label('circle')}</text><text x="220" y="157">{label('disk')}</text></>}
    {step > 0 && <path d={`M${cx} ${cy}L${cx + r / 2} ${cy - r + 8}L${cx + r} ${cy}`} className="extended-mark"/>}
    {markDiameter && <line x1={cx - r} y1={cy} x2={cx + r} y2={cy} stroke="#2b7b74" strokeWidth="4"/>}
    {markRadius && <line x1={cx} y1={cy} x2={cx + r} y2={cy} stroke="#ae395c" strokeWidth="4"/>}
    <circle cx={cx} cy={cy} r="4" fill="#263c50"/>
    {v.radius && <text x={cx + 26} y={cy + 20}>{radius + size} {v.unit}</text>}
    {v.diameter && !v.radius && <text x={cx} y={cy + 20}>{2 * (radius + size)} {v.unit}</text>}
  </svg>;
}

const solidVertices = [[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1],
  [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]];
const cubeFaces = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]];
const pyramidFaces = [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]];

function Solids({v, tilt, step, net}) {
  const pyramid = v.shape === 'square_pyramid';
  const count = v.count || 1;
  const faces = pyramid ? pyramidFaces : cubeFaces;
  const vertices = pyramid ? [...solidVertices.slice(0, 4), [0, 1.55, 0]] : solidVertices;
  const angle = (27 + (v.angle || 0) + tilt) * Math.PI / 180;
  const scale = count === 1 ? 40 : 27;
  return <svg viewBox="0 0 300 164" aria-hidden="true">{Array.from({length: count}, (_, index) => {
    const center = 300 * (index + 0.5) / count;
    if (net || v.method === 'net') {
      const size = count === 1 ? 30 : 17;
      return <g key={index} transform={`translate(${center - size / 2} ${81 - size / 2}) scale(${size})`}>
        {[[0, 0], [-1, 0], [1, 0], [0, -1], [0, 1], ...(pyramid ? [] : [[0, 2]])].map(([x, y], i) => {
          const fill = i <= step ? '#88c7ee' : '#d9edfa';
          if (pyramid && i) return <polygon key={i} points="0,0 1,0 0.5,-1" transform={`rotate(${[0, -90, 90, 0, 180][i]} 0.5 0.5)`} fill={fill} stroke="#31566d" strokeWidth=".05"/>;
          return <rect key={i} x={x} y={y} width="1" height="1" fill={fill} stroke="#31566d" strokeWidth=".05"/>;
        })}
      </g>;
    }
    const coords = vertices.map(([x, y, z]) => {
      const depth = -x * Math.sin(angle) + z * Math.cos(angle);
      return [center + scale * (x * Math.cos(angle) + z * Math.sin(angle)), 81 - scale * (y + depth * .42), depth - y * .42];
    });
    const ordered = faces.map((face, i) => ({face, i, depth: face.reduce((s, j) => s + coords[j][2], 0) / face.length}))
      .sort((a, b) => a.depth - b.depth);
    return <g key={index}>{ordered.map(({face, i}) => <polygon key={i} points={face.map(j => point(coords[j].slice(0, 2))).join(' ')}
      fill={step > i || v.method === 'layers' && i === 0 ? colors[i % 4] : '#abd7f2'} fillOpacity=".72" stroke="#31566d" strokeWidth={v.property === 'edges' ? 3 : 2}/>)}
      {(v.property === 'vertices' || step > 0) && coords.map(([x, y], j) => <circle key={j} cx={x} cy={y} r="4" fill="#263c50"/>)}</g>;
  })}</svg>;
}

function UnitBoard({v, course, step}) {
  const part = Math.min(step, 5) / 5;
  const y = 7 * (1 - part);
  const converted = v.value_after !== undefined && step >= 5;
  const grouped = ['factor', 'reverse', 'relation', 'ladder'].includes(v.method);
  const larger = v.value_before > v.value_after ? v.to : v.from;
  const smaller = larger === v.from ? v.to : v.from;
  const magnitude = v.value_before > v.value_after ? v.value_before / v.value_after : v.factor;
  const values = <div className="extended-values" dir="ltr"><bdi>{v.value_before} {v.from}</bdi><span>→</span>
    <bdi>{converted ? v.value_after : '□'} {v.to}</bdi></div>;
  if (grouped) return <>{values}<div className="extended-values" dir="ltr">
    {(v.method === 'reverse' ? [...v.units].reverse() : v.units).map(unit => <bdi key={unit}>{unit}</bdi>)}
    <bdi>1 {larger} = {magnitude} {smaller}</bdi></div></>;
  return <>{course === 'M02' ? <svg viewBox="0 0 300 130" aria-hidden="true">
    <path d="M150 61L104 120H196Z" fill="#85bbb1"/><line x1="53" y1={61 + y} x2="247" y2={61 - y} className="extended-beam"/>
    {[59, 241].map((x, i) => <g key={x} transform={`translate(${x} ${i ? -y : y})`}>
      <path d="M0 61l-31 27h62z" className="extended-mark"/><path d="M-35 88h70l-12 12h-46z" className="extended-compare"/>
      {(i === 0 || step > 0) && <rect x="-15" y="67" width="30" height="20" rx="5" fill={colors[i]}/>}
    </g>)}
  </svg> : <svg viewBox="0 0 300 130" aria-hidden="true">
    {[75, 220].map((x, i) => {
      const height = 75 * (i ? part : 1 - part);
      return <g key={x} transform={`translate(${x} 0)`}>
        <rect x="-31" y={106 - height} width="62" height={height} fill="#7ac9ed"/>
        <path d="M-32 20v87h64V20M15 39h17m-17 19h17m-17 19h17" className="extended-mark"/>
      </g>;
    })}
  </svg>}
  {values}</>;
}

function ClockBoard({v, step}) {
  const part = Math.min(step, 5) / 5;
  const [start, end] = v.points || [0, 60];
  const secondUnit = [v.from, v.to].includes('s') && ![v.from, v.to].includes('h');
  const minute = v.points ? start + Math.round((end - start) * part) : secondUnit ? part : 60 * part;
  const milestones = v.points ? Array.from({length: Math.floor(end / 60) - Math.floor(start / 60)},
    (_, i) => (Math.floor(start / 60) + i + 1) * 60).filter(x => x < end) : [];
  return <><svg viewBox="0 0 300 157" aria-hidden="true">
    <circle cx="150" cy="75" r="62" className="extended-fill" stroke="#31566d" strokeWidth="2"/>
    {Array.from({length: 12}, (_, i) => <text key={i} x={150 + 50 * Math.sin(i * Math.PI / 6)}
      y={79 - 50 * Math.cos(i * Math.PI / 6)}>{i || 12}</text>)}
    <path d="M150 75V43" className="extended-beam" transform={`rotate(${minute / 2} 150 75)`}/>
    <path d="M150 75V29" className="extended-mark" transform={`rotate(${minute * 6} 150 75)`}/>
    {secondUnit && <path d="M150 75V23" stroke="#ae395c" strokeWidth="2" transform={`rotate(${part * 360} 150 75)`}/>}
    <circle cx="150" cy="75" r="4" fill="#263c50"/>
  </svg><div className="extended-values" dir="ltr">
    {v.points ? <><bdi>{hour(start)}</bdi><progress max="5" value={Math.min(step, 5)} aria-label={hour(minute)}/><bdi>{hour(end)}</bdi></> :
      <><bdi>{v.value_before} {v.from}</bdi><span>→</span><bdi>{step >= 5 && v.value_after !== undefined ? v.value_after : '□'} {v.to}</bdi></>}
  </div>{v.points && (step || v.method === 'jumps') ? <div className="extended-values" dir="ltr">
    {(v.method === 'minutes' ? [minute] : [start, ...milestones, end]).map(n => <bdi key={n}>{v.method === 'minutes' ? `${n} min` : hour(n)}</bdi>)}
  </div> : null}</>;
}

function AreaBoard({v, step, compare}) {
  const [w, h] = [v.length, v.width];
  const cell = Math.min(245 / w, 112 / h);
  const x = 150 - cell * w / 2, y = 80 - cell * h / 2;
  const filled = Math.min(h, step);
  const split = Math.ceil(w / 2);
  return <svg viewBox="0 0 300 164" aria-hidden="true">
    <rect x={x} y={y} width={w * cell} height={h * cell} className="extended-fill"/>
    <rect x={x} y={y} width={w * cell} height={filled * cell} fill="#82c7b6"/>
    {compare && <rect x={x + split * cell} y={y} width={(w - split) * cell} height={h * cell} fill="#f6c67d"/>}
    {Array.from({length: w + 1}, (_, i) => <line key={`x${i}`} x1={x + i * cell} x2={x + i * cell} y1={y} y2={y + h * cell} stroke="#416577"/>)}
    {Array.from({length: h + 1}, (_, i) => <line key={`y${i}`} x1={x} x2={x + w * cell} y1={y + i * cell} y2={y + i * cell} stroke="#416577"/>)}
    <text x="150" y={y - 7}>{w} {v.unit}</text><text x={Math.max(14, x - 16)} y="85">{h}</text>
  </svg>;
}

function Range({label, value, max, min = 0, change}) {
  return <label>{label}<input type="range" min={min} max={max} value={value} onChange={e => change(Number(e.target.value))}/></label>;
}

export function ExtendedVisual({visual, stage, onAction, onCue, narrated = false, scene, interactive = false}) {
  const {locale, local} = useApp();
  const course = extendedCourse(visual);
  const label = k => words[k][['fr', 'en', 'ar'].indexOf(locale)] || words[k][0];
  const [step, setStep] = useState(visual.settled ? course === 'M05' ? visual.width : 5 : 0);
  const [tilt, setTilt] = useState(0);
  const [size, setSize] = useState(0);
  const [other, setOther] = useState(0);
  const [compare, setCompare] = useState(false);
  const [net, setNet] = useState(false);
  const action = stage?.action?.kind;
  const [done, setDone] = useState(false);
  const canAct = interactive || Boolean(action && onAction);
  const equation = stage && (!action || done) && mathLocale(stage.equation, locale);
  const cue = stage && [local(stage.text), equation].filter(Boolean).join('. ');
  useEffect(() => { if (cue) onCue?.(cue); }, [onCue, cue]);
  function complete() {
    if (!done) { setDone(true); onAction?.(); }
  }
  function advance() {
    const limit = action === 'trace_sides' ? 4 : action === 'fill_grid' ? visual.width : ['M02', 'M03', 'M04'].includes(course) ? 5 : 1;
    const next = step >= limit ? 0 : step + 1;
    setStep(next);
    if (next >= limit) complete();
  }
  const name = {G02: action === 'trace_sides' ? 'trace' : 'build', G03: action === 'trace_sides' ? 'trace' : 'build',
    G04: 'compass', G05: 'identify', M02: 'weights', M03: 'pour', M04: 'advancing', M05: 'rows'}[course];
  const board = course === 'G02' || course === 'G03' ? <Quadrilateral v={visual} {...{course, step, tilt, size, other, compare, label}}/> :
    course === 'G04' ? <CircleBoard v={visual} {...{step, size, compare, label}}/> :
    course === 'G05' ? <Solids v={visual} {...{tilt, step, net}}/> :
    course === 'M04' ? <ClockBoard v={visual} step={step}/> : course === 'M05' ? <AreaBoard v={visual} step={step} compare={compare || visual.method === 'split'}/> :
    <UnitBoard v={visual} course={course} step={step}/>;
  const button = (key, run) => <button type="button" className="button small ghost" onClick={run}>{label(key)}</button>;
  return <div className="lesson-stage extended-stage" data-course-model={course} data-action={action}>
    {!scene && stage && <p className={narrated ? 'coach-caption' : undefined}>{local(stage.text)}</p>}
    <div className="extended-board" dir="ltr">{board}</div>
    {canAct && <div className="extended-controls">
      {button(name, advance)}
      {course === 'G02' && !visual.lengths && <><Range label={label('length')} value={size} max={5} change={setSize}/>
        <Range label={label('width')} value={other} max={5} change={setOther}/></>}
      {course === 'G03' && <Range label={label('tilt')} min={-30} max={30} value={tilt} change={setTilt}/>}
      {course === 'G04' && !visual.radius && !visual.diameter && <Range label={label('radius')} value={size} max={5} change={setSize}/>}
      {course === 'G05' && <><Range label={label('turn')} min={-180} max={180} value={tilt} change={setTilt}/>
        {button(net ? 'fold' : 'net', () => setNet(!net))}</>}
      {course === 'M04' && <Range label={label('clock')} value={step} max={5} change={n => {setStep(n); if (n === 5) complete();}}/>}
      {['G02', 'G03', 'G04', 'M05'].includes(course) && button(course === 'M05' ? 'split' : 'compare', () => setCompare(!compare))}
    </div>}
    {equation && <output dir="ltr" className="model-result">{equation}</output>}
  </div>;
}
