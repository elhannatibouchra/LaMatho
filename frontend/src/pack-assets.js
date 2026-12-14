import numeria from '../../lamatho_pack1/config/numeria.json';
import geometria from '../../lamatho_pack1/config/geometria.json';
import matheoria from '../../lamatho_pack1/config/matheoria.json';
import home from '../../lamatho_pack1/config/home.json';
import characters from '../../lamatho_pack2/config/characters.json';
import rewards from '../../lamatho_pack2/config/rewards.json';
import '../../lamatho_pack2/src/characters.css';

const scenery = import.meta.glob([
  '../../lamatho_pack1/assets/worlds/**/*.{svg,webp}',
  '../../lamatho_pack1/assets/shared/icons/*.svg',
  '../../lamatho_pack1/assets/shared/*.{svg,webp}',
], { eager: true, query: '?url&no-inline', import: 'default' });
const medals = import.meta.glob('../../lamatho_pack2/assets/rewards/*.svg', {
  eager: true, query: '?url&no-inline', import: 'default',
});

export const packArt = (path) => scenery['../../lamatho_pack1/' + path];
export const scenes = { numeria, geometria, matheoria };
export const homeArt = packArt(home.background);
export const emblem = packArt(home.emblem);
export const worldThumb = Object.fromEntries(home.worlds.map((item) => [item.id, packArt(item.thumbnail)]));
// Precomposited Pack 1 scenery for activity screens. The world map still uses the original layers.
export const coursePanoramas = Object.fromEntries(Object.keys(scenes).map(id => [id,
  `url("${packArt('assets/worlds/' + id + '/activity-panorama.webp')}")`,
]));
export const characterOptions = characters;
export const rewardOptions = Object.fromEntries(rewards.rewards.map((reward) => [reward.reward_id, reward.avatar_preset]));
export const rewardArt = (id) => medals['../../lamatho_pack2/assets/rewards/' + id + '.svg'];
