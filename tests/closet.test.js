// =====================================================================
// בדיקות פונקציונליות לארון של מאי – רצות בתוך הדפדפן, על המשחק עצמו.
// איך מריצים: פותחים את המשחק (שרת מקומי), ובקונסול:
//   await import('/tests/closet.test.js').then(m => m.run())      ({ pump: true } כשהחלון מוסתר)
// הבדיקות משתמשות במשבצת 2 (השלישית) – היא נמחקת בסוף.
// טיקט #42 "הארון של מאי: בחירת מהלכים ואביזרים".
// =====================================================================

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function until(fn, ms = 5000, step = 50) { const t0 = performance.now(); while (performance.now() - t0 < ms) { try { if (fn()) return true; } catch (_) { } await sleep(step); } return false; }
function tap(x, y) {
  const R = Screen.rect, c = Screen.fromLocal(R.x + x / W * R.w, R.y + y / H * R.h);   // גם כשהדף מסובב
  const o = { clientX: c.x, clientY: c.y, pointerId: 7, pointerType: 'touch', button: 0, bubbles: true, cancelable: true };
  canvas.dispatchEvent(new PointerEvent('pointerdown', o)); canvas.dispatchEvent(new PointerEvent('pointerup', o));
}
function press(k) { const b = document.querySelector(`[data-k="${k}"]`); if (!b || b.disabled) return false; b.click(); return true; }
function key(code) { window.dispatchEvent(new KeyboardEvent('keydown', { code, bubbles: true })); return sleep(60).then(() => { window.dispatchEvent(new KeyboardEvent('keyup', { code, bubbles: true })); return sleep(60); }); }
const st = () => Save.state, info = () => document.querySelector('.closet .info').textContent, tabTxt = t => document.querySelector(`[data-k="tab:${t}"]`).textContent;

// אחרי עולם 2, רמה 6: התיק מלא, וביס שוקולד וסירופ שוקולד מחכים בארון
function freshSave() {
  Save.startNew(2); Object.assign(Save.state, {
    level: 6, xp: 250, unlockedWorlds: 3, legendary: [0, 1], flags: { kitchenIntro: true, tut1: true, tut2: true, tut3: true },
    moves: ['pretzel', 'cuddle', 'glasses', 'seeds'], movesUnlocked: ['pretzel', 'cuddle', 'glasses', 'seeds', 'choc_bite', 'cracker', 'salt_wave', 'choc_syrup', 'pancake'],
    accessories: ['slippers'], accessoriesOwned: ['pouch', 'slippers', 'choc_bracelet', 'snack_bag'], place: { scene: 'kitchen', x: 40, y: 130 },
  }); Stats.refill(Save.state); Save.saveNow();
}

export async function run({ pump = false, fps = 60 } = {}) {
  const res = [], errs = []; window.__testLog = res;
  const onErr = e => errs.push(String(e.message || e.reason || e));
  window.addEventListener('error', onErr); window.addEventListener('unhandledrejection', onErr);
  const pumpId = pump ? setInterval(() => { Game.update(1 / fps); Game.draw(); Input.endFrame(); }, 16) : null;
  const T = async (name, fn) => { try { res.push([(await fn()) ? 'עבר' : 'נכשל', name]); } catch (e) { res.push(['שגיאה', name + ' – ' + e.message]); } };

  freshSave();
  await T('כל 23 התמונות של הארון נטענו (רקע + מאי עם 0/1/2 אביזרים)', async () => CLOSET_IMAGES().length === 23 && CLOSET_IMAGES().every(n => Assets.get(n)));
  await T('במטבח: נגיעה בארון = מסך הארון', async () => {
    Game.goClean(KitchenScene, { instant: true }); await sleep(300);
    const [x0, y0, x1, y1] = ART.kitchen.stations.wardrobe; tap((x0 + x1) / 2, (y0 + y1) / 2);
    return until(() => Game.scene === ClosetScene && Game.fade === 0, 8000);
  });
  await T('לשוניות: "מהלכים 4/4" ו"אביזרים 1/2"', async () => tabTxt('moves').includes('4/4') && tabTxt('acc').includes('1/2'));
  await T('4 משבצות מלאות, 12 מהלכים ברשת', async () => document.querySelectorAll('.closet .act.slot').length === 4 && document.querySelectorAll('.closet .grid .act').length === 12);
  await T('מהלך נעול (טבסקו): "נפתח ברמה 7", לא נכנס', async () => { press('it:tabasco'); await sleep(50); return info().includes('נפתח ברמה') && info().includes('7') && !st().moves.includes('tabasco'); });
  await T('משבצות מלאות: ביס שוקולד לא מחליף לבד', async () => { press('it:choc_bite'); await sleep(50); return info().includes('מלאות') && !st().moves.includes('choc_bite') && st().moves.length === 4; });
  await T('נגיעה במשבצת מורידה (מטר גרעינים)', async () => { press('slot3'); await sleep(50); return !st().moves.includes('seeds') && tabTxt('moves').includes('3/4'); });
  await T('ביס שוקולד נכנס לתיק', async () => { press('it:choc_bite'); await sleep(50); return st().moves[3] === 'choc_bite' && tabTxt('moves').includes('4/4'); });
  await T('נגיעה במהלך מסומן מורידה אותו', async () => { press('it:glasses'); await sleep(50); return !st().moves.includes('glasses') && st().moves.length === 3; });
  await T('סירופ שוקולד נכנס, תיבת המידע מראה את האפקט', async () => { press('it:choc_syrup'); await sleep(50); return st().moves.includes('choc_syrup') && info().includes('ריפוי'); });
  await T('לפחות מהלך אחד תמיד נשאר', async () => {
    const keep = [...st().moves]; st().moves.splice(0, st().moves.length, 'pretzel'); ClosetScene.render();
    press('it:pretzel'); await sleep(50); const ok = st().moves.length === 1 && info().includes('לפחות');
    st().moves.splice(0, 1, ...keep); ClosetScene.render(); return ok;
  });
  await T('לשונית אביזרים: 2 משבצות, 6 אביזרים, מלחייה נעולה', async () => {
    press('tab:acc'); await sleep(50);
    return document.querySelectorAll('.closet .slots > *').length === 2 && document.querySelectorAll('.closet .grid .act').length === 6 && document.querySelector('[data-k="it:salt_shaker"]').classList.contains('locked');
  });
  await T('צמיד שוקולד: נלבש, ומאי מתחלפת (נעלי בית + צמיד)', async () => { press('it:choc_bracelet'); await sleep(50); return st().accessories.includes('choc_bracelet') && ClosetScene.maiImg() === 'closet/mai_slippers_bracelet' && ClosetScene.spark; });
  await T('שני אביזרים: שלישי לא נכנס', async () => { press('it:pouch'); await sleep(50); return !st().accessories.includes('pouch') && info().includes('שני אביזרים'); });
  await T('מורידים נעלי בית ← תיק נישנושים: "נישנושיםםםם!"', async () => {
    press('it:slippers'); await sleep(50); press('it:snack_bag'); await sleep(100);
    return ClosetScene.maiImg() === 'closet/mai_bracelet_bag' && [...document.querySelectorAll('.say.walk')].some(b => b.textContent.includes('נישנושים'));
  });
  await T('מקלדת: חץ + Enter בוחרים, Esc סוגר', async () => {
    // מבייגלה (מסומן) חץ למטה = הפריט שמתחתיו; Enter פעמיים = מוסיף/מוריד ומחזיר. אם המשבצות מלאות – מורידים קודם את הבייגלה
    press('tab:moves'); await sleep(50); Input.usedKeys = true; ClosetScene.L.focus.refresh('it:pretzel');
    if (st().moves.length >= CFG.closet.moves) { await key('Enter'); }
    await key('ArrowDown'); const k = ClosetScene.L.focus.cur && ClosetScene.L.focus.cur.dataset.k, id = k && k.slice(3), had = st().moves.includes(id);
    await key('Enter'); const changed = st().moves.includes(id) !== had; await key('Enter');
    await key('Escape'); const closed = await until(() => Game.scene === KitchenScene && Game.fade === 0, 4000);
    return k && k.startsWith('it:') && changed && closed;
  });
  await T('חזרה למטבח: בלי ברכה חוזרת של אמא, החיים מתאימים לאביזרים', async () => {
    await sleep(700); const says = [...document.querySelectorAll('.say')].map(b => b.textContent).join(' ');
    return !says.includes('מילאתי') && st().hp === Stats.maxHp(st()) && !KitchenScene.quiet && st().rugelach === Stats.maxRoga(st());
  });
  await T('הבחירה נשמרת בשמירה', async () => { const s = Save.read(2); return s.moves.includes('choc_bite') && s.moves.includes('choc_syrup') && s.accessories.includes('choc_bracelet'); });
  await T('בקרב: המהלכים מהארון, וביס שוקולד מרפא 2 + 2 מהצמיד', async () => {
    BattleScene.start('pepper', { onFlee: () => Game.goClean(KitchenScene, { instant: true }) }); await until(() => Game.scene === BattleScene, 3000);
    const B = BattleScene, i = B.slots.indexOf('choc_bite'); if (i < 0) return false;
    B.S.mai.hp = 10; B.S.en.pattern = [{ t: 'def' }]; B.render(); press('mv' + i); await until(() => !B.S.busy, 6000);
    const healed = B.S.mai.hp - 10; press('flee'); await until(() => Game.scene === KitchenScene, 3000);
    return healed === CFG.moves.choc_bite.heal + CFG.accessories.choc_bracelet.heal;
  });
  await T('טלפון לרוחב (750×340): הלוח בתוך המסך, ולא מכסה את מאי', async () => {
    Game.goClean(ClosetScene, { instant: true }); await sleep(200);
    const p = Screen.localRect(document.querySelector('.closet')), R = Screen.rect, maiRight = R.x + (CLOSET_MAI.x + 40) / W * R.w;
    const vw = Screen.rot ? innerHeight : innerWidth, vh = Screen.rot ? innerWidth : innerHeight;   // הדף מסובב: הרוחב והגובה מתחלפים
    return p.bottom <= vh + 1 && p.top >= -1 && p.right <= vw + 1 && p.left > maiRight;
  });
  await T('הרשת נגללת כשהיא לא נכנסת', async () => { const g = document.querySelector('.closet .grid'); return getComputedStyle(g).overflowY === 'auto' && g.clientHeight > 40; });

  window.removeEventListener('error', onErr); window.removeEventListener('unhandledrejection', onErr);
  Game.goClean(TitleScene, { instant: true }); Save.remove(2); if (pumpId) clearInterval(pumpId);
  return { passed: res.filter(r => r[0] === 'עבר').length, total: res.length, failed: res.filter(r => r[0] !== 'עבר'), consoleErrors: errs };
}
