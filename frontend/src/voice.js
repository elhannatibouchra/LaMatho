import { useEffect, useRef, useState } from 'react';
import { readableDigits } from './api';
import { audioPriority } from './audio';
import { preferredVoice, prepareSpeechText, voiceDelivery } from './voice-style';

export const voiceLanguages = { fr: 'fr-FR', en: 'en-GB', ar: 'ar-MA' };
const localLanguageChoices = { fr: ['fr-FR', 'fr-CA', 'fr'], en: ['en-GB', 'en-US', 'en'], ar: ['ar-MA', 'ar-SA', 'ar-EG', 'ar'] };
let activeSpeech;
let speechOwner;
let activeMicrophone;
let sequence = 0;

export function cancelMicrophone() {
  activeMicrophone?.();
}

export function availableVoices(locale, remote) {
  return (window.speechSynthesis?.getVoices() ?? []).filter(
    voice => voice.lang.toLowerCase().split(/[-_]/)[0] === locale && (remote || voice.localService === true),
  );
}

function selectVoice(locale, remote, preferred) {
  return preferredVoice(availableVoices(locale, remote), voiceLanguages[locale], preferred);
}

export function waitForVoices(locale, remote, timeout = 1600) {
  const driver = window.speechSynthesis;
  const initial = availableVoices(locale, remote);
  if (initial.length || !driver) return Promise.resolve(initial);
  return new Promise(resolve => {
    let poll;
    let timer;
    function finish(voices) {
      clearInterval(poll);
      clearTimeout(timer);
      driver.removeEventListener?.('voiceschanged', check);
      resolve(voices);
    }
    function check() {
      const voices = availableVoices(locale, remote);
      if (voices.length) finish(voices);
    }
    poll = setInterval(check, 100);
    timer = setTimeout(() => finish(availableVoices(locale, remote)), timeout);
    driver.addEventListener?.('voiceschanged', check);
    check();
  });
}

export function stopSpeech(owner) {
  if (owner && owner !== speechOwner) return;
  sequence += 1;
  const driver = window.speechSynthesis;
  const hasUtterance = activeSpeech || driver?.pending || driver?.speaking;
  activeSpeech?.('canceled');
  speechOwner = undefined;
  audioPriority('voice', false);
  if (hasUtterance) driver?.cancel();
}

export function setSpeechPaused(owner, paused) {
  const driver = window.speechSynthesis;
  const method = paused ? 'pause' : 'resume';
  if (!activeSpeech || speechOwner !== owner || typeof driver?.[method] !== 'function') return false;
  driver[method]();
  return true;
}

export async function speak(text, locale, preferences, remote, speaking, onError, {owner, onFinish} = {}) {
  const driver = window.speechSynthesis;
  if (preferences.voiceEnabled === false) return 'voiceDisabled';
  if (!driver || !window.SpeechSynthesisUtterance || !text.trim()) return 'voiceUnavailable';
  stopSpeech();
  activeMicrophone?.();
  const request = sequence;
  speechOwner = owner;
  audioPriority('voice', true);
  let voice = selectVoice(locale, remote, preferences.voice);
  if (!voice) {
    await waitForVoices(locale, remote);
    if (request !== sequence) return 'canceled';
    voice = selectVoice(locale, remote, preferences.voice);
  }
  if (!voice) {
    speechOwner = undefined;
    audioPriority('voice', false);
    return 'voiceUnavailable';
  }
  const utterance = new SpeechSynthesisUtterance(prepareSpeechText(text));
  const {rate, pitch} = voiceDelivery(locale, preferences.voiceProfile);
  utterance.voice = voice;
  utterance.lang = voice.lang;
  utterance.rate = rate;
  utterance.pitch = pitch;
  utterance.volume = preferences.volume ?? .8;
  let watchdog;
  function finish(reason) {
    clearTimeout(watchdog);
    if (activeSpeech !== finish) return;
    activeSpeech = undefined;
    speechOwner = undefined;
    audioPriority('voice', false);
    speaking?.(false);
    onFinish?.(reason);
  }
  activeSpeech = finish;
  utterance.onstart = () => {
    if (request !== sequence) return;
    clearTimeout(watchdog);
    speaking?.(true);
  };
  utterance.onend = () => finish('ended');
  utterance.onerror = event => {
    if (request !== sequence) return;
    finish('error');
    if (!['canceled', 'interrupted'].includes(event.error)) onError?.();
  };
  watchdog = setTimeout(() => {
    finish('error');
    driver.cancel();
    onError?.();
  }, 3500);
  try {
    driver.resume?.();
    driver.speak(utterance);
  } catch {
    finish('error');
    return 'voiceError';
  }
  return '';
}

const remoteLanguages = { ...voiceLanguages, ar: 'ar-SA' };
const localErrors = new Set(['language-not-supported', 'service-not-allowed']);
const retryableLocalStatus = new Set(['micNoSpeech', 'micNotRecognized', 'micFailed', 'micNetwork', 'micLanguageUnavailable']);
const microphoneErrors = {
  'not-allowed': 'micDenied',
  'service-not-allowed': 'micServiceDenied',
  'language-not-supported': 'micServiceLanguage',
  'audio-capture': 'micNoDevice',
  network: 'micNetwork',
};

export async function recognitionSupport(browser, locale) {
  const constructors = [...new Set([browser.SpeechRecognition, browser.webkitSpeechRecognition])];
  const drivers = constructors.flatMap(Recognition => {
    try {
      const engine = new Recognition();
      if (typeof engine.start === 'function') return [{Recognition, engine}];
    } catch { /* A browser can expose a constructor without an available engine. */ }
    return [];
  });
  const remote = drivers[0]?.Recognition;
  const localDrivers = drivers.filter(({Recognition, engine}) =>
    'processLocally' in engine && typeof Recognition.available === 'function',
  );
  if (!localDrivers.length) return {remote, status: remote ? 'micLocalUnsupported' : 'micUnsupported'};

  const checked = await Promise.all(localDrivers.flatMap(({Recognition}) => localLanguageChoices[locale].map(async lang => {
    const options = {langs: [lang], processLocally: true};
    try { return {Recognition, lang, options, state: await Recognition.available(options)}; }
    catch { return {state: 'unchecked'}; }
  })));
  const local = checked.find(item => item.state === 'available');
  if (local) return {local, remote, status: 'microphoneReady'};
  const install = checked.find(item => item.state === 'downloadable' && typeof item.Recognition.install === 'function');
  const status = checked.some(item => item.state === 'downloading') ? 'micDownloading'
    : install ? 'micDownload' : checked.every(item => item.state === 'unchecked') ? 'micCheckFailed' : 'micLanguageUnavailable';
  return {remote, status, install};
}

export function useSpeech(locale, allowRemote, scope) {
  const operation = useRef(null);
  const latest = useRef(null);
  const lastResult = useRef(null);
  const [support, setSupport] = useState(null);
  const [refresh, setRefresh] = useState(0);
  const [installing, setInstalling] = useState(false);
  const [active, setActive] = useState(false);
  const [listening, setListening] = useState(false);
  const [mode, setMode] = useState('');
  const [status, setStatus] = useState('');
  const [recognized, setRecognized] = useState('');
  const capability = support?.locale === locale ? support.result : null;

  useEffect(() => {
    let live = true;
    const request = recognitionSupport(window, locale);
    const entry = {locale, request, result: null};
    latest.current = entry;
    request.then(result => {
      if (!live) return;
      entry.result = result;
      setSupport(entry);
    });
    return () => { live = false; };
  }, [locale, refresh]);

  useEffect(() => {
    lastResult.current = null;
    setRecognized('');
    setStatus('');
    setMode('');
    return () => operation.current?.abort();
  }, [locale, allowRemote, scope]);

  useEffect(() => {
    if (capability?.status !== 'micDownloading' || installing) return;
    const timer = setTimeout(() => setRefresh(value => value + 1), 2000);
    return () => clearTimeout(timer);
  }, [capability, installing]);

  async function start(onResult, onlineOnly = false) {
    if (operation.current) return;
    lastResult.current = onResult;
    stopSpeech();
    activeMicrophone?.();
    setRecognized('');
    setStatus('microphoneChecking');
    setMode('');
    setActive(true);
    audioPriority('microphone', true);

    let recognition;
    let timer;
    let speechDetected = false;
    let started = false;
    function noAnswer() {
      return speechDetected ? 'micNotRecognized' : 'micNoSpeech';
    }
    function release() {
      clearTimeout(timer);
      if (activeMicrophone === abort) {
        activeMicrophone = undefined;
        audioPriority('microphone', false);
      }
      if (operation.current === session) {
        operation.current = null;
        setActive(false);
        setListening(false);
      }
    }
    function abort() {
      release();
      setStatus('');
      try { recognition?.abort(); } catch { /* The browser may already have stopped. */ }
    }
    function stop() {
      if (!started) {
        abort();
        setStatus('');
      } else {
        setStatus('microphoneProcessing');
        try { recognition.stop(); } catch { abort(); setStatus('micFailed'); }
      }
    }
    const session = {abort, stop};
    operation.current = session;
    activeMicrophone = abort;

    const probe = latest.current?.locale === locale ? latest.current : null;
    const result = probe?.result ?? await (probe?.request ?? recognitionSupport(window, locale));
    if (operation.current !== session) return;
    const remote = allowRemote && result.remote ? {Recognition: result.remote, lang: remoteLanguages[locale]} : null;

    function listen(driver, local) {
      let engine;
      let retryOnline = false;
      setMode(local ? 'local' : 'remote');
      try {
        engine = new driver.Recognition();
        recognition = engine;
        if ('processLocally' in engine) engine.processLocally = local;
        if (local && engine.processLocally !== true) throw new Error('Local speech is unavailable');
        engine.lang = driver.lang;
        engine.interimResults = true;
        engine.maxAlternatives = 1;
        engine.continuous = false;

        const current = () => operation.current === session && recognition === engine;
        function watchdog(delay, capturePending = false) {
          clearTimeout(timer);
          timer = setTimeout(() => {
            if (!current()) return;
            abort();
            setStatus(capturePending ? 'micCaptureTimeout' : noAnswer());
          }, delay);
        }
        engine.onaudiostart = () => {
          if (!current()) return;
          started = true;
          setListening(true);
          setStatus('listening');
          watchdog(12000);
        };
        engine.onspeechstart = () => {
          if (!current()) return;
          speechDetected = true;
          watchdog(15000);
        };
        engine.onspeechend = () => {
          if (!current()) return;
          speechDetected = true;
          setStatus('microphoneProcessing');
          watchdog(10000);
        };
        engine.onend = () => {
          if (!current()) return;
          if (retryOnline) {
            clearTimeout(timer);
            started = false;
            setListening(false);
            listen(remote, false);
            return;
          }
          release();
          setStatus(previous => ['microphoneChecking', 'listening', 'microphoneProcessing'].includes(previous)
            ? noAnswer() : previous);
        };
        engine.onerror = ({error}) => {
          if (!current()) return;
          if (local && localErrors.has(error)) {
            setRefresh(value => value + 1);
            if (remote) {
              retryOnline = true;
              setStatus('microphoneChecking');
              return;
            }
          }
          release();
          setStatus(error === 'no-speech' ? noAnswer() : error === 'aborted' ? '' : local && localErrors.has(error)
            ? 'micLanguageUnavailable' : microphoneErrors[error] || 'micFailed');
        };
        engine.onnomatch = () => {
          if (!current()) return;
          abort();
          setStatus('micNotRecognized');
        };
        engine.onresult = event => {
          if (!current()) return;
          const results = Array.from(event.results).filter(item => item[0]?.transcript?.trim());
          if (!results.length) return;
          speechDetected = true;
          const transcript = readableDigits(results.map(item => item[0].transcript.trim()).join(' '));
          setRecognized(transcript);
          if (results.some(item => item.isFinal === false)) return;
          release();
          try { engine.stop(); } catch { /* Single-utterance recognition may already be ending. */ }
          setStatus(onResult(transcript) === false ? 'micNotRecognized' : 'microphoneRecognized');
        };
        watchdog(60000, true);
        engine.start();
      } catch (error) {
        abort();
        setStatus(error?.name === 'NotAllowedError' ? 'micDenied' : 'micFailed');
      }
    }

    if (result.local && !onlineOnly) listen(result.local, true);
    else if (remote) listen(remote, false);
    else {
      release();
      setStatus(result.status);
    }
  }

  async function install() {
    const pack = capability?.install;
    if (!pack || installing || active) return;
    setInstalling(true);
    setStatus('');
    setMode('');
    setRecognized('');
    try {
      const installed = await pack.Recognition.install(pack.options);
      if (latest.current?.locale === locale) {
        setStatus(installed ? '' : 'micInstallFailed');
        setRefresh(value => value + 1);
      }
    } catch {
      if (latest.current?.locale === locale) setStatus('micInstallFailed');
    } finally {
      setInstalling(false);
    }
  }

  return {
    start, stop: () => operation.current?.stop(), cancel: () => operation.current?.abort(), active, listening, mode,
    status: installing ? 'micDownloading' : status,
    capability: capability?.status, recognized, install, canInstall: Boolean(capability?.install) && !installing && !active,
    remoteAvailable: Boolean(allowRemote && capability?.remote && !capability?.local),
    retryRemote: allowRemote && capability?.remote && !active && !installing && mode === 'local' && retryableLocalStatus.has(status)
      ? () => { if (lastResult.current) start(lastResult.current, true); } : null,
  };
}
