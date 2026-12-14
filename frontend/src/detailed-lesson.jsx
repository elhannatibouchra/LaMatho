import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from './api';
import { playEffects, unlockAudio } from './audio';
import { useCoachDialogue } from './coach-dialogue';
import { CompanionDock } from './companion';
import { useApp } from './context';
import { ExerciseVisual, LessonStage } from './exercise-visual';
import { LearningAnswer } from './learning-answer';
import { LessonControls, useLessonNarration } from './lesson-narration';
import { columnQuantities, lessonFrames } from './lesson-scene';
import { mathLocale } from './premium-numeria';
import { ErrorMessage, Loading, Text } from './ui';
import { encouragementKey } from './voice-style';

function Concept({ course, concept, record, next, previous, fromEnd, menuPath, subtitles, setSubtitles, follow, mastered, visited, visit }) {
  const { local, t, locale, prefs } = useApp();
  const frames = lessonFrames(concept);
  const [step, setStep] = useState(fromEnd ? frames.length - 1 : 0);
  const [revision, setRevision] = useState(0);
  const [actionCue, setActionCue] = useState(null);
  const [performed, setPerformed] = useState(false);
  const [answer, setAnswer] = useState('');
  const [outcome, setOutcome] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [open, setOpen] = useState(false);
  const pendingChime = useRef(false);
  const chime = useCallback(() => {
    if (!pendingChime.current) return;
    pendingChime.current = false;
    playEffects(['correct'], prefs);
  }, [prefs]);
  const frame = frames[step];
  useEffect(() => { visit(concept.id, step); }, [concept.id, step, visit]);
  const practicing = frame.kind === 'practice';
  const stage = practicing ? null : frame;
  const sceneId = `${frame.id}/${revision}`;
  const updateCue = useCallback(text => setActionCue({sceneId, text}), [sceneId]);
  const companion = useCoachDialogue(course, stage?.action ? 'manipulation' : 'guide', null, null, concept.id,
    {step, completed: Boolean(stage?.action && performed)});
  const board = useRef(null);
  const suggestion = companion.current?.action;
  const activeAction = suggestion?.course === course && suggestion.card === concept.id && suggestion.step === step
    && ['highlight', 'show_animation', 'recommend_manipulation'].includes(suggestion.kind) ? suggestion.kind : '';
  useEffect(() => {
    if (!activeAction || prefs.reduced || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const target = board.current?.querySelector('.scene-direct-target, output, svg') || board.current;
    const animation = target?.animate([{opacity: .6}, {opacity: 1}], {duration: 430, easing: 'ease-out'});
    return () => animation?.cancel();
  }, [activeAction, suggestion, prefs.reduced]);
  const quantities = columnQuantities(stage?.visual, true);
  const resultUnits = quantities?.rows.length === 1 ? quantities.rows[0] : null;
  const settled = [local(stage?.text), resultUnits && t('lessonTensAndOnes', {tens: resultUnits[0], ones: resultUnits[1]}),
    mathLocale(stage?.equation, locale), mathLocale(stage?.verification, locale)].filter(Boolean);
  const feedback = local(outcome?.feedback);
  const recap = local(outcome?.recap);
  const ruler = stage?.opening.length > 0 && stage.visual.kind === 'unit_ladder' && course === 'M01';
  const cueStage = stage?.action ? (actionCue?.sceneId === sceneId && actionCue.text) : settled.join('. ');
  const encouragement = outcome?.correct && t(encouragementKey(course + concept.id));
  const transcript = (practicing ? [
    concept.recall && t('finiteRecall'), local(frame.practice.question), encouragement, feedback, recap !== feedback && recap,
  ] : cueStage ? [...stage.opening.map(local), ruler && t('lessonRulerVoice'), cueStage] : []).filter(Boolean);
  const narration = useLessonNarration(transcript.join(' '), sceneId, follow, chime);

  function reward() {
    pendingChime.current = true;
    if (!follow.current) Promise.resolve(unlockAudio()).then(chime);
  }

  async function check(event) {
    event.preventDefault();
    if (busy || !answer.trim()) return;
    unlockAudio();
    setBusy(true);
    setError('');
    try {
      const attempt = await api('/courses/' + course + '/pedagogy/' + concept.id + '/check', 'POST', {response: answer});
      setOutcome(attempt);
      if (attempt.correct) { record(concept.id); reward(); }
    } catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  function move(position) {
    pendingChime.current = false;
    setStep(position);
    setPerformed(false);
  }

  return <>
    <LessonControls menuPath={menuPath} index={step} length={frames.length} course={course} visited={visited} mastered={mastered}
      previous={step ? () => move(step - 1) : previous}
      next={practicing ? next : stage.action && !performed ? null : () => move(step + 1)}
      narration={narration} replay={() => { pendingChime.current = false; follow.current = true; setPerformed(false); setRevision(value => value + 1); }}
      subtitles={subtitles} setSubtitles={setSubtitles}/>
    {narration.error && <p className="lesson-audio-status" role="status">{t(narration.error)}</p>}
    <div className="lesson-scene-grid" data-success={practicing ? Boolean(outcome?.correct) : performed}>
      <div className="premium-task lesson-scene-board">
        <h3>{local(concept.title)}{concept.label && <> · <bdi dir="ltr">{concept.label}</bdi></>}</h3>
        <div className="lesson-visual-frame" ref={board} key={sceneId} data-frame={frame.kind} data-visual={stage?.visual.kind} data-coach-focus={activeAction || undefined}>
          {practicing ? <form onSubmit={check}>
            {concept.recall && <p>{t('finiteRecall')}</p>}
            <p><Text value={local(frame.practice.question)}/></p>
            <ExerciseVisual interaction={frame.practice.interaction}/>
            <LearningAnswer question={frame.practice} value={answer} setValue={setAnswer} disabled={busy || outcome?.correct}/>
            {outcome && <strong role="status">{encouragement || t('almost')}</strong>}
          </form> : <LessonStage stage={stage} scene={frame} interactive onCue={updateCue} onAction={() => {
            if (performed) return;
            setPerformed(true);
            reward();
          }}/>}
        </div>
        {subtitles && <div className="lesson-captions" aria-label={t('lessonSubtitles')}>
          {transcript.map((line, index) => <p key={index}><Text value={line}/></p>)}
        </div>}
        <ErrorMessage code={error}/>
      </div>
      <CompanionDock premium expression={companion.busy ? 'thinking' : (practicing ? outcome?.correct : performed) ? 'celebrate' : 'happy'}
        expanded={open} toggle={() => setOpen(value => !value)}
        actions={companion.actions} voiceActions={companion.voiceActions} scope={sceneId}
        busy={companion.busy} disabled={companion.busy} onEngage={narration.interrupt}
        response={companion.current} speech={companion.speech} sequence={companion.sequence} error={companion.error}>
        {companion.panel}
      </CompanionDock>
    </div>
  </>;
}

export function DetailedLesson({ course, mastered, firstLevel, exercisesPath, menuPath }) {
  const { t, local } = useApp();
  const [level, setLevel] = useState(firstLevel);
  const [bonus, setBonus] = useState(false);
  const [selected, setSelected] = useState('');
  const [visits, setVisits] = useState({});
  const visit = useCallback((card, step) => setVisits(previous => {
    const stops = previous[card] || [];
    return stops.includes(step) ? previous : {...previous, [card]: [...stops, step]};
  }), []);
  const [fromEnd, setFromEnd] = useState(false);
  const [subtitles, setSubtitles] = useState(false);
  const follow = useRef(false);
  const [lesson, setLesson] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    setLesson(null);
    setError('');
    api('/courses/' + course.id + '/pedagogy/' + level).then(result => {
      if (!active) return;
      const cards = bonus ? result.concepts.filter(card => result.bonus_required.includes(card.id)) : result.concepts;
      const checked = bonus ? result.bonus_checked : result.checked;
      setFromEnd(false);
      setSelected((cards.find(card => !checked.includes(card.id)) || cards[0])?.id || '');
      setLesson(result);
    }, failure => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [course.id, level, bonus]);

  const cards = lesson ? (bonus ? lesson.concepts.filter(card => lesson.bonus_required.includes(card.id)) : lesson.concepts) : [];
  const index = cards.findIndex(card => card.id === selected);
  const need = lesson && (bonus ? lesson.bonus_required : lesson.required);
  const checked = lesson && (bonus ? lesson.bonus_checked : lesson.checked);
  const prepared = lesson && need.filter(id => checked.includes(id)).length;
  function choose(id, atEnd = false) {
    setFromEnd(atEnd);
    setSelected(id);
  }
  function record(id) {
    setLesson(previous => ({...previous,
      checked: [...new Set([...previous.checked, id])], bonus_checked: [...new Set([...previous.bonus_checked, id])]}));
  }
  return <section className="pilot-lesson premium-lesson immersive-lesson" aria-label={t('premiumLesson')}>
    <div className="lesson-setup">
      {bonus && <h2>{t('prepareChallenge')}</h2>}
      <div className="premium-lesson-nav">
        <label>{t('pilotDifficulty')} <select aria-label={t('pilotDifficulty')} value={level} onChange={event => {
          setLesson(null); setBonus(false); setLevel(Number(event.target.value));
        }}>
          {course.levels.map(entry => <option key={entry.level} value={entry.level}>{local(entry.label)}</option>)}
        </select></label>
        {lesson && <label>{t('lessonConcept')} <select aria-label={t('lessonConcept')} value={selected} onChange={event => choose(event.target.value)}>
          {cards.map(card => <option key={card.id} value={card.id}>
            {(checked.includes(card.id) ? '✓ ' : '') + (card.label || local(card.title)) +
              (card.qualifier ? ' · ' + local(card.qualifier) : '')}
          </option>)}
        </select></label>}
        {mastered >= 1 && <button type="button" className="button small ghost" onClick={() => {
          setLesson(null);
          if (bonus) { setBonus(false); setLevel(firstLevel); } else { setBonus(true); setLevel(3); }
        }}>{t(bonus ? 'reviewGuide' : 'prepareChallenge')}</button>}
      </div>
    </div>
    {!lesson && !error && <Loading/>}
    {lesson && <>
      {index >= 0 && <Concept key={`${level}/${bonus}/${selected}`} course={course.id} concept={cards[index]} record={record} mastered={checked.includes(selected)}
        visited={visits[selected] || []} visit={visit}
        menuPath={menuPath} subtitles={subtitles} setSubtitles={setSubtitles} follow={follow} fromEnd={fromEnd}
        previous={index > 0 ? () => choose(cards[index - 1].id, true) : null}
        next={index + 1 < cards.length ? () => choose(cards[index + 1].id) : null}/>}
      <div className="lesson-exits">
        <label><span>{t('lessonCompletedChecks')} <bdi dir="ltr">{prepared} / {need.length}</bdi></span>
          <progress value={prepared} max={need.length || 1}/></label>
        {Object.keys(lesson.units).length > 0 && <details>
          <summary>{t('unitDefinitions')}</summary>
          <dl className="pilot-unit-list">{Object.entries(lesson.units).map(([unit, note]) =>
            <div key={unit}><dt><bdi>{unit}</bdi></dt><dd>{local(note)}</dd></div>)}
          </dl>
        </details>}
        <Link className="button ghost" to={exercisesPath}>{t('goToExercises')}</Link>
      </div>
    </>}
    <ErrorMessage code={error}/>
  </section>;
}
