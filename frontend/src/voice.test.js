import { afterEach, describe, expect, it, vi } from 'vitest';
import { availableVoices, recognitionSupport, speak, stopSpeech } from './voice';
import { defaultVoiceProfile, preferredVoice, prepareSpeechText, voiceDelivery, voiceProfiles } from './voice-style';

afterEach(() => { if (typeof window !== 'undefined') stopSpeech(); vi.unstubAllGlobals(); });

function installVoices() {
  const voices = [
    { lang: 'fr-FR', localService: true, voiceURI: 'french-local' },
    { lang: 'fr-FR', localService: false, voiceURI: 'french-remote' },
    { lang: 'ar-SA', localService: true, voiceURI: 'arabic-local' },
  ];
  const synthesis = { getVoices: () => voices, cancel: vi.fn(), speak: vi.fn() };
  vi.stubGlobal('window', { speechSynthesis: synthesis, SpeechSynthesisUtterance: true });
  vi.stubGlobal('SpeechSynthesisUtterance', class { constructor(text) { this.text = text; } });
  return synthesis;
}

describe('speech in local and adult modes', () => {
  it.each(['fr','en','ar'])('uses three distinct profiles and warm defaults in %s', locale => {
    const styles = voiceProfiles.map(profile => voiceDelivery(locale, profile));
    expect(new Set(styles.map(style => style.rate)).size).toBe(3);
    expect(voiceDelivery(locale)).toEqual(voiceDelivery(locale, defaultVoiceProfile));
  });

  it('prefers an enhanced local voice and preserves deliberate selection', () => {
    const ordinary = {lang:'fr-FR', voiceURI:'ordinary', name:'Ordinary', localService:true, default:true};
    const natural = {lang:'fr-CA', voiceURI:'natural', name:'Natural', localService:true};
    const online = {lang:'fr-FR', voiceURI:'online', name:'Neural', localService:false};
    expect(preferredVoice([ordinary, online, natural], 'fr-FR')).toBe(natural);
    expect(preferredVoice([ordinary, online, natural], 'fr-FR', 'ordinary')).toBe(ordinary);
  });

  it('keeps every word and number when cleaning narration pauses', () => {
    expect(prepareSpeechText('Observe. . 2,50 + 1,25 = 3,75. Puis compte… .')).toBe('Observe. 2,50 + 1,25 = 3,75. Puis compte…');
    expect(prepareSpeechText('Ready... Try it! .')).toBe('Ready... Try it!');
  });

  it('applies a selected profile and punctuation to the synthesis utterance', async () => {
    const driver = installVoices();
    await speak('Observe. . Puis compte.', 'fr', {voiceProfile:'calm'}, false);
    expect(driver.speak).toHaveBeenCalledWith(expect.objectContaining({rate:.83, pitch:1.01, text:'Observe. Puis compte.'}));
  });
  it('filters by locale and uses only explicitly local voices in local mode', async () => {
    const driver = installVoices();
    expect(availableVoices('fr', false).map((voice) => voice.voiceURI)).toEqual(['french-local']);
    expect(await speak('Un carré', 'fr', { voice: 'french-remote', volume: .5 }, false)).toBe('');
    expect(driver.speak).toHaveBeenCalledWith(expect.objectContaining({ lang: 'fr-FR', volume: .5, voice: expect.objectContaining({ localService: true }) }));
    expect(await speak('The square', 'en', { volume: 1 }, false)).toBe('voiceUnavailable');
    expect(driver.speak).toHaveBeenCalledTimes(1);
  });

  it('allows the chosen online voice when adult consent has already been applied', async () => {
    const driver = installVoices();
    expect(await speak('Carré', 'fr', { voice: 'french-remote', volume: .7 }, true)).toBe('');
    expect(driver.speak).toHaveBeenCalledWith(expect.objectContaining({ voice: expect.objectContaining({ localService: false }) }));
  });

  it('waits for voiceschanged and keeps the most recent lecture', async () => {
    const driver = installVoices();
    const voice = driver.getVoices()[0];
    let voices = [];
    const events = new EventTarget();
    driver.getVoices = () => voices;
    driver.addEventListener = events.addEventListener.bind(events);
    driver.removeEventListener = events.removeEventListener.bind(events);
    const old = speak('Ancienne lecture', 'fr', {}, false);
    const current = speak('Nouvelle lecture', 'fr', {}, false);
    voices = [voice];
    events.dispatchEvent(new Event('voiceschanged'));
    expect(await old).toBe('canceled');
    expect(await current).toBe('');
    expect(driver.speak).toHaveBeenCalledTimes(1);
    expect(driver.speak.mock.calls[0][0].text).toBe('Nouvelle lecture');
  });

  it('disables voice and reports synthesis errors separately', async () => {
    const driver = installVoices();
    expect(await speak('Carré', 'fr', {voiceEnabled: false}, false)).toBe('voiceDisabled');
    expect(driver.speak).not.toHaveBeenCalled();
    const error = vi.fn();
    await speak('Carré', 'fr', {}, false, null, error);
    driver.speak.mock.calls[0][0].onerror({error: 'audio-hardware'});
    expect(error).toHaveBeenCalledTimes(1);
  });

  it('leaves a finished utterance alone when reading in another language', async () => {
    const driver = installVoices();
    await speak('Carré', 'fr', {}, false);
    driver.speak.mock.calls[0][0].onend();
    await speak('مربع', 'ar', {}, false);
    expect(driver.cancel).not.toHaveBeenCalled();
    expect(driver.speak.mock.calls[1][0].lang).toBe('ar-SA');
  });
});

describe('recognition capability checks', () => {
  class LegacyRecognition { start() {} }
  class LocalRecognition extends LegacyRecognition {
    processLocally = false;
    static available = vi.fn(async ({langs}) => langs[0] === 'fr-CA' ? 'available' : 'unavailable');
  }

  it('selects an installed local pack even when only the prefixed constructor offers it', async () => {
    const result = await recognitionSupport({SpeechRecognition: LegacyRecognition, webkitSpeechRecognition: LocalRecognition}, 'fr');
    expect(result).toMatchObject({local: {Recognition: LocalRecognition, lang: 'fr-CA'}, remote: LegacyRecognition});
    expect(LocalRecognition.available).toHaveBeenCalledWith({langs: ['fr-CA'], processLocally: true});
  });

  it('distinguishes a legacy remote engine from a browser without recognition', async () => {
    expect(await recognitionSupport({webkitSpeechRecognition: LegacyRecognition}, 'en')).toEqual({remote: LegacyRecognition, status: 'micLocalUnsupported'});
    expect(await recognitionSupport({}, 'en')).toMatchObject({status: 'micUnsupported'});
  });

  it('reports a rejected availability check separately from an unavailable language', async () => {
    class Denied extends LocalRecognition {
      static available() { throw new DOMException('blocked', 'NotAllowedError'); }
    }
    expect(await recognitionSupport({SpeechRecognition: Denied}, 'ar')).toMatchObject({status: 'micCheckFailed'});
  });
});
