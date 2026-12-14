import { readableDigits } from './api';
import { ShapeArt } from './art';
import { useApp } from './context';
import { spokenMathAnswer } from './spoken-answer';
import { MicrophoneStatus, Text } from './ui';
import { useSpeech } from './voice';

export function LearningAnswer({ question, value, setValue, disabled }) {
  const { local, t, locale, remoteSpeech } = useApp();
  const voice = useSpeech(locale, remoteSpeech, question.exercise_id || question.question);
  const choices = question.choices;
  function receive(raw) {
    const answer = spokenMathAnswer(raw, locale, question, local);
    if (answer === null) return false;
    setValue(answer);
    return true;
  }
  return <>
    {choices.length ? <div className="choice-grid">{choices.map(choice =>
      <button type="button" className="choice" key={choice.id} aria-pressed={value === choice.id}
        disabled={disabled} onClick={() => setValue(choice.id)}>
        {question.visuals?.[choice.id] && <ShapeArt figure={question.visuals[choice.id]}/>}
        <Text value={local(choice.label)}/>
      </button>)}</div> : <label className="answer-field">{t('answer')}
      <input dir="ltr" maxLength={12} value={value} disabled={disabled}
        inputMode={question.answer_type === 'fraction' ? 'text' : question.answer_type === 'decimal' ? 'decimal' : 'numeric'}
        onChange={event => setValue(readableDigits(event.target.value))}/>
    </label>}
    <div className="exercise-actions">
      <button className="button small primary" type="submit" disabled={disabled || !value.trim()}>{t('verify')}</button>
      <button className="button small ghost" type="button" disabled={disabled}
        onClick={() => voice.active ? voice.stop() : voice.start(receive)}>
        {t(voice.active ? 'stopVoice' : 'voiceAnswer')}
      </button>
    </div>
    <MicrophoneStatus voice={voice} pedagogical/>
  </>;
}
