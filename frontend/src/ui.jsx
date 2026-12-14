import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { Icon, CompanionArt } from './art';
import { readableDigits } from './api';
import { useApp } from './context';
import { languages } from './locales';
import { emblem, rewardArt } from './pack-assets';
import { speak } from './voice';

const mathSegments = /([0-9]+(?:[.,][0-9]+|[ \u202f][0-9]{3}\b)*(?:[ \u00a0](?:mm|cm|dm|km|m|XP)\b)?(?:\s*[+×÷=<>/−-]\s*(?:[0-9]+(?:[.,][0-9]+|[ \u202f][0-9]{3}\b)*(?:[ \u00a0](?:mm|cm|dm|km|m|XP)\b)?|□))*)/g;

export function Text({ value }) {
  const segments = readableDigits(value || '').split(mathSegments);
  return <span>{segments.map((text, index) => index % 2 ? <bdi key={index} dir="ltr">{text}</bdi> : text)}</span>;
}

export function ErrorMessage({ code }) {
  const { t } = useApp();
  return code ? <p className="notice error" role="alert">{t(code, { defaultValue: t('unknownError') })}</p> : null;
}

export function Loading() {
  const { t } = useApp();
  return <p className="loading" role="status"><Icon name="spark" /> {t('loading')}</p>;
}

export function Header({ onOpenSettings }) {
  const { t, locale, changeLocale, user, progress, journey } = useApp();
  return <header className="site-header">
    <Link className="brand" to="/"><img src={emblem} alt="" width="42" height="42" /><span>La<span>Matho</span></span></Link>
    {user && journey.step === 4 && <nav aria-label={t('map')}>
      <NavLink to="/" end><Icon name="home" size={17} /><span>{t('home')}</span></NavLink>
      <NavLink to="/map"><Icon name="map" size={17} /><span>{t('map')}</span></NavLink>
      <NavLink to="/profile"><Icon name="person" size={17} /><span>{t('profile')}</span></NavLink>
    </nav>}
    <div className="header-actions">
      {user && <Link className="xp-pill" to="/profile"><Icon name="star" size={17} /><bdi dir="ltr">{t('points', { n: progress.xp })}</bdi></Link>}
      <label className="language-control"><Icon name="globe" size={18} /><select aria-label={t('language')} value={locale} onChange={(event) => changeLocale(event.target.value)}>
        {Object.entries(languages).map(([value, label]) => <option value={value} key={value} lang={value}>{label}</option>)}
      </select></label>
      <Link className="icon-button" to="/settings" onClick={onOpenSettings} aria-label={t('settings')} title={t('settings')}><Icon name="settings" size={19} /></Link>
      {!user && <Link className="login-button" to="/login" aria-label={t('signIn')}><Icon name="person" size={17} /><span>{t('signIn')}</span></Link>}
    </div>
  </header>;
}

export function ModeStatus() {
  const { t, health } = useApp();
  const label = { local_demo: 'modeLocal', adult_demo: 'modeAdult', authoring: 'modeAuthor' }[health?.mode];
  return label && <span className="mode-status"><span aria-hidden="true" />{t(label)}</span>;
}

export function StartAdventure() {
  const { t, ensureGuest, user } = useApp();
  const navigate = useNavigate();
  const [working, setWorking] = useState(false);
  const [error, setError] = useState('');
  async function start() {
    setError('');
    setWorking(true);
    try {
      const journey = await ensureGuest();
      navigate(journey.step === 4 ? '/map' : '/onboarding');
    } catch (failure) {
      setError(failure.message);
    } finally {
      setWorking(false);
    }
  }
  return <div>
    <div className="hero-actions">
      <button className="button guest-action" disabled={working} onClick={start}><Icon name="play" size={18}/>{t(user ? 'resumeAdventure' : 'guest')}</button>
    </div>
    <ErrorMessage code={error}/>
  </div>;
}

export function CompanionBubble({ children, expression = 'happy' }) {
  const { avatar, speaking } = useApp();
  return <div className="companion-bubble"><CompanionArt kind={avatar.companion} expression={speaking ? 'speaking' : expression}/><div>{children}</div></div>;
}

export function ReadButton({ text, speechPreferences, label }) {
  const { t, locale, prefs, remoteSpeech, setSpeaking } = useApp();
  const [status, setStatus] = useState('');
  return <span className="read-control">
    <button type="button" className="button small ghost" aria-label={label || t('readAloud')} onClick={async () => {
      setStatus('voiceLoading');
      const state = await speak(text, locale, {...prefs, ...speechPreferences}, remoteSpeech, setSpeaking, () => setStatus('voicePlaybackError'));
      setStatus(state === 'canceled' ? '' : state);
    }}>
      <Icon name="sound" size={18}/><span>{t('readAloud')}</span>
    </button>
    {status && <span className="voice-status" role="status">{t(status)}</span>}
  </span>;
}

export function MicrophoneStatus({ voice, showTranscript = true, unknown, pedagogical = false }) {
  const { t } = useApp();
  const status = voice.status || voice.capability;
  const transcript = showTranscript && voice.recognized;
  const message = unknown || (pedagogical && status === 'microphoneReady' ? '' : status);
  const showSource = !pedagogical && voice.mode;
  return (message || transcript || voice.canInstall || voice.retryRemote || voice.remoteAvailable && !voice.mode) ? <div className="voice-status">
    {(message || transcript) && <p role="status">{showSource && <>{t(voice.mode === 'local' ? 'micSourceLocal' : 'micSourceRemote')} · </>}
      {message && t(message)} {transcript && <bdi>{transcript}</bdi>}</p>}
    {voice.remoteAvailable && !voice.mode && <p>{t('micRemoteAvailable')}</p>}
    {voice.retryRemote && <button type="button" className="button small ghost" onClick={voice.retryRemote}>{t('micRetryRemote')}</button>}
    {voice.canInstall && status !== 'micDownloading' &&
      <button type="button" className="button small ghost" onClick={voice.install}>{t('micInstall')}</button>}
  </div> : null;
}

export function RewardList({ ids, names }) {
  const { local } = useApp();
  return <ul className="reward-list">{ids.map((id) => <li key={id}><img className="reward-medal" src={rewardArt(id)} alt=""/>{local(names[id]) || id}</li>)}</ul>;
}
