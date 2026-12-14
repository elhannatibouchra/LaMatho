import { useEffect, useId, useRef, useState } from 'react';
import { api } from './api';
import { Icon, ShapeArt } from './art';
import { CompanionDock } from './companion';
import { useCoachDialogue } from './coach-dialogue';
import { useApp } from './context';
import { guides } from './guides-data';
import { manipulationState, NumeriaManipulation } from './numeria-activities';
import { Tiles } from './exercise-visual';
import { ReadButton, Text } from './ui';

const steps = ['guideDiscover', 'guideSee', 'guideExample', 'guideTry', 'guideCheck', 'guideRecap'];
const groupUnits = [100, 10, 1];

function BaseTen({ unit }) {
  const id = useId();
  return <svg className="base-ten" viewBox="0 0 104 104" aria-hidden="true">
    <defs><pattern id={id} width="10" height="10" patternUnits="userSpaceOnUse">
      <path d="M0 10V0H10" fill="none" stroke="#fff8dd" strokeWidth="1.4"/>
    </pattern></defs>
    <g transform={'translate(2 ' + (unit === 100 ? 2 : 46) + ')'}>
      <rect width={unit === 1 ? 10 : 100} height={unit === 100 ? 100 : 10} rx="2" fill={unit === 100 ? '#4f77df' : unit === 10 ? '#249b86' : '#c96432'}/>
      <rect width={unit === 1 ? 10 : 100} height={unit === 100 ? 100 : 10} rx="2" fill={'url(#' + id + ')'}/>
    </g>
  </svg>;
}

function Groups({ counts, interactive, add }) {
  const { t } = useApp();
  return <div className="group-board">
    <div className="group-places">{groupUnits.map((unit, index) => {
      const label = t(['hundred', 'ten', 'one'][index]);
      const art = <><strong>{label}</strong><BaseTen unit={unit}/><bdi>{counts[index]} × {unit}</bdi></>;
      return interactive
        ? <button key={unit} type="button" className="choice group-cell" aria-label={label} disabled={counts[index] >= 9} onClick={() => add(index)}>{art}</button>
        : <div className="group-cell" key={unit}>{art}</div>;
    })}</div>
    <output dir="ltr" className="model-result">{counts.map((n, index) => n * groupUnits[index]).join(' + ')} = {counts.reduce((total, n, index) => total + n * groupUnits[index], 0)}</output>
  </div>;
}

function Ruler({ count }) {
  const { t } = useApp();
  return <div className="ruler-board">
    <div className="ruler-bands" dir="ltr" aria-hidden="true">{Array.from({ length: 10 }, (_, index) =>
      <span key={index} data-filled={index < count}/>)}</div>
    <div className="ruler-ticks" dir="ltr" aria-hidden="true">{Array.from({ length: 11 }, (_, index) =>
      <bdi key={index}>{index * 10}</bdi>)}</div>
    <output dir="ltr" className="model-result">{count * 10} cm</output>
    <p>{t('gapCount')}</p>
  </div>;
}

export function LessonRecap({ courseId, guide }) {
  const { t, local } = useApp();
  const recap = (guide || guides[courseId])?.recap;
  if (!recap) return null;
  return <div className="lesson-recap">
    <strong>{t('guideRecap')}</strong><p><Text value={local(recap)}/></p><ReadButton text={local(recap)}/>
  </div>;
}

export function GuidedLesson({ course, onComplete, reviewing }) {
  const { t, local } = useApp();
  const [step, setStep] = useState(0);
  const [part, setPart] = useState(0);
  const [counts, setCounts] = useState([0, 0, 0]);
  const [ribbon, setRibbon] = useState(0);
  const [angle, setAngle] = useState(0);
  const [picked, setPicked] = useState('');
  const [verified, setVerified] = useState('');
  const [check, setCheck] = useState(null);
  const [activityResult, setActivityResult] = useState(null);
  const [history, setHistory] = useState(() => [course.manipulation?.initial]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [coachOpen, setCoachOpen] = useState(false);
  const heading = useRef(null);
  const dialogue = useCoachDialogue(course.id, step === 3 ? 'manipulation' : reviewing ? 'review' : step === 0 ? 'intro' : 'guide');
  useEffect(() => {
    if (step > 0) heading.current?.focus();
  }, [step]);
  const guide = course.guide || guides[course.id];
  const activity = history.at(-1);
  const state = activity ? manipulationState(guide.visual, activity) : null;
  const guidePayload = () => ({ choice: picked, state });
  let text = [guide.scenario, guide.see, guide.example[part], guide.task, guide.checked, guide.recap][step];
  text = (step === 0 ? local(course.intro) + ' ' : '') + local(text);

  const groupDone = counts.every((value, index) => value === [2, 1, 3][index]);
  const tileDone = picked === 'square' && angle !== 0;
  const didActivity = activity
    ? activityResult === true
    : { groups: groupDone, tiles: tileDone, ribbon: ribbon === 4 }[guide.visual];
  const isCorrect = course.guide ? Boolean(check?.correct) : verified === guide.correct;
  const stepDone = (step !== 2 || part === guide.example.length - 1) && (step !== 3 || didActivity) && (step !== 4 || isCorrect);

  function visual() {
    if (guide.visual === 'base10_trade' && step !== 3) return null;
    if (activity) return <NumeriaManipulation visual={guide.visual} state={activity} interactive={step === 3 && !busy}
      update={value => { setHistory(previous => [...previous, value]); setActivityResult(null); }}/>;
    if (guide.visual === 'groups') return <Groups
      counts={step === 3 ? counts : step === 2 ? [3, part === 0 ? 0 : 4, part < 2 ? 0 : 2] : [2, 0, 5]}
      interactive={step === 3} add={(index) => setCounts((previous) => previous.map((value, place) => value + Number(place === index)))}/>;
    if (guide.visual === 'ribbon') return <Ruler count={step === 3 ? ribbon : step === 2 ? [1, 3, 3][part] : 10}/>;
    return <Tiles angle={angle} labeled={step === 2}/>;
  }

  async function checkChoice() {
    if (!course.guide) {
      setVerified(picked);
      return;
    }
    setBusy(true);
    setError('');
    try {
      setCheck(await api('/courses/' + course.id + '/guide/check', 'POST', guidePayload()));
      setVerified(picked);
    } catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  async function checkActivity() {
    setBusy(true);
    setError('');
    try {
      const result = await api('/courses/' + course.id + '/guide/activity', 'POST', {state});
      setActivityResult(result.correct);
    } catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }
  async function next() {
    if (step < steps.length - 1) {
      dialogue.reset();
      setStep(step + 1);
      return;
    }
    setBusy(true);
    setError('');
    try { await onComplete(course.guide ? guidePayload() : undefined); }
    catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  return <article className="panel guide" aria-label={t('example')}>
    <ol className="guide-progress" aria-label={t('goals')}>{steps.map((key, index) => <li key={key} data-done={index < step} aria-current={index === step ? 'step' : undefined} title={t(key)}>
      <span>{index < step ? <Icon name="check" size={16}/> : <bdi>{index + 1}</bdi>}</span><small>{t(key)}</small>
    </li>)}</ol>
    <div className="guide-grid">
      <div className="guide-copy">
        <h2 ref={heading} tabIndex="-1">{t(steps[step])}</h2>
        <CompanionDock expression={dialogue.busy ? 'thinking' : dialogue.current?.question ? 'curious' : dialogue.current ? 'smile'
          : isCorrect || step === 5 ? 'celebrate' : verified ? 'encouraging' : step === 4 ? 'thinking' : 'happy'}
          expanded={coachOpen} toggle={() => setCoachOpen(open => !open)}
          actions={dialogue.actions} voiceActions={dialogue.voiceActions} scope={step + '/' + part} busy={dialogue.busy} disabled={dialogue.busy}
          response={dialogue.current} speech={dialogue.speech} sequence={dialogue.sequence} error={dialogue.error}>
          {!dialogue.current && step === 0 && <p>{t('coachWelcome')}</p>}
          {dialogue.panel}
        </CompanionDock>
        <p><Text value={text}/></p><ReadButton key={step + '/' + part} text={text}/>
        {step === 2 && <>
          <ol className="example-steps">{guide.example.slice(0, part + 1).map((item) => <li key={item.fr}><Text value={local(item)}/></li>)}</ol>
          {part < guide.example.length - 1 && <button className="button small cobalt" onClick={() => setPart(part + 1)}>{t('exampleStep')}</button>}
        </>}
        {step === 3 && <div className="activity-actions">
          {guide.visual === 'tiles' && <button className="button cobalt" onClick={() => { setAngle((angle + 45) % 180); setPicked(''); }}>{t('turnSquare')}</button>}
          {guide.visual === 'ribbon' && <button className="button cobalt" disabled={ribbon >= 10} onClick={() => setRibbon(ribbon + 1)}>{t('addRibbon')}</button>}
          {activity && <button className="button cobalt" disabled={busy} onClick={checkActivity}>{t('verifyActivity')}</button>}
          {activity && <button className="button ghost" disabled={busy || history.length < 2}
            onClick={() => { setHistory(history.slice(0, -1)); setCheck(null); setActivityResult(null); }}>{t('undoActivity')}</button>}
          {guide.visual !== 'tiles' && <button className="button ghost" disabled={busy} onClick={() => {
            setCounts([0, 0, 0]); setRibbon(0);
            if (activity) { setHistory([course.manipulation.initial]); setCheck(null); setActivityResult(null); }
          }}>{t('reset')}</button>}
          {didActivity && <strong role="status">{t('wellDone')}</strong>}
          {activityResult === false && <p role="status">{t('almost')} <Text value={local(guide.task)}/></p>}
        </div>}
      </div>
      <div className="guide-model">
        {step <= 3 && visual()}
        {step === 3 && guide.visual === 'tiles' && angle !== 0 && <div className="choice-grid figures">
          {['triangle', 'rhombus', 'square', 'rectangle'].map((shape, index) =>
            <button type="button" key={shape} className="choice" aria-label={t(shape + 'Figure')} aria-pressed={picked === shape} onClick={() => setPicked(shape)}>
              <ShapeArt figure={{ shape, turn: shape === 'square' ? angle : 0 }}/><bdi>{'ABCD'[index]}</bdi>
            </button>)}
          {picked && !tileDone && <p role="status" className="guide-feedback">{t('almost')} <Text value={local(guide.see)}/></p>}
        </div>}
        {step === 4 && <>
          <div className="choice-grid">{guide.options.map((option) =>
            <button type="button" className="choice" key={option} aria-pressed={picked === option} disabled={busy || isCorrect} onClick={() => {
              setPicked(option); setVerified(''); setCheck(null);
            }}><bdi dir="ltr">{option}</bdi></button>)}</div>
          <button className="button cobalt" disabled={busy || !guide.options.includes(picked) || isCorrect} onClick={checkChoice}>{t('verify')}</button>
          {verified && <p className="guide-feedback" role="status"><strong>{t(isCorrect ? 'wellDone' : 'almost')}</strong> <Text value={local(check?.explanation || guide.explain)}/></p>}
        </>}
        {step === 5 && visual()}
      </div>
    </div>
    <div className="guide-navigation">
      {step > 0 && <button className="button ghost" onClick={() => { dialogue.reset(); setStep(step - 1); }} disabled={busy || dialogue.busy}>{t('previous')}</button>}
      <button className="button primary" onClick={next} disabled={busy || dialogue.busy || !stepDone}>{t(step === 5 ? 'practiceLevels' : 'next')}</button>
    </div>
    {error && <p className="notice error" role="alert">{t(error, { defaultValue: t('unknownError') })}</p>}
  </article>;
}
