import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { api, readableDigits } from './api';
import { AvatarArt, Icon, ShapeArt } from './art';
import { CompanionDock } from './companion';
import { CourseCoach, useCoachDialogue, WorkedExample } from './coach-dialogue';
import { useApp } from './context';
import { DetailedLesson } from './detailed-lesson';
import { GuidedLesson, LessonRecap } from './guides';
import { ExerciseVisual } from './exercise-visual';
import { coursePanoramas, packArt, rewardArt, scenes } from './pack-assets';
import { ErrorMessage, Loading, MicrophoneStatus, ReadButton, RewardList, Text } from './ui';
import { speak, useSpeech } from './voice';
import { spokenMathAnswer } from './spoken-answer';
import { playEffects, speechHasPriority, unlockAudio } from './audio';

function useCourse(courseId) {
  const [state, setState] = useState({ course: null, error: '' });
  useEffect(() => {
    let active = true;
    setState({ course: null, error: '' });
    api('/courses/' + courseId).then((course) => { if (active) setState({ course, error: '' }); })
      .catch((error) => { if (active) setState({ course: null, error: error.message }); });
    return () => { active = false; };
  }, [courseId]);
  return state.course?.id === courseId ? state : { course: null, error: state.error };
}

async function startPath(courseId, locale, level, bonus = false) {
  const session = await (bonus
    ? api('/bonus/' + courseId + '/start', 'POST', { locale })
    : api('/learning/sessions', 'POST', { course_id: courseId, level, locale }));
  return '/course/' + courseId + '/play/' + session.session_id + '?level=' + level + (bonus ? '&bonus=1' : '');
}

function coursePath(courseId, view) {
  return '/course/' + courseId + (view ? '?view=' + view : '');
}

function CourseChoices({ course, building }) {
  const { t } = useApp();
  const choices = [
    { view: 'lesson', title: 'lessonChoice', description: 'lessonChoiceDescription', icon: 'book', art: building },
    { view: 'exercises', title: 'exerciseChoice', description: 'exerciseChoiceDescription', icon: 'target', art: rewardArt(course.bonus.reward_id) },
  ];
  return <nav className="course-choices" aria-label={t('chooseCoursePath')}>
    {choices.map(({ view, title, description, icon, art }) => <Link key={view} to={coursePath(course.id, view)}
      className={'course-choice course-choice-' + view} aria-labelledby={'choice-' + view} aria-describedby={'choice-info-' + view}>
      <span className="course-choice-art">
        {art && <img src={art} alt=""/>}
      </span>
      <div className="course-choice-text">
        <h2 id={'choice-' + view}><Icon name={icon} size={28}/>{t(title)}</h2>
        <p id={'choice-info-' + view}>{t(description)}</p>
      </div>
      <span className="course-choice-arrow"><Icon name="right"/></span>
    </Link>)}
  </nav>;
}

export function Course() {
  const { courseId } = useParams();
  const [params] = useSearchParams();
  const { t, local, locale, details, updateProgress } = useApp();
  const { course, error } = useCourse(courseId);
  const [working, setWorking] = useState(false);
  const [actionError, setActionError] = useState('');
  const [reviewing, setReviewing] = useState(false);
  const navigate = useNavigate();
  const mastered = details.mastered_levels[courseId] || 0;
  const firstLevel = Math.min(3, Math.max(1, Number(params.get('prepare')) || mastered + 1));
  const view = params.get('view') || (params.has('prepare') ? 'lesson' : null);
  const exercisesPath = coursePath(courseId, 'exercises');
  const heading = useRef(null);
  const loadedCourse = course?.id;
  useEffect(() => { heading.current?.focus(); }, [loadedCourse, view]);

  async function start(level, bonus = false) {
    setWorking(true);
    setActionError('');
    try {
      navigate(await startPath(courseId, locale, level, bonus));
    } catch (failure) {
      setActionError(failure.message);
    } finally {
      setWorking(false);
    }
  }

  if (error) return <ErrorMessage code={error}/>;
  if (!course) return <Loading/>;
  const showGuide = reviewing || !(details.completed_guides.includes(courseId) || mastered > 0);
  const building = scenes[course.world_id].points_of_interest.find((item) => item.course_id === courseId);
  const immersive = view === 'lesson' && course.lesson_format;
  return <section className={'course-view world-' + course.world_id + (immersive ? ' immersive-course' : '')}
    style={{'--course-panorama': coursePanoramas[course.world_id], '--course-focus': `${(building?.x ?? .5) * 100}%`}}>
    {!immersive && <Link className="back-link" to={view ? coursePath(courseId) : '/world/' + course.world_id}>
      <Icon name="map" size={18}/>{t(view ? 'backToCourseChoice' : 'scene')}</Link>}
    <div className="course-header panel">
      <div>
        <div className="course-meta"><bdi className="mission-id">{courseId}</bdi><span><Icon name="clock" size={17}/><Text value={t('minutes', { n: course.duration_minutes })}/></span></div>
        <h1 ref={heading} tabIndex={-1}>{local(course.title)}</h1>
      </div>
      {building && <img className="course-building" src={packArt(building.asset)} alt=""/>}
    </div>
    {view === 'lesson' ? course.lesson_format ? <DetailedLesson key={course.id + '/' + firstLevel} course={course} mastered={mastered}
      firstLevel={firstLevel} exercisesPath={exercisesPath} menuPath={coursePath(courseId)}/> : <>
      <Link className="button ghost review-guide" to={exercisesPath}>{t('goToExercises')}</Link>
      {showGuide ? <GuidedLesson key={courseId} course={course} reviewing={reviewing} onComplete={async (check) => {
      await api('/courses/' + courseId + '/guide', 'POST', check);
      await updateProgress();
      setReviewing(false);
    }}/> :
    <div className="lesson-columns">
      <article className="panel"><h2>{t('goals')}</h2><ul className="goal-list">{course.objectives.map((goal, index) => <li key={index}><Icon name="check" size={18}/><span><Text value={local(goal)}/></span></li>)}</ul></article>
      <article className="panel"><LessonRecap courseId={courseId} guide={course.guide}/><button className="button ghost review-guide" onClick={() => setReviewing(true)}>{t('reviewGuide')}</button>
        <CourseCoach courseId={courseId} phase="review"/>
      </article>
    </div>}
    </> : view === 'exercises' ? <>
    <section className="level-section"><h2>{t('exerciseChoice')}</h2>
      <div className="level-grid">{course.levels.map(({ level, label }) => <button className="level-card" key={level} onClick={() => start(level)} disabled={working || level > mastered + 1}>
        <span className="level-icon"><Icon name={level > mastered + 1 ? 'lock' : 'star'} size={24}/></span>
        <span><small><Text value={t('level', { n: level })}/></small><strong>{local(label)}</strong></span>
        {level <= mastered && <Icon name="check" size={20}/>}
      </button>)}</div>
    </section>
    <div className="panel bonus-panel">
      <img className="bonus-medal" src={rewardArt(course.bonus.reward_id)} alt=""/>
      <div><span className="tag">{t('challenge')}</span><h2>{local(course.bonus.title)}</h2><p><Text value={local(course.bonus.instructions)}/></p>
        <p><strong>{t('reward')}</strong> · {local(course.bonus.reward_name)}</p>{mastered < 1 && <p className="subdued"><Text value={t('bonusUnlock')}/></p>}</div>
      <button className="button primary" disabled={working || mastered < 1} onClick={() => start(3, true)}>{t('challenge')}</button>
    </div>
    <ErrorMessage code={actionError}/>
    </> : <CourseChoices course={course} building={building && packArt(building.asset)}/>}
  </section>;
}

function ChoiceGrid({ choices, visuals, value, setValue, disabled }) {
  const { local, t } = useApp();
  return <div className={visuals ? 'choice-grid figures' : 'choice-grid'}>
    {choices.map((choice) => <button type="button" className="choice" aria-pressed={value === choice.id} onClick={() => setValue(choice.id)} key={choice.id} disabled={disabled}
      aria-label={visuals?.[choice.id] ? local(choice.label) + ' · ' + t(visuals[choice.id].shape + 'Figure') : undefined}>
      {visuals?.[choice.id] && <ShapeArt figure={visuals[choice.id]}/>}
      <Text value={local(choice.label)}/>
    </button>)}
  </div>;
}

function CoachContent({ intervention, showExample, reveal, narrated = false }) {
  const { local, t } = useApp();
  return <>
    <p className={narrated ? 'coach-caption' : undefined}><Text value={local(intervention.hint)}/></p>
    <p className={narrated ? 'coach-caption' : undefined}><Text value={local(intervention.encouragement)}/></p>
    {!narrated && <ReadButton text={local(intervention.hint) + ' ' + local(intervention.encouragement)}/>}
    {intervention.example && (showExample ? <WorkedExample example={intervention.example} narrated={narrated}/>
      : reveal && <button type="button" className="button small ghost" onClick={reveal}>{t('coachShowExample')}</button>)}
  </>;
}

export function Play() {
  const { courseId, sessionId } = useParams();
  const [params] = useSearchParams();
  const isBonus = params.get('bonus') === '1';
  const level = Number(params.get('level')) || 1;
  const { t, local, locale, remoteSpeech, updateProgress, applyMastery, avatar, prefs, setSpeaking } = useApp();
  const navigate = useNavigate();
  const { course } = useCourse(courseId);
  const [step, setStep] = useState(null);
  const [feedback, setFeedback] = useState(null);
  const [remediation, setRemediation] = useState(null);
  const [result, setResult] = useState(null);
  const [value, setValue] = useState('');
  const [hint, setHint] = useState(null);
  const [coach, setCoach] = useState(null);
  const [coachOpen, setCoachOpen] = useState(false);
  const [offerHelp, setOfferHelp] = useState(false);
  const [showExample, setShowExample] = useState(false);
  const [coaching, setCoaching] = useState(false);
  const [error, setError] = useState('');
  const [pending, setPending] = useState(false);
  const attemptKey = useRef(null);
  const heading = useRef(null);
  const streak = useRef(0);
  const announced = useRef(null);
  const announcement = useRef(null);
  const voice = useSpeech(locale, remoteSpeech, step?.diagnosis?.diagnosis_id || step?.exercise?.exercise_id);
  const base = '/learning/sessions/' + sessionId;
  const dialogue = useCoachDialogue(courseId, 'play', sessionId, step?.exercise?.exercise_id);

  async function loadStep(interactive = false) {
    const next = await api(base + '/next');
    setStep(next);
    if (next.diagnosis) setCoachOpen(true);
    setValue('');
    setHint(null);
    setCoach(null);
    dialogue.reset();
    setShowExample(false);
    setRemediation(null);
    setFeedback(null);
    setOfferHelp(false);
    attemptKey.current = null;
    if (next.action === 'finish') {
      const outcome = await api(base + '/finish', 'POST');
      applyMastery(courseId, outcome.assessment?.mastered_level);
      setResult(outcome);
      if (interactive && outcome.completed && announced.current !== sessionId) {
        announced.current = sessionId;
        const effects = [isBonus ? 'bonus' : 'level'];
        if (outcome.xp_awarded) effects.push('xp');
        if (!isBonus && level < 3 && outcome.xp_awarded) effects.push('unlock');
        if (outcome.new_reward_ids.length) effects.push('reward');
        const delay = playEffects(effects, prefs);
        announcement.current = setTimeout(() => {
          if (!speechHasPriority()) speak(t(isBonus ? 'bonusCelebration' : 'levelCelebration'), locale, prefs, false, setSpeaking);
        }, delay + 80);
      }
      await updateProgress();
    }
  }

  useEffect(() => {
    setError('');
    setResult(null);
    streak.current = 0;
    loadStep().catch((failure) => setError(failure.message));
    return () => clearTimeout(announcement.current);
  }, [sessionId]);

  useEffect(() => {
    if (step || result) heading.current?.focus();
  }, [step, result]);

  async function action(run) {
    if (pending) return;
    setPending(true);
    setError('');
    try {
      await run();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setPending(false);
    }
  }

  async function requestCoach(kind, exerciseId) {
    setCoaching(true);
    try {
      const reply = await api(base + '/coach', 'POST', { kind, exercise_id: exerciseId });
      setCoach(reply);
      if (kind === 'explain') setShowExample(true);
      return reply;
    } catch (failure) {
      if (kind === 'explain') throw failure;
      return null;
    } finally {
      setCoaching(false);
    }
  }

  async function submit(event) {
    event.preventDefault();
    if (!value || feedback || remediation || dialogue.busy) return;
    if (prefs.effectsEnabled) unlockAudio();
    const selection = value.trim();
    await action(async () => {
      if (step.diagnosis) {
        const outcome = await api(base + '/diagnosis', 'POST', { diagnosis_id: step.diagnosis.diagnosis_id, choice_id: selection });
        setRemediation(outcome);
        if (outcome.correct) playEffects(['correct'], prefs);
        setCoachOpen(true);
      } else {
        dialogue.reset();
        if (attemptKey.current?.value !== selection) attemptKey.current = { value: selection, id: crypto.randomUUID() };
        const outcome = await api(base + '/attempts', 'POST', {
          exercise_id: step.exercise.exercise_id, client_attempt_id: attemptKey.current.id, response: selection,
        });
        setFeedback(outcome);
        streak.current = outcome.correct ? streak.current + 1 : 0;
        if (outcome.correct) playEffects([streak.current % 3 === 0 ? 'streak' : 'correct'], prefs);
        attemptKey.current = null;
        if (!outcome.correct && ['retry', 'diagnosis'].includes(outcome.next_action)) {
          if (outcome.next_action === 'diagnosis' && !coachOpen) setOfferHelp(true);
          else setCoachOpen(true);
          const support = await requestCoach('hint', step.exercise.exercise_id);
          if (support?.diagnosis) setFeedback({ ...outcome, diagnosis: support.diagnosis });
        }
      }
    });
  }

  function continueAfter() {
    if (feedback?.next_action === 'retry') {
      dialogue.reset();
      setHint(feedback.hint);
      setFeedback(null);
      setValue('');
      requestAnimationFrame(() => heading.current?.focus());
      return;
    }
    action(() => loadStep(true));
  }

  function receiveSpeech(text) {
    const answer = spokenMathAnswer(text, locale, step.diagnosis || step.exercise, local);
    if (answer === null) return false;
    setValue(answer);
    return true;
  }

  const exercisesPath = coursePath(courseId, 'exercises');
  const back = <Link className="back-link" to={exercisesPath}><Icon name="map" size={18}/>{t('backToExercises')}</Link>;
  const assessment = result?.assessment;
  if (result) return <section className="play-view">{back}<div className="panel result-card">
    <div className={'result-art' + (result.completed ? ' success' : '')}><AvatarArt avatar={avatar} celebratory={result.completed}/></div>
    <h1 ref={heading} tabIndex="-1">{t(result.completed ? 'result' : 'practice')}</h1>
    <p><Text value={t(isBonus ? 'bonusScore' : 'resultMastery', { n: Math.round(result.mastery * 100) })}/></p>
    {!isBonus && assessment && <>
      <p><Text value={t('resultDetails', assessment)}/></p>
      {!result.completed && <><p><Text value={t('resultPractice')}/></p>
        {assessment.missing_skills.length > 0 && <p>{t('resultSkills')} {assessment.missing_skills.map(local).join(' · ')}</p>}
      </>}
    </>}
    {result.xp_awarded > 0 && <p className="xp-gain"><bdi dir="ltr">+{t('points', { n: result.xp_awarded })}</bdi></p>}
    <RewardList ids={result.new_reward_ids} names={course ? { [course.bonus.reward_id]: course.bonus.reward_name } : {}}/>
    {result.coach_summary ? <div className="lesson-recap coach-summary"><h2>{t('coachSummary')}</h2>
      <CoachContent intervention={result.coach_summary} showExample={showExample} reveal={() => setShowExample(true)}/>
    </div> : <LessonRecap courseId={courseId} guide={course?.guide}/>}
    <CourseCoach key={sessionId} courseId={courseId} phase="result" sessionId={sessionId}
      expression={result.completed ? 'celebrate' : 'encouraging'}/>
    {!isBonus && result.completed && level < 3 && assessment?.mastered_level >= level &&
      <button className="button primary" disabled={pending}
        onClick={() => action(async () => navigate(await startPath(courseId, locale, level + 1)))}>{t('nextLevel', {n: level + 1})}</button>}
    {!isBonus && !result.completed && <button className="button primary" disabled={pending}
      onClick={() => action(async () => navigate(await startPath(courseId, locale, level)))}>{t('retryLevel')}</button>}
    <Link className="button primary" to={exercisesPath}>{t('backToExercises')}</Link>
    <ErrorMessage code={error}/>
  </div></section>;
  if (!step || step.action === 'finish') return <section className="play-view">{back}{error ? <>
    <ErrorMessage code={error}/><button onClick={() => action(loadStep)} className="button primary" disabled={pending}>{t('retry')}</button>
  </> : <Loading/>}</section>;

  const question = step.diagnosis || step.exercise;
  const hasCoachActions = step.exercise && !feedback?.correct;
  const reviewActions = Object.fromEntries(['question', 'practice', 'summary'].map(intent => [intent, dialogue.voiceActions[intent]]));
  const coachActions = hasCoachActions ? dialogue.actions : reviewActions;
  const fallback = feedback?.explanation || feedback?.hint || hint;
  const autoReply = remediation || step.diagnosis || (feedback && !feedback.correct ? feedback : null);
  const autoSpeech = remediation ? local(remediation.remediation) : step.diagnosis ? local(question.question)
    : [...new Set([!feedback?.correct && local(coach?.hint), local(coach?.encouragement), local(fallback)].filter(Boolean))].join('. ');
  const expression = coaching || dialogue.busy || step.diagnosis || remediation ? 'thinking'
    : dialogue.current?.question ? 'curious' : dialogue.current ? 'smile'
    : feedback?.correct ? 'celebrate' : feedback || coach ? 'encouraging' : 'happy';
  const hasChoices = question.choices.length > 0;
  const numbers = question.interaction?.kind === 'choose_numbers' ? question.interaction.values : null;
  const world = course?.world_id || { N: 'numeria', G: 'geometria', M: 'matheoria' }[courseId[0]];
  const building = scenes[world]?.points_of_interest.find((item) => item.course_id === courseId);
  const exerciseCoach = <CompanionDock premium={Boolean(course?.lesson_format)} expression={expression} expanded={coachOpen} toggle={() => setCoachOpen(open => !open)}
        actions={coachActions} voiceActions={hasCoachActions ? dialogue.voiceActions : reviewActions} scope={question.exercise_id}
        busy={coaching || dialogue.busy} disabled={pending || dialogue.busy}
        response={dialogue.current || autoReply} speech={dialogue.speech || autoSpeech} sequence={dialogue.sequence} error={dialogue.error}
        avatarArt={<AvatarArt avatar={avatar} celebratory={Boolean(feedback?.correct)}/>}>
        {hasCoachActions && !feedback && <p className="companion-voice-tip">{t('coachCountsHelp')}</p>}
        {dialogue.panel}
        {!dialogue.current && (remediation ? <>
          <strong>{t('remediation')}</strong>
          <p className="coach-caption"><Text value={local(remediation.remediation)}/></p>
          {remediation.example && <WorkedExample example={remediation.example} narrated/>}
        </> : step.diagnosis ? <>
          <p className="coach-caption"><Text value={local(question.question)}/></p>
        </> : <>
          {!feedback?.correct && coach && <CoachContent intervention={coach} showExample={showExample} narrated/>}
          {fallback && (feedback?.correct || !coach || (feedback?.explanation && coach.source === 'local')) &&
            <p className="coach-caption"><Text value={local(fallback)}/></p>}
        </>)}
      </CompanionDock>;
  return <section className={'play-view scenic-play world-' + world}>
    {back}
    <div className="exercise-stage">
    {world && <div className="exercise-land" style={{'--course-panorama': coursePanoramas[world], '--course-focus': `${(building?.x ?? .5) * 100}%`}}>
      {building && <img className="exercise-building" src={packArt(building.asset)} alt=""/>}
    </div>}
    <div className="exercise-mission"><Icon name="book" size={23}/><div><bdi>{courseId}</bdi><strong>{local(course?.title)}</strong></div></div>
    <article className="panel exercise-card">
      <div className="exercise-top"><span className="tag"><Text value={isBonus ? t('challenge') : t('level', { n: level })}/></span>
      </div>
      {step.diagnosis && <p className="diagnosis-label"><Icon name="spark" size={18}/>{t('diagnosis')}</p>}
      <h1 ref={heading} tabIndex="-1"><Text value={local(question.question)}/></h1>
      <div className="voice-tools">
        <ReadButton text={local(question.question)}/>
        <button type="button" className="button small ghost" disabled={Boolean(feedback || remediation)} onClick={() => voice.active ? voice.stop() : voice.start(receiveSpeech)}>
          <Icon name="mic" size={18}/>{t(voice.active ? 'stopVoice' : 'voiceAnswer')}</button>
      </div>
      <ExerciseVisual interaction={question.interaction}/>
      <MicrophoneStatus voice={voice} pedagogical/>
      <form onSubmit={submit}>
        {hasChoices ? <ChoiceGrid choices={question.choices} visuals={question.visuals} value={value} setValue={setValue} disabled={Boolean(feedback || remediation || pending)}/>
          : numbers ? <div className="choice-grid number-choices">{numbers.map((number) => <button className="choice" type="button" key={number} aria-pressed={value === number}
            disabled={Boolean(feedback || pending)} onClick={() => setValue(number)}><bdi dir="ltr">{number}</bdi></button>)}</div>
          : <label className="answer-field"><span>{t('answer')}</span>
            <input dir="ltr" type="text" inputMode={question.answer_type === 'fraction' ? 'text' : question.answer_type === 'decimal' ? 'decimal' : 'numeric'} autoComplete="off" value={value} maxLength={12} onChange={(event) => setValue(readableDigits(event.target.value))}
              disabled={Boolean(feedback || pending)} />
            {question.answer_type === 'fraction' && <small>{t('fractionInput')}</small>}
          </label>}
        {!feedback && !remediation && <div className="exercise-actions">
          <button type="submit" className="button primary" disabled={!value.trim() || pending || dialogue.busy}><Icon name="check" size={20}/>{t('verify')}</button>
        </div>}
      </form>
      {feedback && <div className={'feedback' + (feedback.correct ? ' correct' : '')} role="status">
        <strong>{local(feedback.message)}</strong>
        {feedback.correct && feedback.encouragement && <p><Text value={local(feedback.encouragement)}/></p>}
        {offerHelp && !coachOpen && <div className="coach-playback">
          <button className="button small ghost" type="button" onClick={() => { setOfferHelp(false); setCoachOpen(true); }}><Icon name="spark"/>{t('coachOfferHelp')}</button>
          <button className="button small ghost" type="button" onClick={() => setOfferHelp(false)}>{t('coachDismissHelp')}</button>
        </div>}
        {feedback.correct && !coachOpen && <><p><Text value={local(feedback.explanation)}/></p>
          <ReadButton text={local(feedback.message) + ' ' + local(feedback.explanation)}/></>}
        <button className="button primary" disabled={pending} onClick={continueAfter}>{t(feedback.next_action === 'retry' ? 'retry' : 'next')}</button>
      </div>}
      {remediation && <div className="feedback" role="status">
        <button className="button primary" disabled={pending} onClick={() => action(() => loadStep(true))}>{t('next')}</button>
      </div>}
      <ErrorMessage code={error}/>
    </article>
    <aside className="exercise-quest">{exerciseCoach}</aside>
    </div>
  </section>;
}
