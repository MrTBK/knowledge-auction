const SOUND_STORAGE_KEY = 'knowledge_auction_feedback_enabled';

let audioCtx: AudioContext | null = null;

export function isFeedbackEnabled(): boolean {
  try {
    const raw = localStorage.getItem(SOUND_STORAGE_KEY);
    return raw === null ? true : raw === 'true';
  } catch {
    return true;
  }
}

export function setFeedbackEnabled(enabled: boolean): void {
  try {
    localStorage.setItem(SOUND_STORAGE_KEY, String(enabled));
  } catch {
    // Ignore storage restrictions
  }
}

function getAudioContext(): AudioContext | null {
  if (typeof window === 'undefined') return null;
  if (!audioCtx) {
    const Ctor =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (Ctor) {
      audioCtx = new Ctor();
    }
  }
  if (audioCtx && audioCtx.state === 'suspended') {
    void audioCtx.resume().catch(() => {});
  }
  return audioCtx;
}

function tone(freq: number, durationSec: number, type: OscillatorType, gainVal = 0.08, delaySec = 0): void {
  const ctx = getAudioContext();
  if (!ctx) return;
  try {
    const now = ctx.currentTime + delaySec;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    gain.gain.setValueAtTime(0.001, now);
    gain.gain.exponentialRampToValueAtTime(gainVal, now + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.001, now + durationSec);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + durationSec + 0.02);
  } catch {
    // Ignore audio context errors on restricted devices
  }
}

function vibrate(ms: number): void {
  try {
    if (window.AndroidDb?.vibrateMs) {
      window.AndroidDb.vibrateMs(ms);
      return;
    }
    if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') {
      navigator.vibrate(ms);
    }
  } catch {
    // Ignore vibration errors
  }
}

export type FeedbackCue = 'bid' | 'pass' | 'tick' | 'success' | 'fail' | 'tap';

export function playFeedback(cue: FeedbackCue): void {
  if (!isFeedbackEnabled()) return;
  switch (cue) {
    case 'bid':
      tone(587.33, 0.08, 'triangle', 0.09);
      tone(783.99, 0.1, 'triangle', 0.08, 0.06);
      vibrate(25);
      break;
    case 'pass':
      tone(392.0, 0.1, 'sine', 0.07);
      tone(293.66, 0.14, 'sine', 0.07, 0.08);
      vibrate(35);
      break;
    case 'tick':
      tone(880, 0.045, 'square', 0.035);
      vibrate(15);
      break;
    case 'success':
      tone(523.25, 0.1, 'triangle', 0.1);
      tone(659.25, 0.1, 'triangle', 0.1, 0.09);
      tone(783.99, 0.22, 'triangle', 0.11, 0.18);
      vibrate(70);
      break;
    case 'fail':
      tone(246.94, 0.16, 'sawtooth', 0.07);
      tone(196.0, 0.28, 'sawtooth', 0.08, 0.15);
      vibrate(90);
      break;
    case 'tap':
      tone(660, 0.04, 'sine', 0.04);
      vibrate(15);
      break;
  }
}
