import { afterEach, expect, it, vi } from 'vitest';
import { audioPriority, playEffects, stopEffects, unlockAudio } from './audio';

afterEach(() => { stopEffects(); vi.unstubAllGlobals(); });

it('plays distinct events at the chosen volume and stays silent while voice or mic has priority', () => {
  const notes = [];
  const amplitudes = [];
  const silent = vi.fn();
  const node = () => ({connect() {}, disconnect: silent});
  class Driver {
    state = 'running';
    currentTime = 0;
    createGain() {
      return {...node(), gain: {setValueAtTime() {}, exponentialRampToValueAtTime() {},
        linearRampToValueAtTime: value => amplitudes.push(value)}};
    }
    createOscillator() {
      return {...node(), frequency: {}, start() { notes.push(this.frequency.value); }, stop() {}};
    }
  }
  vi.stubGlobal('window', {AudioContext: Driver});
  unlockAudio();
  const prefs = {effectsEnabled: true, effectsVolume: .4};
  expect(playEffects(['correct'], prefs)).toBeGreaterThan(0);
  const correct = notes.splice(0);
  stopEffects();
  expect(playEffects(['streak'], prefs)).toBeGreaterThan(0);
  const streak = notes.splice(0);
  expect(correct).not.toEqual(streak);
  stopEffects();
  expect(playEffects(['level','xp','unlock','bonus','reward'], prefs)).toBeGreaterThan(0);
  expect(notes.length).toBeGreaterThan(streak.length);
  expect(amplitudes.every(value => value === .048)).toBe(true);
  audioPriority('voice', true);
  expect(silent).toHaveBeenCalled();
  expect(playEffects(['correct'], prefs)).toBe(0);
  audioPriority('voice', false);
  audioPriority('microphone', true);
  expect(playEffects(['correct'], prefs)).toBe(0);
  audioPriority('microphone', false);
  expect(playEffects(['correct'], {...prefs, effectsEnabled: false})).toBe(0);
});
