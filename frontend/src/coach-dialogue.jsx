import { useContext, useEffect, useMemo, useRef, useState } from 'react';
import { api } from './api';
import { CoachPage, CompanionDock } from './companion';
import { coachSequence } from './coach-sequence';
import { useApp } from './context';
import { ShapeArt, Icon } from './art';
import { ExerciseVisual, LessonStage } from './exercise-visual';
import { LearningAnswer } from './learning-answer';
import { spokenLesson } from './lesson-narration';
import { mathLocale } from './premium-numeria';
import { encouragementKey } from './voice-style';
import { ErrorMessage, ReadButton, Text } from './ui';

export function WorkedExample({ example, narrated = false }) {
  const { local, t } = useApp();
  return <div className="lesson-recap">
    <strong>{t('coachExample')}</strong>
    <p><Text value={local(example.question)}/></p>
    <ExerciseVisual interaction={example.interaction}/>
    {example.figures?.[example.solution_choice] && <div className="coach-figures" aria-label={t('squareFigure')}>
      {Object.entries(example.figures).map(([key, figure]) => <div key={key} className={'choice' + (key === example.solution_choice ? ' coach-figure-solution' : '')}>
        <ShapeArt figure={figure}/>{key === example.solution_choice && <Icon name="check" size={18}/>}
      </div>)}
    </div>}
    <p className={narrated ? 'coach-caption' : undefined}><Text value={local(example.explanation)}/></p>
    {!narrated && <ReadButton text={local(example.question) + ' ' + local(example.explanation)}/>}
    {example.steps?.length > 0 && <details>
      <summary>{t('coachSteps')}</summary>
      {example.steps.map((stage, index) => <LessonStage key={index} stage={stage} interactive narrated={narrated}/>)}
    </details>}
  </div>;
}

export function useCoachDialogue(courseId, phase, sessionId, exerciseId, conceptId, frame) {
  const { t, local, locale } = useApp();
  const [current, setCurrent] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const revision = useRef(0);
  const requesting = useRef(false);
  const pending = useRef(null);
  const path = '/courses/' + courseId + '/companion';
  const scope = sessionId ? {phase, session_id: sessionId} : {phase};

  function reset() {
    revision.current++;
    pending.current?.abort();
    requesting.current = false;
    setCurrent(null);
    setBusy(false);
    setError('');
  }

  useEffect(() => {
    reset();
    return () => { revision.current++; pending.current?.abort(); };
  }, [courseId, phase, sessionId, exerciseId, conceptId, frame?.step, frame?.completed, locale]);

  async function request(intent) {
    if (requesting.current) return;
    requesting.current = true;
    const controller = new AbortController();
    pending.current = controller;
    const ticket = revision.current;
    setBusy(true);
    setError('');
    try {
      const reply = await api(path, 'POST', {...scope, exercise_id: exerciseId, concept_id: conceptId, frame, locale,
        intent: intent === 'confused' ? 'explain' : intent}, controller.signal);
      if (ticket === revision.current) setCurrent(reply);
    } catch (failure) { if (ticket === revision.current) setError(failure.message); }
    finally {
      if (ticket === revision.current) { requesting.current = false; setBusy(false); }
    }
  }

  const available = phase === 'play' ? ['hint', 'explain', 'example', 'another', 'confused', 'question', 'steps', 'why']
    : phase === 'result' ? ['question', 'example', 'summary']
      : [...(frame ? ['step'] : []), 'steps', 'explain', 'example', 'question', 'prerequisite', 'confused', 'why', ...(current ? ['another'] : [])];
  const voiceIntents = [...available, 'another', 'simple', 'practice', 'summary'];
  const voiceActions = Object.fromEntries(voiceIntents.map(intent => [intent, () => request(intent)]));
  const actions = Object.fromEntries(available.map(intent => [intent, voiceActions[intent]]));
  const stage = current?.guided?.stage;
  const example = current?.example;
  const sequence = useMemo(() => coachSequence(current, value => value?.[locale] || value?.fr), [current, locale]);
  const speech = current && spokenLesson([...new Set([
    local(current.hint), local(stage?.text), mathLocale(stage?.equation, locale), mathLocale(stage?.verification, locale),
    local(example?.question), local(example?.explanation), local(current.question?.question),
    current.guided?.done && t('guidedComplete'),
  ].filter(Boolean))].join('. '), locale);
  return {
    busy, current, actions, voiceActions, reset, speech, error, sequence,
    panel: <>
      <ErrorMessage code={error}/>
      {current && <DialogueReply key={current.question?.exercise_id || current.strategy}
        reply={current} answer={async response => {
          const ticket = revision.current;
          const outcome = await api(path + '/answer', 'POST', {...scope, response, exercise_id: current.question.exercise_id});
          if (ticket === revision.current) {
            if (outcome.turn) setCurrent(outcome.turn);
            else setCurrent({...current, hint: outcome.explanation, question: outcome.correct ? null : current.question});
          }
          return outcome;
        }}/>}
    </>,
  };
}

function DialogueReply({ reply, answer }) {
  const { local, t } = useApp();
  const page = useContext(CoachPage);
  const [value, setValue] = useState('');
  const [feedback, setFeedback] = useState(null);
  const [working, setWorking] = useState(false);
  const [error, setError] = useState('');
  const question = reply.question;
  const encouragement = feedback?.correct && t(encouragementKey(local(question?.question)));
  return <div className="coach-turn" data-strategy={reply.strategy} data-coach-action={reply.action?.kind}>
    {reply.guided ? <>
      <p><strong>{t(reply.guided.done ? 'guidedComplete' : 'guidedStep', reply.guided)}</strong></p>
      {reply.guided.review && <p>{t('finiteRecall')}</p>}
    </> : null}
    {reply.example && <strong>{t('coachExample')}</strong>}
    {page?.visual && <LessonStage key={page.index} stage={page.visual} narrated interactive/>}
    {question && <form onSubmit={async event => {
      event.preventDefault();
      if (working || !value.trim()) return;
      setWorking(true);
      setError('');
      try { setFeedback(await answer(value)); }
      catch (failure) { setError(failure.message); }
      finally { setWorking(false); }
    }}>
      <p><Text value={local(question.question)}/></p>
      <ExerciseVisual interaction={question.interaction}/>
      <LearningAnswer question={question} value={value} setValue={setValue} disabled={working || feedback?.correct}/>
      <ErrorMessage code={error}/>
      {feedback && <div role="status"><strong>{encouragement || t('almost')}</strong>
      </div>}
    </form>}
  </div>;
}

export function CourseCoach({ courseId, phase, sessionId, expression = 'happy' }) {
  const coach = useCoachDialogue(courseId, phase, sessionId);
  const [open, setOpen] = useState(false);
  return <CompanionDock expression={coach.busy ? 'thinking' : coach.current?.question ? 'curious' : expression}
    expanded={open} toggle={() => setOpen(value => !value)} actions={coach.actions} voiceActions={coach.voiceActions} disabled={coach.busy} busy={coach.busy}
    response={coach.current} speech={coach.speech} sequence={coach.sequence} error={coach.error}>
    {coach.panel}
  </CompanionDock>;
}
