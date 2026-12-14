import { useState } from 'react';
import { Icon, ShapeArt } from './art';
import { useApp } from './context';
import { NumeriaExerciseVisual } from './numeria-activities';
import { PremiumActionStage, PremiumVisual } from './premium-visual';
import { BaseTenScene, DecimalPlaces, GroupScene, RulerScene, SquareScene, WholePlaces } from './lesson-illustrations';
import { mathLocale, NumeriaLessonVisual } from './premium-numeria';
import { ReadButton, Text } from './ui';
import { ExtendedVisual, extendedCourse } from './extended-visual';

export function LessonStage({ stage, interactive = false, onAction, scene, onCue, narrated = false }) {
  const { local, t, locale } = useApp();
  const [turn, setTurn] = useState(0);
  const [exchanged, setExchanged] = useState(false);
  if (extendedCourse(stage.visual)) return <ExtendedVisual visual={stage.visual}
    {...{stage, interactive, onAction, scene, onCue, narrated}}/>;
  if (stage.action && onAction) return <PremiumActionStage stage={stage} onAction={onAction} scene={scene} onCue={onCue}/>;
  const rotation = stage.visual?.kind === 'turn_square';
  const visual = rotation ? {...stage.visual, angle: stage.visual.angle + turn} : stage.visual;
  const exchange = visual?.exchange;
  const bundle = exchange && (exchange.operation === 'add' ? exchanged : !exchanged);
  const equation = mathLocale(stage.equation, locale);
  const verification = mathLocale(stage.verification, locale);
  let illustration = <ExerciseVisual interaction={visual}/>;
  if (scene) {
    switch (visual?.kind) {
      case 'place_digits': illustration = <WholePlaces visual={visual}/>; break;
      case 'turn_square': illustration = <SquareScene visual={visual}/>; break;
      case 'group_calculation': case 'array_grid': case 'area_grid': illustration = <GroupScene visual={visual}/>; break;
      case 'hundred_grid': case 'decimal_columns':
        if (visual.hundredths) illustration = <DecimalPlaces visual={visual}/>;
        break;
    }
  }
  return <div className="lesson-stage">
    {!scene && <p className={narrated ? 'coach-caption' : undefined}><Text value={local(stage.text)}/></p>}
    {illustration}
    {scene && <BaseTenScene visual={visual}/>}
    {scene?.opening.length > 0 && visual?.kind === 'unit_ladder' && <RulerScene/>}
    {interactive && rotation && <button type="button" className="button small ghost"
      onClick={() => setTurn((turn + 45) % 180)}>{t('turnSquare')}</button>}
    {exchange && <>
      <div className="pilot-tokens" dir="ltr" aria-hidden="true">
        {bundle && <span className="pilot-bundle">10</span>}
        {Array.from({length: exchanged ? exchange.after : exchange.before}, (_, index) => <span key={index}/>)}
      </div>
      <p aria-live="polite">{t('pilotTokens', {n: exchanged ? exchange.after : exchange.before})}{bundle && ' + 10'}</p>
      {interactive && <button type="button" className="button small ghost" onClick={() => setExchanged(!exchanged)}>
        {t(exchanged ? 'undoActivity' : 'pilotExchange')}
      </button>}
    </>}
    {equation && <output dir="ltr" className="model-result">{equation}</output>}
    {verification && <bdi dir="ltr" className="model-result">{verification}</bdi>}
    {!scene && !narrated && <ReadButton text={[local(stage.text), equation, verification].filter(Boolean).join('. ')}/>}
  </div>;
}

export function Tiles({ angle, labeled = false }) {
  return <div className="tile-board" dir="ltr">
    <ShapeArt figure={{ shape: 'square', turn: angle }} angles/>
    {labeled && <bdi>5 cm</bdi>}
  </div>;
}

export function ExerciseVisual({ interaction }) {
  if (extendedCourse(interaction)) return <ExtendedVisual key={JSON.stringify(interaction)} visual={interaction}/>;
  if (interaction?.trace_version === 2 || interaction?.kind?.startsWith('teaching_') || interaction?.kind === 'polygon_lengths')
    return <PremiumVisual visual={interaction}/>;
  if (interaction?.kind === 'turn_square') return <Tiles angle={interaction.angle}/>;
  if (interaction?.kind === 'pilot_jump') return <div className="unit-path" dir="ltr">
    <bdi>{interaction.start}</bdi><bdi>+{interaction.jump}</bdi><Icon name="right" size={22}/><bdi>{interaction.finish}</bdi>
  </div>;
  if (interaction?.kind === 'unit_ladder') return <div className="pilot-unit-ladder" dir="ltr">
    {interaction.units.map(unit => <bdi key={unit} data-from={unit === interaction.from} data-to={unit === interaction.to}>{unit}</bdi>)}
  </div>;
  if (interaction?.kind === 'square_side') return <div className="exercise-model"><Tiles angle={0}/><bdi dir="ltr">{interaction.side} cm</bdi></div>;
  if (['place_digits', 'number_cards', 'number_line', 'array_grid', 'area_grid', 'group_calculation',
    'fraction_line', 'hundred_grid', 'multiplication_columns'].includes(interaction?.kind) ||
      (interaction?.kind === 'fraction_pair' && !interaction.representation))
    return <NumeriaLessonVisual visual={interaction}/>;
  if (interaction?.kind === 'length_units') return <div className="unit-path" dir="ltr">
    <bdi>{interaction.amount} {interaction.from_unit}</bdi><Icon name="right" size={22}/><bdi>□ {interaction.to_unit}</bdi>
  </div>;
  if (interaction?.kind === 'choose_numbers' && interaction.representation) {
    const values = interaction.values.map(Number).sort((a, b) => a - b);
    if (interaction.representation === 'number_line') return <div className="coach-order-line" dir="ltr" aria-hidden="true">
      {values.map(value => <bdi key={value} style={{left: ((value - values[0]) / (values.at(-1) - values[0])) * 100 + '%'}}>{value}</bdi>)}
    </div>;
    return <p className="model-result" dir="ltr">{values.join(' < ')}</p>;
  }
  return interaction ? <NumeriaExerciseVisual interaction={interaction}/> : null;
}
