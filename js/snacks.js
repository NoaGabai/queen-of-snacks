/* The five legendary snacks (art-bible 8.7, art-snacks.md) — one file for all of them.
   Same rules as icons.js: 12×12, outline 'o' #3A2618, light from top-left, shown at ×3.
   Load AFTER icons.js: it adds its colours to ICON_PAL and its icons to ICONS,
   so icon('cheetos') etc. work everywhere. Templates: __ICONS__ = icons.js + snacks.js.
   Ticket: אייקוני הנישנושים האגדיים (01.12.2026). */
const SNACK_PAL = {
  // chips (wavy, warm gold — from Noa's reference photo)
  J:'#F4C45C', j:'#C8862C', I:'#FFE9A8', i:'#A86A24',
  // cheetos "kaafa" (hand-shaped puffs — from Noa's reference photo)
  A:'#F2B140', Z:'#FFD27A', X:'#C9822A',
  // existing ICON_PAL letters also used here: V Y R W (popcorn), C K W e (kinder), C c Q W T (sufganiya)
};
const SNACK_INFO = [
  { id:'popcorn',   he:'פופקורן',            world:1, boss:'הבצל הירוק הגדול' },
  { id:'chips',     he:"תפוצ'יפס",           world:2, boss:'החמוץ' },
  { id:'kinder',    he:'אצבעות קינדר',       world:3, boss:'החציל' },
  { id:'cheetos',   he:"צ'יטוס כאפה",        world:4, boss:'דג נא' },
  { id:'sufganiya', he:'סופגניה בלי כלום',   world:5, boss:'האבוקדו' },
];
const SNACKS = {
  // world 1: popcorn bucket
  popcorn: [
    '..oo.oo.oo..',
    '.oVVoVVoVVo.',
    'oVVVVVVVVVVo',
    'oVYVVYVVVYVo',
    '.oRRWWRRWWo.',
    '.oRRWWRRWWo.',
    '.oRRWWRRWWo.',
    '..oRWWRRWo..',
    '..oRWWRRWo..',
    '..oRWWRRWo..',
    '..oooooooo..',
    '............'],
  // world 2: two wavy (ridged) chips — redrawn 01.12 from the reference photo
  chips: [
    '............',
    '...oooooo...',
    '...ojIJjjo..',
    '..ojjIJjIJo.',
    '...oIJjIIJjo',
    '..ooJjjIJjIo',
    '.ojIojJJJjIo',
    'oJjIJoojjJoo',
    'oJjIJjIooo..',
    'oJjIJjjJo...',
    '.oojijoo....',
    '..oooo......'],
  // world 3: two chocolate fingers with white filling (was inline in battle_screen.html)
  kinder: [
    '..oooo......',
    '..oCKo.oooo.',
    '..oKKo.oCKo.',
    '..oWeo.oKKo.',
    '..oWeo.oWeo.',
    '..oKKo.oWeo.',
    '..oKKo.oKKo.',
    '..oWeo.oKKo.',
    '..oWeo.oWeo.',
    '..oKKo.oWeo.',
    '..oooo.oKKo.',
    '.......oooo.'],
  // world 4: cheetos "kaafa" — a hand: 3 fingers up, thumb, hole in the middle
  cheetos: [
    '...oo.oo.oo.',
    '..oZAoZAoZAo',
    '..oAAoAAoAXo',
    '..oAAoAAoAXo',
    '..oAAAAAoAXo',
    'ooAAAAAAAAXo',
    'oZAAAooAAAXo',
    'oAAAo..oAXo.',
    '.oAAo..oAXo.',
    '.oXAAooAXXo.',
    '..oXXXXXXo..',
    '...oooooo...'],
  // world 5 / finale: plain sufganiya, side view — the widest of the five
  sufganiya: [
    '............',
    '............',
    '...oooooo...',
    '..oWWTWWWo..',
    '.oWTWWWTWWo.',
    'oCWWTWWWTWCo',
    'oCCWCCWCCCCo',
    'oQQQQQQQQQQo',
    'oCCCCCCCCCco',
    '.occcccccco.',
    '..oooooooo..',
    '............'],
};
Object.assign(ICON_PAL, SNACK_PAL);
Object.assign(ICONS, SNACKS);
