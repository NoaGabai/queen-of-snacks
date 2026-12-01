// =====================================================================
// בדיקות לנישנושים האגדיים (art-snacks.md): אייקונים, המדף במטבח, כפתור הזהב, וחלונית הניצחון על בוס.
// איך מריצים: פותחים את המשחק (שרת מקומי), ובקונסול:
//   await import('/tests/snacks.test.js').then(m => m.run())      ({ pump: true } כשהחלון מוסתר)
// הבדיקות משתמשות במשבצת 2 (השלישית) – היא נמחקת בסוף.
// טיקט: אייקוני הנישנושים האגדיים (#37).
// =====================================================================

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function until(fn, ms = 6000, step = 50) { const t0 = performance.now(); while (performance.now() - t0 < ms) { try { if (fn()) return true; } catch (_) { } await sleep(step); } return false; }
function press(k) { const b = [...document.querySelectorAll(`[data-k="${k}"]`)].filter(e => !e.disabled && e.offsetParent).pop(); if (!b) return false; b.click(); return true; }
// מתחילים קרב ומחכים לקרב החדש (יש האפלה לפני שהוא נכנס, אז הקרב הקודם עוד על המסך)
async function startBattle(key, opts = {}) {
  const bid = BattleScene.bid; BattleScene.start(key, { onWin() { }, onFlee() { }, onLose() { }, ...opts });
  return until(() => Game.scene === BattleScene && BattleScene.bid !== bid && Game.fade === 0 && !BattleScene.S.busy, 4000);
}
const imgLoaded = src => new Promise(r => { const i = new Image(); i.onload = () => r(i.naturalWidth); i.onerror = () => r(0); i.src = src; });

function freshSave(legendary) {
  Save.startNew(2); Object.assign(Save.state, {
    level: 7, xp: 330, unlockedWorlds: 4, legendary, flags: { kitchenIntro: true, tut1: true, tut2: true, tut3: true },
    moves: ['pretzel', 'cuddle', 'choc_bite', 'choc_syrup'], place: { scene: 'kitchen', x: 300, y: 150 },
  }); Stats.refill(Save.state); Save.saveNow();
}

export async function run({ pump = false, fps = 60 } = {}) {
  const res = [], errs = []; window.__testLog = res;
  const onErr = e => errs.push(String(e.message || e.reason || e));
  window.addEventListener('error', onErr); window.addEventListener('unhandledrejection', onErr);
  const pumpId = pump ? setInterval(() => { Game.update(1 / fps); Game.draw(); Input.endFrame(); }, 16) : null;
  const T = async (name, fn) => { try { res.push([(await fn()) ? 'עבר' : 'נכשל', name]); } catch (e) { res.push(['שגיאה', name + ' – ' + e.message]); } };
  const IDS = ['popcorn', 'chips', 'kinder', 'cheetos', 'sufganiya'];

  // ----- אייקונים
  await T('חמשת הנישנושים ב-ICONS (מ-snacks.js), 12×12', async () => IDS.every(k => ICONS[k] && ICONS[k].length === 12 && ICONS[k].every(r => r.length === 12)));
  await T('הצבעים החדשים נוספו לפלטה (J j I i A Z X)', async () => 'JjIiAZX'.split('').every(c => ICON_PAL[c]));
  await T('icons.js בלי פופקורן/תפוצ׳יפס/קינדר משלו: 39 + 5 = 44 אייקונים', async () => Object.keys(ICONS).length === 44 && SNACKS.chips === ICONS.chips);
  await T('כל חמשת האייקונים מצוירים (icon() מחזיר תמונה)', async () => (await Promise.all(IDS.map(k => imgLoaded(iconURL(k))))).every(w => w === 12));
  await T('7 האייקונים של הטלפון והשמירות: הגרסה המעוצבת', async () => ICONS.disk[1] === '.oDDSSSSDDo.' && ICONS.heart[2] === 'oRWRRRRo' && ICONS.map[2] === 'oVVVoCCCoVVo');

  // ----- המדף במטבח
  await T('המדף: 5 תמונות נישנוש ו-5 צלליות נטענו', async () => [0, 1, 2, 3, 4].every(i => Assets.get('kitchen/snack_' + i) && Assets.get('kitchen/snack_slot_' + i)));
  for (const [name, leg] of [['מדף ריק', []], ['אחרי עולם 1', [0]], ['אחרי עולם 3', [0, 1, 2]]]) {
    await T(`המדף ${name}: המטבח מצייר בלי שגיאות`, async () => { freshSave(leg); Game.goClean(KitchenScene, { instant: true }); await sleep(300); Game.draw(); return Game.scene === KitchenScene; });
  }

  // ----- כפתור הזהב עם 3 נישנושים
  await T('כפתור הזהב: 3 כפתורים (קינדר, תפוצ׳יפס, פופקורן) עם האייקונים', async () => {
    freshSave([0, 1, 2]); await startBattle('pepper');
    BattleScene.S.mai.snack = 100; BattleScene.render(); await sleep(100);
    const b = [...document.querySelectorAll('.battle .special')].filter(x => !x.hidden);
    return b.length === 3 && ['special0', 'special1', 'special2'].every(k => document.querySelector(`[data-k="${k}"] img`));
  });
  for (const [i, k] of [[0, 'פופקורן'], [1, 'תפוצ׳יפס'], [2, 'אצבעות קינדר']]) {
    await T(`כפתור הזהב: ${k} עובד`, async () => {
      await startBattle('zucchini');
      const B = BattleScene; B.S.en.cur = 999; B.S.en.hp = 999; B.S.mai.snack = 100; B.render(); await sleep(50);
      press('special' + i); await until(() => B.S.en.cur < 999, 4000); const ok = B.S.en.cur < 999 && B.S.mai.snack < 100;   // המד התרוקן (ומתמלא קצת מהפגיעה עצמה)
      await until(() => !B.S.busy, 8000); return ok;
    });
  }

  // ----- ניצחון על כל בוס: הנישנוש בגדול עם הילה
  for (const [key, id, he] of [['onion', 'popcorn', 'פופקורן'], ['pickle', 'chips', 'תפוצ׳יפס'], ['eggplant', 'kinder', 'אצבעות קינדר']]) {
    await T(`ניצחון על ${ENEMIES[key].he}: ${he} בגדול (${id}_halo.png, ×3)`, async () => {
      freshSave([0, 1, 2].slice(0, ENEMIES[key].legendary));
      await startBattle(key);
      const B = BattleScene; B.S.en.cur = 1; B.S.en.step = 0; B.S.en.pattern = [{ t: 'atk', v: 1 }]; B.render(); press('mv0');
      await until(() => !document.querySelector('.result').hidden, 9000); await sleep(300);
      const r = document.querySelector('.result'), im = r.querySelector('img.snackBig');
      const ok = im && im.getAttribute('src') === `assets/snacks/${id}_halo.png` && im.naturalWidth === 64 && Math.round(Screen.rectUI(im).width) === 192;
      const leg = r.querySelector('.legend'), noSmall = leg && leg.textContent.includes(he) && !leg.querySelector('img');
      const p = Screen.localRect(r), vw = Screen.rot ? innerHeight : innerWidth, vh = Screen.rot ? innerWidth : innerHeight;
      const inside = p.top >= -1 && p.bottom <= vh + 1 && p.left >= -1 && p.right <= vw + 1;
      return ok && noSmall && inside;
    });
  }
  await T('5 התמונות הגדולות (עם הילה ובלי) קיימות, 64×64', async () => (await Promise.all(IDS.flatMap(k => [`assets/snacks/${k}.png`, `assets/snacks/${k}_halo.png`]).map(imgLoaded))).every(w => w === 64));

  window.removeEventListener('error', onErr); window.removeEventListener('unhandledrejection', onErr);
  Game.goClean(TitleScene, { instant: true }); Save.remove(2); if (pumpId) clearInterval(pumpId);
  return { passed: res.filter(r => r[0] === 'עבר').length, total: res.length, failed: res.filter(r => r[0] !== 'עבר'), consoleErrors: errs };
}
