const scores = {
  correct: [[523, .12], [659, .18]],
  streak: [[523, .1], [659, .1], [784, .2]],
  xp: [[659, .12], [880, .17]],
  level: [[392, .12], [523, .12], [659, .12], [784, .25]],
  unlock: [[440, .12], [587, .12], [740, .2]],
  bonus: [[392, .12], [494, .12], [659, .14], [988, .25]],
  reward: [[659, .1], [880, .1], [1047, .22]],
};

let context;
let channel;
let voiceActive = false;
let micActive = false;
let until = 0;

export function unlockAudio() {
  const Audio = window.AudioContext || window.webkitAudioContext;
  if (!Audio) return;
  try {
    context ??= new Audio();
    if (context.state === 'suspended') return context.resume().catch(() => {});
  } catch { /* Text remains available. */ }
}

export function stopEffects() {
  channel?.disconnect();
  channel = undefined;
  until = 0;
}

export function audioPriority(kind, active) {
  if (kind === 'voice') voiceActive = active;
  if (kind === 'microphone') micActive = active;
  if (active) stopEffects();
}

export const speechHasPriority = () => voiceActive || micActive;

export function playEffects(events, prefs) {
  if (!prefs.effectsEnabled || !prefs.effectsVolume || voiceActive || micActive
      || !context || context.state !== 'running') return 0;
  const notes = events.flatMap(event => scores[event] || []);
  if (!notes.length) return 0;
  if (!channel) {
    channel = context.createGain();
    channel.connect(context.destination);
  }
  let start = Math.max(context.currentTime, until);
  if (start - context.currentTime > .6) return 0;
  for (const [frequency, duration] of notes) {
    const oscillator = context.createOscillator();
    const envelope = context.createGain();
    oscillator.type = 'sine';
    oscillator.frequency.value = frequency;
    oscillator.connect(envelope);
    envelope.connect(channel);
    envelope.gain.setValueAtTime(.0001, start);
    envelope.gain.linearRampToValueAtTime(.12 * prefs.effectsVolume, start + .014);
    envelope.gain.exponentialRampToValueAtTime(.0001, start + duration);
    oscillator.onended = () => { oscillator.disconnect(); envelope.disconnect(); };
    oscillator.start(start);
    oscillator.stop(start + duration);
    start += duration + .025;
  }
  until = start;
  return Math.ceil((until - context.currentTime) * 1000);
}
