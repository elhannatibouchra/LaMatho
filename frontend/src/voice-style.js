export const voiceProfiles = ['warm', 'bright', 'calm'];
export const defaultVoiceProfile = 'warm';

const delivery = {
  fr: {warm: [.92, 1.06], bright: [.99, 1.12], calm: [.83, 1.01]},
  en: {warm: [.94, 1.05], bright: [1, 1.11], calm: [.85, 1]},
  ar: {warm: [.89, 1.04], bright: [.96, 1.09], calm: [.81, 1]},
};

export function voiceDelivery(locale, profile) {
  const options = delivery[locale] || delivery.fr;
  const [rate, pitch] = options[profile] || options[defaultVoiceProfile];
  return {rate, pitch};
}

export function preferredVoice(voices, localeTag, preferred) {
  const normalize = tag => tag?.toLowerCase().replaceAll('_', '-');
  // Voice names are only a hint. The runtime does not expose a quality score.
  const natural = /\b(natural|enhanced|premium|neural)\b/i;
  const score = voice => Number(voice.localService === true) * 16
    + Number(natural.test(voice.name || '')) * 4
    + Number(normalize(voice.lang) === normalize(localeTag)) * 2 + Number(Boolean(voice.default));
  return voices.find(voice => voice.voiceURI === preferred)
    || voices.reduce((best, next) => !best || score(next) > score(best) ? next : best, undefined);
}

export function prepareSpeechText(text) {
  return text.trim().replace(/(?<!\.)([.!?؟…])[ \t]*\.(?!\.)(?=\s|$)/g, '$1')
    .replace(/[\t\r\n ]+/g, ' ');
}

export function encouragementKey(seed = '') {
  const index = Array.from(String(seed)).reduce((count, letter) => (count + letter.codePointAt(0)) % 3, 0);
  return ['voiceWellDoneStep', 'voiceWellDoneFound', 'voiceWellDoneTry'][index];
}
