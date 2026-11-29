// =====================================================================
// נקודת הכניסה: מחכים לגופן ולתמונות, ומתחילים במסך הפתיחה
// =====================================================================
fit();
document.getElementById('rotateIcon').innerHTML = icon('phone');

// הגופן Heebo ארוז ב-assets/fonts/heebo.css. מחכים לו (עד 2 שניות) לפני הציור הראשון.
// אם הוא חסר, המשחק ממשיך עם גופן המערכת.
function loadFonts() {
  if (!document.fonts || !document.fonts.load) return Promise.resolve();
  const want = Promise.all([document.fonts.load('400 21px Heebo'), document.fonts.load('700 22px Heebo')])
    .then(() => { if (!document.fonts.check('700 22px Heebo')) console.warn('הגופן Heebo לא נמצא – ראו assets/fonts/README.md'); })
    .catch(() => { });
  return Promise.race([want, new Promise(r => setTimeout(r, 2000))]);
}

// המסכים שאפשר להיות בהם כשהמשחק נשמר
const SCENES = { kitchen: KitchenScene, world1: World1Scene, world2: World2Scene, world3: World3Scene };
const WORLD_SCENES = { 1: World1Scene, 2: World2Scene, 3: World3Scene };     // עולמות 4–5 יתווספו בהמשך
function sceneFor(st) { return SCENES[st.place && st.place.scene] || KitchenScene; }

// התמונות האמיתיות לקיר לא נמצאות ב-GitHub (פרטיות): טוענים אותן רק אם הן קיימות במחשב
let PHOTO_COUNT = 0;
const loadPhotos = () => Assets.load(['kitchen/photos_real'], true).then(([has]) => has &&
  Assets.load([0, 1, 2, 3].map(i => 'kitchen/photo_' + i), true, '.jpg').then(r => { PHOTO_COUNT = r.indexOf(false) < 0 ? r.length : r.indexOf(false); }));

Promise.all([
  loadFonts(), loadPhotos(),
  Assets.load([
    ...TITLE_IMAGES,
    'mai3_idle', 'mai3_glasses', 'mai3_cuddle',
    'lizzy_sit', 'lizzy_sleep', 'lizzy_purr',
    ...KITCHEN_IMAGES(), ...CLOSET_IMAGES(), ...WORLD1_IMAGES(), ...WORLD2_IMAGES(), ...WORLD3_IMAGES(), ...BATTLE_IMAGES(),
  ]),
]).then(() => {
  document.getElementById('loading').remove();
  Game.go(TitleScene);
  startLoop();
});

// אפליקציה במסך הבית (PWA, טיקט #1): ה-Service Worker שומר את המשחק בטלפון כדי שיעבוד בלי אינטרנט,
// ומוריד עדכון בפעם הבאה שפותחים. רק ב-https (GitHub Pages). מקומית – רק עם ?sw (לבדיקות), כדי שלא יפריע בפיתוח.
if ('serviceWorker' in navigator && (location.protocol === 'https:' || /[?&]sw\b/.test(location.search))) {
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(e => console.warn('Service Worker:', e)));
}
