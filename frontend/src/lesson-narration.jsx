import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { AvatarArt, Icon } from './art';
import { useApp } from './context';
import { setSpeechPaused, speak, stopSpeech } from './voice';

const operators = {
  fr: ['plus', 'moins', 'fois', 'divisé par', 'égale', 'est inférieur à', 'est supérieur à', 'donne', 'sur'],
  en: ['plus', 'minus', 'times', 'divided by', 'equals', 'is less than', 'is greater than', 'becomes', 'over'],
  ar: ['زائد', 'ناقص', 'ضرب', 'قسمة', 'يساوي', 'أصغر من', 'أكبر من', 'يعطي', 'على'],
};

export function spokenLesson(text, locale) {
  return text.replace(/(\d)\s*([+×÷=<>→/−])\s*(?=\d)/g, (_, number, sign) =>
    `${number} ${operators[locale]['+−×÷=<>→/'.indexOf(sign)]} `);
}

export function useLessonNarration(cue, sceneId, follow, onEnded) {
  const { locale, prefs, remoteSpeech, setSpeaking } = useApp();
  const owner = useRef(Symbol('lesson narration'));
  const generation = useRef(0);
  const [state, setState] = useState('idle');
  const [error, setError] = useState('');

  const stop = useCallback(() => {
    generation.current++;
    stopSpeech(owner.current);
  }, []);

  const play = useCallback(async () => {
    if (!cue) return;
    const ticket = ++generation.current;
    const current = () => ticket === generation.current;
    setState('loading');
    setError('');
    const result = await speak(spokenLesson(cue, locale), locale, prefs, remoteSpeech, started => {
      setSpeaking(started);
      if (started && current()) setState('playing');
    }, () => { if (current()) setError('voicePlaybackError'); }, {owner: owner.current, onFinish: reason => {
      if (!current()) return;
      setState('idle');
      if (reason === 'ended') onEnded?.();
      else follow.current = false;
    }});
    if (result && current()) {
      follow.current = false;
      setState('idle');
      if (result !== 'canceled') setError(result);
    }
  }, [cue, locale, prefs, remoteSpeech, setSpeaking, follow, onEnded]);

  useEffect(() => {
    setError('');
    setState('idle');
    if (follow.current) play();
    return stop;
  }, [play, sceneId, follow, stop]);

  function toggle() {
    if (state === 'playing' && setSpeechPaused(owner.current, true)) {
      follow.current = false;
      setSpeaking(false);
      setState('paused');
    } else if (state === 'paused' && setSpeechPaused(owner.current, false)) {
      follow.current = true;
      setSpeaking(true);
      setState('playing');
    } else if (state === 'playing' || state === 'loading') {
      follow.current = false;
      stop();
      setState('idle');
    } else {
      follow.current = true;
      play();
    }
  }
  return { state, error, toggle, interrupt() { follow.current = false; stop(); setState('idle'); } };
}

export function LessonControls({ previous, next, index, length, narration, replay, subtitles, setSubtitles, menuPath, visited, mastered, course }) {
  const { t, avatar } = useApp();
  const audioLabel = narration.state === 'playing' || narration.state === 'loading' ? 'pauseLessonAudio'
    : narration.state === 'paused' ? 'resumeLessonAudio' : 'listenLessonAudio';
  const button = (icon, label, onClick, disabled = false, pressed, control = icon) => <button type="button" className="lesson-icon" data-control={control}
    aria-label={t(label)} title={t(label)} onClick={onClick} disabled={disabled} aria-pressed={pressed}>
    <Icon name={icon} size={21}/>
  </button>;
  return <nav className="lesson-control-bar" aria-label={t('lessonControls')}>
    <Link className="lesson-icon" data-control="map" to={menuPath} aria-label={t('backToCourseChoice')} title={t('backToCourseChoice')}><Icon name="map" size={21}/></Link>
    {button('left', 'previousLessonStep', previous, !previous)}
    <div className="lesson-scene-progress"><div className="lesson-avatar-path" role="img" aria-label={t('lessonStep', {n: index + 1, total: length})}
      style={{'--position': `${index * 100 / Math.max(length - 1, 1)}%`}}>
      {Array.from({length}, (_, stop) => <span key={stop} data-stop={stop === index ? 'current' : stop === length - 1 && mastered
        ? 'mastered' : visited.includes(stop) ? 'visited' : 'pending'}><Icon name={course.startsWith('G') ? 'target' : course.startsWith('M') ? 'clock' : 'star'} size={12}/></span>)}
      <div className="lesson-path-avatar" aria-hidden="true"><AvatarArt avatar={avatar} celebratory={mastered && index === length - 1}/></div>
    </div><bdi dir="ltr">{index + 1}/{length}{mastered && ' ✓'}</bdi></div>
    {button('right', 'nextLessonStep', next, !next)}
    {button(audioLabel === 'pauseLessonAudio' ? 'pause' : 'sound', audioLabel, narration.toggle, false, undefined, 'audio')}
    {button('replay', 'replayLessonStep', replay)}
    {button('captions', 'lessonSubtitles', () => setSubtitles(!subtitles), false, subtitles)}
  </nav>;
}
