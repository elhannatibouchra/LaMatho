import { avatarSvg, companionSvg, palettes, svgDataUri } from '../../lamatho_pack2/src/characters.mjs';
import figures from '../../content/geometry.json';
import { characterOptions, packArt, rewardArt, rewardOptions } from './pack-assets';

const iconFiles = {
  map: 'map', check: 'check', left: 'arrow-left', right: 'arrow-right', play: 'play',
  sound: 'sound', mic: 'mic', star: 'star', book: 'book', lock: 'lock', gift: 'chest',
};
const icons = {
  close: <path d="m6 6 12 12M18 6 6 18"/>,
  pause: <path d="M8 5v14M16 5v14"/>,
  stop: <rect x="6" y="6" width="12" height="12" rx="2"/>,
  replay: <><path d="M3 11a9 9 0 1 1 2 7M3 5v6h6"/></>,
  captions: <><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 11h4m2 0h4M7 15h10"/></>,
  home: <><path d="m3 11 9-8 9 8"/><path d="M5 10v10h14V10m-10 10v-6h6v6"/></>,
  person: <><circle cx="12" cy="8" r="3.5"/><path d="M4 21v-1a8 8 0 0 1 16 0v1"/></>,
  settings: <><circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2.1 2.1m9.8 9.8L19 19M5 19l2.1-2.1m9.8-9.8L19 5"/><circle cx="12" cy="12" r="7"/></>,
  globe: <><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></>,
  spark: <path d="m12 2 2.7 7.3L22 12l-7.3 2.7L12 22l-2.7-7.3L2 12l7.3-2.7Z"/>,
  clock: <><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></>,
  target: <><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></>,
};
export function Icon({ name, size = 22 }) {
  const file = iconFiles[name];
  if (file) return <img className="pack-icon" alt="" width={size} height={size} src={packArt('assets/shared/icons/' + file + '.svg')}/>;
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">{icons[name]}</svg>;
}

const oldColors = { peach: 'coral', mint: 'green', lilac: 'purple', sky: 'blue', honey: 'gold' };
const oldEyes = { dots: 'round', happy: 'oval' };
const oldExpressions = { smile: 'happy', curious: 'thinking' };
const oldCompanions = { comet: 'spark', petal: 'orbit' };
export const colors = Object.fromEntries(Object.entries(palettes).map(([key, shades]) => [key, shades[1]]));
export const defaultAvatar = {
  ...characterOptions.avatar.default, eyes: 'round', expression: 'happy', companion: 'spark',
};

export function normalizeAvatar(avatar) {
  return {
    ...defaultAvatar, ...avatar,
    color: oldColors[avatar.color] ?? avatar.color ?? defaultAvatar.color,
    eyes: oldEyes[avatar.eyes] ?? avatar.eyes ?? defaultAvatar.eyes,
    expression: oldExpressions[avatar.expression] ?? avatar.expression ?? defaultAvatar.expression,
    companion: oldCompanions[avatar.companion] ?? avatar.companion ?? defaultAvatar.companion,
  };
}

export function AvatarArt({ avatar = defaultAvatar, walking = false, celebratory = false }) {
  const look = normalizeAvatar(avatar);
  const rewards = look.accessory_ids.filter((id) => rewardOptions[id]);
  return <div className={'avatar-art ' + (celebratory ? 'lam-character-celebrate' : walking ? 'lam-character-walk' : 'lam-character-idle')}>
    <img className="lam-character-art" src={svgDataUri(avatarSvg({ ...look, expression: celebratory ? 'celebrate' : look.expression }))} alt=""/>
    {rewards.length > 0 && <span className="equipped-medals">
      {rewards.map((id) => <img src={rewardArt(id)} alt="" key={id}/>)}
    </span>}
  </div>;
}

export function CompanionArt({ kind = 'spark', expression = 'happy' }) {
  return <div className={'companion-art ' + (expression === 'speaking' ? 'lam-character-speaking' :
    expression === 'celebrate' ? 'lam-character-celebrate' : 'lam-companion-float')}>
    <img className="lam-character-art" src={svgDataUri(companionSvg({ kind: oldCompanions[kind] || kind, expression }))} alt=""/>
  </div>;
}

const fill = { square: '#b377f7', rectangle: '#5cc5f9', rhombus: '#ff99c9', triangle: '#ffcc53' };

export function ShapeArt({ figure, angles = false }) {
  return <svg viewBox="0 0 70 70" aria-hidden="true">
    <g className="shape-rotation" style={{ transform: 'rotate(' + figure.turn + 'deg)' }} stroke="#202d58" strokeWidth="2.2" fill={fill[figure.shape]} strokeLinejoin="round">
      <polygon points={figures[figure.shape].map((point) => point.join(',')).join(' ')}/>
      {angles && figure.shape === 'square' && <path fill="none" strokeWidth="1.4" d="M18 25h7v-7m20 0v7h7m0 20h-7v7m-20 0v-7h-7"/>}
    </g>
  </svg>;
}
