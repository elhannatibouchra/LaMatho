import { useEffect, useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { Icon } from './art';
import { useApp } from './context';
import { languages } from './locales';
import { AvatarEditor } from './player';
import { CompanionBubble, ErrorMessage, Loading, ReadButton } from './ui';
import { AdventureBackdrop, Stage } from './worlds';

const steps = ['chooseLanguage', 'customizeAvatar', 'chooseCompanion', 'tutorial'];

export function RequirePlayer({ children }) {
  const { initializing, user, journey } = useApp();
  if (initializing) return <Loading/>;
  if (!user) return <Navigate to="/" replace/>;
  if (journey.step < 4) return <Navigate to="/onboarding" replace/>;
  return children;
}

export function Onboarding() {
  const { t, user, avatar, locale, changeLocale, catalog, journey, initializing, advanceJourney, saveAvatar } = useApp();
  const [draft, setDraft] = useState(avatar);
  const [error, setError] = useState('');
  const [working, setWorking] = useState(false);
  const [near, setNear] = useState(false);
  const [visited, setVisited] = useState(false);
  const navigate = useNavigate();
  const step = journey.step;
  useEffect(() => { setDraft(avatar); }, [avatar]);

  if (initializing) return <Loading/>;
  if (!user) return <Navigate to="/" replace/>;
  if (step === 4) return <Navigate to="/map" replace/>;

  async function next() {
    setWorking(true);
    setError('');
    try {
      if (step === 1 || step === 2) await saveAvatar(draft);
      const current = await advanceJourney(step, step === 0 ? locale : undefined);
      if (current.step === 4) navigate('/map', { replace: true });
    } catch (failure) {
      setError(failure.message);
    } finally {
      setWorking(false);
    }
  }

  const content = <>
    <ol className="journey-steps" aria-label={t('setupAdventure')}>{steps.map((label, index) =>
      <li key={label} data-done={index < step} aria-current={step === index ? 'step' : undefined}>
        <span>{index < step ? <Icon name="check" size={18}/> : <bdi dir="ltr">{index + 1}</bdi>}</span><small>{t(label)}</small>
      </li>)}</ol>
    <h1>{t(steps[step])}</h1>
    {step === 0 && <div className="language-picker">
      {Object.entries(languages).map(([code, label]) => <button type="button" className="choice" key={code} lang={code} aria-pressed={locale === code} onClick={() => changeLocale(code)}>{label}</button>)}
    </div>}
    {step === 1 && <AvatarEditor value={draft} onChange={setDraft}/>}
    {step === 2 && <><p>{t('companionIntro')}</p><AvatarEditor value={draft} onChange={setDraft} companion/></>}
  </>;
  if (step !== 3) return <AdventureBackdrop compact><div className="panel onboarding-panel">
    {content}
    <button className="button primary" onClick={next} disabled={working}>{t('next')}</button>
    <ErrorMessage code={error}/>
  </div></AdventureBackdrop>;

  const hint = t(visited ? 'tutorialComplete' : near ? 'tutorialPortal' : 'tutorialMove');
  return <section className="tutorial-view world-numeria">
    <div className="panel tutorial-heading">{content}<CompanionBubble expression={visited ? 'celebrate' : 'encouraging'}>
      <p role="status">{hint}</p><ReadButton text={hint}/>
    </CompanionBubble></div>
    <Stage world="numeria" entries={catalog?.courses.filter((entry) => entry.world_id === 'numeria') || []} activeId="N01" tutorial
      onNear={setNear} onPortal={() => setVisited(true)}/>
    <div className="tutorial-actions">
      <button type="button" className="button ghost" disabled={!near || visited} onClick={() => setVisited(true)}>{t('openPortal')}</button>
      <button type="button" className="button primary" disabled={!visited || working} onClick={next}>{t('enterMap')}</button>
    </div>
    <ErrorMessage code={error}/>
  </section>;
}
