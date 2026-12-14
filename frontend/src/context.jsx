import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { api, readPreference, savePreference } from './api';
import { defaultAvatar, normalizeAvatar } from './art';
import { stopEffects } from './audio';
import { stopSpeech } from './voice';

const AppContext = createContext(null);
const defaults = { volume: .8, voice: '', voiceEnabled: true, effectsEnabled: true, effectsVolume: .45, reduced: false, remote: false };

export function AppProvider({ children }) {
  const { t, i18n } = useTranslation();
  const locale = i18n.resolvedLanguage || 'fr';
  const [catalog, setCatalog] = useState(null);
  const [health, setHealth] = useState(null);
  const [user, setUser] = useState(null);
  const [progress, setProgress] = useState({ xp: 0, courses: [], reward_ids: [] });
  const [details, setDetails] = useState({ mastered_levels: {}, reward_names: {}, completed_guides: [] });
  const [avatar, setAvatar] = useState(defaultAvatar);
  const [journey, setJourney] = useState({ step: 0, locale: null });
  const [speaking, setSpeaking] = useState(false);
  const [prefs, setPrefs] = useState(() => ({ ...defaults, ...readPreference('settings', {}) }));
  const [online, setOnline] = useState(navigator.onLine);
  const [initializing, setInitializing] = useState(true);
  const [appError, setAppError] = useState('');

  const updateProgress = useCallback(async () => {
    const [playerProgress, playerDetails] = await Promise.all([api('/progress'), api('/profile/details')]);
    setProgress(playerProgress);
    setDetails(playerDetails);
  }, []);

  function applyMastery(courseId, level) {
    if (level === undefined) return;
    setDetails(previous => ({...previous, mastered_levels: {...previous.mastered_levels,
      [courseId]: Math.max(previous.mastered_levels[courseId] || 0, level)}}));
  }

  const enter = useCallback(async (player) => {
    const [look, track, mode] = await Promise.all([api('/avatar'), api('/journey'), api('/health'), updateProgress()]);
    setHealth(mode);
    setUser(player);
    setAvatar(normalizeAvatar(look));
    setJourney(track);
    try {
      if (track.locale && !localStorage.getItem('lamatho-language')) i18n.changeLanguage(track.locale);
    } catch { /* The current locale is still usable. */ }
    return track;
  }, [i18n, updateProgress]);

  const load = useCallback(async () => {
    setAppError('');
    try {
      const [entries, mode] = await Promise.all([api('/catalog'), api('/health')]);
      setCatalog(entries);
      setHealth(mode);
      const player = await api('/me').catch((error) => {
        if (error.message !== 'login_required') throw error;
        return null;
      });
      if (player) await enter(player);
    } catch (error) {
      setAppError(error.message);
    } finally {
      setInitializing(false);
    }
  }, [enter]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => {
    document.documentElement.lang = locale;
    document.documentElement.dir = locale === 'ar' ? 'rtl' : 'ltr';
    document.documentElement.dataset.motion = prefs.reduced ? 'reduced' : 'system';
  }, [locale, prefs.reduced]);
  useEffect(() => {
    function reachable() {
      setOnline(navigator.onLine);
      if (navigator.onLine) load();
    }
    window.addEventListener('online', reachable);
    window.addEventListener('offline', reachable);
    return () => {
      window.removeEventListener('online', reachable);
      window.removeEventListener('offline', reachable);
    };
  }, [load]);

  function changeLocale(value) {
    try { localStorage.setItem('lamatho-language', value); } catch { /* The current language can still change. */ }
    i18n.changeLanguage(value);
  }
  function changePrefs(next) {
    if (next.voiceEnabled === false || next.remote === false) stopSpeech();
    if (next.effectsEnabled === false || next.effectsVolume !== undefined) stopEffects();
    setPrefs((previous) => {
      const result = { ...previous, ...next };
      savePreference('settings', result);
      return result;
    });
  }
  async function ensureGuest() {
    return user ? journey : enter(await api('/auth/guest', 'POST'));
  }
  async function advanceJourney(step, language) {
    const track = await api('/journey', 'POST', language ? { step, locale: language } : { step });
    setJourney(track);
    return track;
  }
  async function saveAvatar(look) {
    const updated = normalizeAvatar(await api('/avatar', 'PUT', look));
    setAvatar(updated);
    return updated;
  }
  async function logOut() {
    await api('/auth/logout', 'POST');
    stopSpeech();
    setHealth(null);
    setUser(null);
    setAvatar(defaultAvatar);
    setJourney({ step: 0, locale: null });
    setProgress({ xp: 0, courses: [], reward_ids: [] });
    setDetails({ mastered_levels: {}, reward_names: {}, completed_guides: [] });
    setHealth(await api('/health').catch(() => null));
  }
  const remoteSpeech = health?.mode === 'adult_demo' && prefs.remote === true;
  return <AppContext.Provider value={{
    t, locale, changeLocale, catalog, health, user, progress, details, avatar, saveAvatar, prefs, changePrefs,
    online, initializing, appError, load, updateProgress, applyMastery, enter, ensureGuest, logOut, remoteSpeech,
    journey, advanceJourney, speaking, setSpeaking,
    local: (value) => value?.[locale] ?? value?.fr ?? '',
  }}>{children}</AppContext.Provider>;
}

export function useApp() {
  return useContext(AppContext);
}
