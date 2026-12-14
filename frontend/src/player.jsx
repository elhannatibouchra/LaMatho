import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from './api';
import { AvatarArt, CompanionArt, colors, Icon } from './art';
import { useApp } from './context';
import { ErrorMessage, Loading, MicrophoneStatus, ModeStatus, ReadButton, RewardList, StartAdventure, Text } from './ui';
import { availableVoices, useSpeech, waitForVoices } from './voice';
import { defaultVoiceProfile, voiceProfiles } from './voice-style';
import { playEffects, unlockAudio } from './audio';
import { characterOptions, rewardArt, rewardOptions } from './pack-assets';
import { AdventureBackdrop } from './worlds';

export function Auth({ registering = false }) {
  const { t, enter } = useApp();
  const navigate = useNavigate();
  const [pseudonym, setPseudonym] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [working, setWorking] = useState(false);
  async function submit(event) {
    event.preventDefault();
    setWorking(true);
    setError('');
    try {
      const journey = await enter(await api('/auth/' + (registering ? 'register' : 'login'), 'POST', { pseudonym, password }));
      navigate(journey.step === 4 ? '/map' : '/onboarding', { replace: true });
    } catch (failure) {
      setError(failure.message);
    } finally {
      setWorking(false);
    }
  }
  const title = registering ? 'register' : 'signIn';
  return <AdventureBackdrop compact><section className="panel settings-panel auth-panel">
    <Icon name="person" size={32}/><h1>{t(title)}</h1><p>{t('authIntro')}</p>
    <form onSubmit={submit}>
      <label>{t('username')}<input dir="auto" autoComplete="username" minLength={3} maxLength={32} required value={pseudonym} onChange={(event) => setPseudonym(event.target.value)} /></label>
      <label>{t('password')}<input dir="ltr" type="password" autoComplete={registering ? 'new-password' : 'current-password'} minLength={8} maxLength={128} required value={password} onChange={(event) => setPassword(event.target.value)} />
      {registering && <small><Text value={t('passMin')}/></small>}</label>
      <button className="button primary" disabled={working}>{t(title)}</button>
    </form>
    <ErrorMessage code={error}/>
    <Link className="back-link" to={registering ? '/login' : '/register'}>{t(registering ? 'signIn' : 'register')}</Link>
  </section></AdventureBackdrop>;
}

function Picker({ label, options, value, onChange, swatch = false }) {
  const { t } = useApp();
  return <fieldset className="picker"><legend>{t(label)}</legend><div>{options.map((option) =>
    <button key={option} type="button" className="choice" aria-pressed={value === option} onClick={() => onChange(option)}>
      {swatch && <span className="swatch" style={{ backgroundColor: colors[option] }}/>}
      {t(option)}
    </button>)}</div></fieldset>;
}

export function AvatarEditor({ value, onChange, companion = false }) {
  const { t } = useApp();
  const set = (field) => (next) => onChange({ ...value, [field]: next });
  if (companion) return <div className="companion-picker" role="group" aria-label={t('companion')}>
    {characterOptions.companions.map(({ id }) => <button type="button" className="choice" aria-pressed={value.companion === id} key={id} onClick={() => set('companion')(id)}>
      <CompanionArt kind={id}/><strong>{t(id)}</strong>
    </button>)}
  </div>;
  return <>
    <div className="profile-art"><AvatarArt avatar={value}/></div>
    <Picker label="shape" options={characterOptions.avatar.shapes} value={value.shape} onChange={set('shape')}/>
    <Picker label="color" options={characterOptions.avatar.colors} value={value.color} onChange={set('color')} swatch/>
    <Picker label="eyes" options={characterOptions.avatar.eyes} value={value.eyes} onChange={set('eyes')}/>
    <Picker label="expression" options={characterOptions.avatar.expressions.filter((item) => item !== 'speaking')} value={value.expression} onChange={set('expression')}/>
    <fieldset className="picker"><legend>{t('accessories')}</legend><div>{characterOptions.avatar.accessory_ids.map((id) => {
      const active = value.accessory_ids.includes(id);
      return <button key={id} type="button" className="choice" aria-pressed={active} onClick={() => set('accessory_ids')(
        active ? value.accessory_ids.filter((item) => item !== id) : [...value.accessory_ids, id],
      )}>{t(id)}</button>;
    })}</div></fieldset>
  </>;
}

export function Profile() {
  const { t, local, user, catalog, initializing, progress, details, avatar, saveAvatar, logOut } = useApp();
  const [draft, setDraft] = useState(avatar);
  const [error, setError] = useState('');
  const [saved, setSaved] = useState(false);
  const [working, setWorking] = useState(false);
  useEffect(() => { setDraft(avatar); }, [avatar]);

  async function save() {
    setWorking(true);
    setError('');
    setSaved(false);
    try {
      await saveAvatar(draft);
      setSaved(true);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setWorking(false);
    }
  }

  if (initializing) return <Loading/>;
  if (!user) return <section className="panel settings-panel"><h1>{t('profile')}</h1><p>{t('login_required')}</p><StartAdventure/><Link className="back-link" to="/login">{t('signIn')}</Link></section>;
  const selected = (key) => (value) => { setDraft((current) => ({ ...current, [key]: value })); setSaved(false); };
  const names = details.reward_names;
  return <section className="profile-view">
    <div className="section-title"><h1>{t('profile')}</h1><div className="profile-heading"><span>{user.guest ? t('guest') : <bdi>{user.pseudonym}</bdi>}</span><span className="xp-pill"><Icon name="star" size={18}/><bdi dir="ltr">{t('points', { n: progress.xp })}</bdi></span></div></div>
    <div className="profile-grid">
      <article className="panel avatar-panel">
        <h2>{t('avatar')}</h2>
        <AvatarEditor value={draft} onChange={(value) => { setDraft(value); setSaved(false); }}/>
        <fieldset className="picker"><legend>{t('companion')}</legend><AvatarEditor companion value={draft} onChange={(value) => { setDraft(value); setSaved(false); }}/></fieldset>
        {progress.reward_ids.length > 0 && <fieldset className="picker"><legend>{t('rewards')}</legend>
          {progress.reward_ids.map((id) => <div className="equipped-choice" key={id}><label className="toggle">
            <input type="checkbox" checked={draft.accessory_ids.includes(id)} onChange={(event) => selected('accessory_ids')(
              event.target.checked ? [...draft.accessory_ids, id] : draft.accessory_ids.filter((value) => value !== id),
            )}/><img className="reward-medal" src={rewardArt(id)} alt=""/>{local(names[id])}
          </label>{rewardOptions[id] && <button className="button small ghost" onClick={() => {
            const preset = rewardOptions[id];
            setDraft({ ...draft, ...preset, accessory_ids: [...new Set([...preset.accessory_ids, ...draft.accessory_ids.filter((item) => item.startsWith('reward_')), id])] });
            setSaved(false);
          }}>{t('equipPreset')}</button>}</div>)}
        </fieldset>}
        <button className="button primary" disabled={working} onClick={save}>{t('save')}</button>
        {saved && <p role="status">{t('saved')}</p>}
        <ErrorMessage code={error}/>
      </article>
      <div className="profile-other">
        <article className="panel">
          <h2>{t('progress')}</h2>
          <ul className="star-list">{catalog?.courses.filter((course) => course.status !== 'draft').map((course) => {
            const level = details.mastered_levels[course.id] || 0;
            return <li key={course.id}><span>{local(course.title)}</span><span className="stars" aria-label={t('stars', { n: level })}>
              {[1, 2, 3].map((star) => <span key={star} className={star <= level ? 'earned' : ''}><Icon name="star" size={18}/></span>)}</span></li>;
          })}</ul>
        </article>
        <article className="panel"><h2>{t('rewards')}</h2>
          {progress.reward_ids.length ? <RewardList ids={progress.reward_ids} names={names}/> : <p className="subdued">{t('emptyRewards')}</p>}
        </article>
        {user.guest && <Link className="button ghost" to="/register">{t('register')}</Link>}
        <button className="button ghost" onClick={() => logOut().catch((failure) => setError(failure.message))}>{t('signOut')}</button>
      </div>
    </div>
  </section>;
}

export function Settings({ onBack }) {
  const { t, prefs, changePrefs, health, locale, remoteSpeech } = useApp();
  const [voices, setVoices] = useState([]);
  const [soundTest, setSoundTest] = useState('');
  const microphone = useSpeech(locale, remoteSpeech);
  useEffect(() => {
    let active = true;
    function update() { setVoices(availableVoices(locale, remoteSpeech)); }
    update();
    waitForVoices(locale, remoteSpeech).then(list => { if (active) setVoices(list); });
    window.speechSynthesis?.addEventListener?.('voiceschanged', update);
    return () => { active = false; window.speechSynthesis?.removeEventListener?.('voiceschanged', update); };
  }, [locale, remoteSpeech]);

  return <section className="panel settings-panel">
    <button type="button" className="back-link settings-back" onClick={onBack}>
      <Icon name={locale === 'ar' ? 'right' : 'left'} size={18}/>{t('back')}
    </button>
    <div className="section-title"><h1>{t('settings')}</h1><ModeStatus/></div>
    <label className="toggle"><input type="checkbox" checked={prefs.reduced} onChange={(event) => changePrefs({ reduced: event.target.checked })}/>{t('motion')}</label>
    {health?.mode === 'adult_demo' && <label className="toggle"><input type="checkbox" checked={prefs.remote} onChange={(event) => changePrefs({ remote: event.target.checked })}/>{t('voiceConsent')}</label>}
    {health?.mode === 'adult_demo' && <p className="subdued">{t('voiceConsentDetail')}</p>}
    <label className="toggle"><input type="checkbox" checked={prefs.voiceEnabled} onChange={event => changePrefs({voiceEnabled: event.target.checked})}/>{t('voiceEnabled')}</label>
    <label className="setting-row"><span>{t('voiceVolume')}</span><input type="range" min="0" max="1" step=".05" value={prefs.volume} onChange={(event) => changePrefs({ volume: Number(event.target.value) })}/></label>
    {voices.length > 0 ? <label className="setting-row"><span>{t('voice')}</span><select value={voices.some((item) => item.voiceURI === prefs.voice) ? prefs.voice : ''} onChange={(event) => changePrefs({ voice: event.target.value })}>
      <option value="">{t('voiceAutomatic')}</option>
      {voices.map((voice) => <option key={voice.voiceURI} value={voice.voiceURI}>{voice.name}</option>)}</select></label>
      : <p className="subdued">{t('voiceUnavailable')}</p>}
    <fieldset className="voice-profile-picker">
      <legend>{t('voiceProfiles')}</legend>
      {voiceProfiles.map(profile => <div className="voice-profile-option" key={profile}>
        <label><input type="radio" name="voice-profile" checked={(voiceProfiles.includes(prefs.voiceProfile) ? prefs.voiceProfile : defaultVoiceProfile) === profile}
          onChange={() => changePrefs({voiceProfile: profile})}/>{t('voiceProfile_' + profile)}</label>
        <ReadButton text={t('voiceProfileSample')} speechPreferences={{voiceProfile: profile}}
          label={t('voicePreview', {profile: t('voiceProfile_' + profile)})}/>
      </div>)}
    </fieldset>
    <label className="toggle"><input type="checkbox" checked={prefs.effectsEnabled} onChange={event => changePrefs({effectsEnabled: event.target.checked})}/>{t('effectsEnabled')}</label>
    <label className="setting-row"><span>{t('effectsVolume')}</span><input type="range" min="0" max="1" step=".05" value={prefs.effectsVolume} onChange={event => changePrefs({effectsVolume: Number(event.target.value)})}/></label>
    <button type="button" className="button small ghost" disabled={!prefs.effectsEnabled} onClick={async () => {
      await unlockAudio();
      setSoundTest(playEffects(['correct'], prefs) ? '' : 'effectsUnavailable');
    }}>{t('effectsTest')}</button>
    {soundTest && <p className="voice-status" role="status">{t(soundTest)}</p>}
    <button type="button" className="button small ghost" onClick={() => microphone.active ? microphone.stop() : microphone.start(() => true)}>
      {t(microphone.active ? 'stopVoice' : 'micTest')}</button>
    <MicrophoneStatus voice={microphone}/>
  </section>;
}
