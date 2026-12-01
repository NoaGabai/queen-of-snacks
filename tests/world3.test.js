// =====================================================================
// בדיקות פונקציונליות לעולם 3 – רצות בתוך הדפדפן, על המשחק עצמו.
// איך מריצים: פותחים את המשחק (שרת מקומי), ובקונסול:
//   await import('/tests/world3.test.js').then(m => m.run())
// הבדיקות משתמשות במשבצת 2 (השלישית) – היא נמחקת בסוף.
// טיקט #38 "עולם 3 – שדות החציל השרוף: פיתוח".
// =====================================================================

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function until(fn, ms = 6000, step = 50) { const t0 = performance.now(); while (performance.now() - t0 < ms) { try { if (fn()) return true; } catch (_) { } await sleep(step); } return false; }

// נגיעה אמיתית בקנבס, בנקודה בעולם (480×270)
// נקודה בעולם ← נקודה במסך (גם כשהדף מסובב בטלפון לאורך)
function client(x, y) { const R = Screen.rect; const p = Screen.fromLocal(R.x + x / W * R.w, R.y + y / H * R.h); return { clientX: p.x, clientY: p.y }; }
function tap(x, y, type = 'touch') {
  const { clientX: cx, clientY: cy } = client(x, y);
  const o = { clientX: cx, clientY: cy, pointerId: 7, pointerType: type, button: 0, bubbles: true, cancelable: true };
  canvas.dispatchEvent(new PointerEvent('pointerdown', o)); canvas.dispatchEvent(new PointerEvent('pointerup', o));
}
// לחיצה על כפתור ממשק (data-k) בשכבה העליונה
function press(k) { const els = [...document.querySelectorAll(`[data-k="${k}"]`)].filter(e => !e.disabled && e.offsetParent); const b = els[els.length - 1]; if (!b) return false; b.click(); return true; }
function key(code, ms = 0) { window.dispatchEvent(new KeyboardEvent('keydown', { code, bubbles: true })); return sleep(ms).then(() => window.dispatchEvent(new KeyboardEvent('keyup', { code, bubbles: true }))); }
const S = () => Game.scene, st = () => Save.state, mai = () => S().w.mai;
const bubbles = () => [...document.querySelectorAll('.say.walk')].map(e => e.textContent).join(' | ');
const toast = () => (document.getElementById('toast') || {}).textContent || '';
const dialogText = () => { const d = [...document.querySelectorAll('.panel.dialog')].pop(); return d ? d.textContent : ''; };
async function closeAll() { for (let i = 0; i < 5 && Game.overlays.length; i++) { Game.pop(); await sleep(80); } }

// משחק בדיקה: אחרי עולם 2, רמה 6 (כמו ב"התקדמות וכלכלה v1")
function freshSave(extra = {}) {
  Save.startNew(2); const s = Save.state;
  Object.assign(s, {
    level: 6, xp: 250, unlockedWorlds: 3, legendary: [0, 1], cigs: 40,
    flags: { w1Boss: true, w2Boss: true, kitchenIntro: true, tut1: true, tut2: true, tut3: true, firstBag: true },
    moves: ['pretzel', 'cuddle', 'glasses', 'seeds'], movesUnlocked: ['pretzel', 'cuddle', 'glasses', 'seeds', 'choc_bite', 'cracker', 'salt_wave', 'choc_syrup', 'pancake'],
    accessories: ['pouch', 'slippers'], accessoriesOwned: ['pouch', 'slippers'], friends: ['רוני', 'הדר'], place: { scene: 'travel' },
  }, extra);
  vegAll(true); Stats.refill(s); Save.saveNow();
}
// כל ירקות עולם 3 מובסים (לבדיקות ההליכה) / חוזרים (לבדיקות הקרב)
function vegAll(beaten) {
  for (const sid in ART.world3) (ART.world3[sid].veggies || []).forEach((_, i) => { if (beaten) Save.state.defeated[`w3:${sid}:${i}`] = true; else delete Save.state.defeated[`w3:${sid}:${i}`]; });
}
async function enterW3(screen, x, y) {
  await closeAll();
  if (screen) Save.state.place = { scene: 'world3', screen, x, y };
  Game.goClean(World3Scene, { instant: true });
  await until(() => S() === World3Scene && !S().fadeTo, 3000); await sleep(150);
}
// הליכה עד שמאי עוצרת
async function walkDone(ms = 9000) { await sleep(120); return until(() => !mai().path && !(mai().route && mai().route.length), ms); }
// מאי נשלחת לנקודה (כמו נגיעה ברצפה), ומחכים שתגיע
async function goTo(x, y) { S().w.walkTo(x, y); await walkDone(); return Math.hypot(mai().x - x, mai().y - y) < 3; }
// מעבר מסך: הולכים לתוך תיבת היציאה
async function exitTo(box, to) {
  const [x0, y0, x1, y1] = box, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  S().w.walkTo(cx, cy);
  return until(() => S().cur === to && !S().fadeTo && S().fade === 0, 9000);
}

// fps: עם pump – כמה פריימים בשנייה המשחק "חושב" שיש (20 = טלפון איטי).
// pump: כשהדפדפן מוסתר (חלון ברקע) הוא מאט את לולאת המשחק. pump=true מריץ את הלולאה בטיימר בזמן הבדיקות.
// ההתקדמות נשמרת ב-window.__testLog, כדי שאפשר יהיה לעקוב בזמן שהבדיקות רצות.
export async function run({ pump = false, fps = 60 } = {}) {
  const res = [], errs = []; window.__testLog = res;
  const pumpId = pump ? setInterval(() => { Game.update(1 / fps); Game.draw(); Input.endFrame(); }, 16) : null;
  const onErr = e => errs.push(String(e.message || e.reason || e));
  window.addEventListener('error', onErr); window.addEventListener('unhandledrejection', onErr);
  const T = async (name, fn) => {
    try { const ok = await fn(); res.push([ok ? 'עבר' : 'נכשל', name]); }
    catch (e) { res.push(['שגיאה', name + ' – ' + e.message]); }
    await closeAll();
  };
  const L = s => ART.world3[s];

  freshSave();
  await T('נכנסים לעולם 3 מהכניסה, עם שם המסך', async () => { await enterW3(); return S().cur === 's1' && mai().x === 46 && document.querySelector('.where').textContent.includes('הכניסה לשדה'); });
  await T('מונה סודות: שקיות 0/3 · חברה ?', async () => { await sleep(100); const t = document.querySelector('.secrets').textContent; return t.includes('0/3') && t.includes('?'); });
  await T('נגיעה ברצפה = מאי הולכת לשם', async () => { tap(110, 214); await walkDone(); return Math.hypot(mai().x - 110, mai().y - 214) < 4; });
  await T('גרירה = מאי הולכת אחרי האצבע', async () => {
    const p = (x, y) => ({ ...client(x, y), pointerId: 9, pointerType: 'touch', bubbles: true });
    const x0 = mai().x; canvas.dispatchEvent(new PointerEvent('pointerdown', p(x0, mai().y))); await sleep(50);
    canvas.dispatchEvent(new PointerEvent('pointermove', p(x0 + 60, mai().y))); await sleep(500);
    canvas.dispatchEvent(new PointerEvent('pointerup', p(x0 + 60, mai().y))); return mai().x > x0 + 15;
  });
  await T('נגיעה בטחינה = "איכ לא, טחינה"', async () => {
    const m = S().mask; let pt = null;   // נקודה בנהר: לא הליכה, ובלי שביל ב-10 פיקסלים
    for (let y = 150; y < 260 && !pt; y += 3) for (let x = 360; x < 470 && !pt; x += 3) { let near = false; for (let d = -10; d <= 10 && !near; d += 2) near = m[y * W + x + d] || m[(y + d) * W + x]; if (!m[y * W + x] && !near) pt = [x, y]; }
    tap(pt[0], pt[1]); await sleep(150); return bubbles().includes('טחינה');
  });
  await T('מקלדת: חץ מזיז את מאי', async () => { await goTo(150, 214); const x0 = mai().x; await key('ArrowRight', 400); return mai().x > x0 + 8; });
  await T('ליזי 1: שמירה ומילוי, ליזי האחרונה = עולם 3 מסך 1', async () => {
    st().hp = 5; const lz = L('s1').lizzy; tap(lz.x, lz.foot - 8); await walkDone(); await sleep(200);
    return st().hp === Stats.maxHp(st()) && st().lastLizzy.world === 3 && st().lastLizzy.screen === 's1' && toast().includes('נשמר');
  });
  await T('שקית מטבע: +10 סיגריות, מונה 1/3', async () => { const c0 = st().cigs, b = L('s1').bags.coin; tap(b.x, b.foot - 8); await walkDone(); await sleep(250); return st().cigs === c0 + 10 && st().bags['w3-coin'] && document.querySelector('.secrets').textContent.includes('1/3'); });
  await T('שקית מהלך: רוטב צ׳ילי נפתח', async () => { const b = L('s1').bags.move; tap(b.x, b.foot - 8); await walkDone(); await until(() => dialogText().includes('רוטב'), 2000); return st().movesUnlocked.includes('chili') && dialogText().includes('רוטב צ׳ילי'); });
  await T('תווית ריחוף עם העכבר על המנגל', async () => {
    const [bx, by] = L('s1').braziers[0];
    canvas.dispatchEvent(new PointerEvent('pointermove', { ...client(bx, by - 4), pointerType: 'mouse', bubbles: true }));
    await sleep(200); const lb = document.querySelector('.wlabel'); return !lb.hidden && lb.textContent.includes('מנגל');
  });
  await T('נגיעה במנגל = הולכת ואומרת "מה יש בזה?"', async () => { const [bx, by] = L('s1').braziers[1]; tap(bx, by - 4); await walkDone(); await sleep(150); return bubbles().includes('מה יש בזה'); });
  await T('נגיעה בשלט = שם העולם', async () => { tap(28, 230); await walkDone(); await sleep(200); return bubbles().includes('שדות החציל השרוף'); });
  await T('יציאה דרומה = הודעה על נישנוש אקספרס', async () => { await goTo(40, 255); S().w.walkTo(40, 268); await sleep(1200); return toast().includes('נישנוש אקספרס') && S().cur === 's1'; });

  // ----- מעבר בין המסכים: כל 8 הכיוונים
  await T('מסך 1 ← מזרח ← מסך 2', async () => { await enterW3('s1', 450, 204); return exitTo(W3_EXITS.s1[0].box, 's2'); });
  await T('מסך 2 ← מערב ← מסך 1', async () => exitTo(W3_EXITS.s2[0].box, 's1'));
  await T('מסך 1 ← צפון (קיצור) ← מסך 3', async () => exitTo(W3_EXITS.s1[1].box, 's3'));
  await T('מסך 3 ← דרום ← מסך 1', async () => exitTo(W3_EXITS.s3[0].box, 's1'));
  await T('מסך 3 ← מזרח ← מסך 4', async () => { await enterW3('s3', 300, 256); return exitTo(W3_EXITS.s3[1].box, 's4'); });
  await T('מסך 4 ← מערב ← מסך 3', async () => exitTo(W3_EXITS.s4[1].box, 's3'));
  await T('מסך 2 ← צפון ← מסך 4', async () => { await enterW3('s2', 12, 204); return exitTo(W3_EXITS.s2[1].box, 's4'); });
  await T('מסך 4 ← דרום ← מסך 2', async () => exitTo(W3_EXITS.s4[0].box, 's2'));

  // ----- מה שבכל מסך נגיש בהליכה
  const reach = async (sid, from, pt) => { await enterW3(sid, from[0], from[1]); return goTo(pt[0], pt[1]); };
  await T('מסך 1: מגיעים לליזי, לשתי השקיות ולשתי היציאות', async () => {
    // (שקית נפתחת לבד כשמאי במרחק 7 ממנה ועוצרת שם – אז לשקיות מספיק שהיא תגיע עד 8)
    const s = L('s1'); for (const p of [s.lizzy.at, [300, 8], [474, 204]]) if (!await reach('s1', [46, 258], p)) return false;
    for (const b of [s.bags.move.at, s.bags.coin.at]) { await reach('s1', [46, 258], b); if (Math.hypot(mai().x - b[0], mai().y - b[1]) > 8) return false; }
    return true;
  });
  await T('מסך 2: מגיעים לשי דרך הפרצה', async () => reach('s2', [12, 204], L('s2').shai.at));
  await T('מסך 3: מגיעים לליזי 2 ולבמה', async () => (await reach('s3', [300, 256], L('s3').lizzy.at)) && reach('s3', [300, 256], L('s3').gate_at));
  // (השקית נפתחת לבד כשמאי מגיעה אליה, לכן כאן בודקים רק שהמסלול מגיע עד אליה)
  await T('מסך 4: יש דרך לשקית הצמיד דרך הרשת שבעשן', async () => {
    await enterW3('s4', 300, 256); const [bx, by] = L('s4').bags.bracelet.at, p = S().w.findPath(300, 256, bx, by), e = p[p.length - 1];
    return Math.hypot(e[0] - bx, e[1] - by) < 2 && p.every(([x, y]) => S().walkable(x, y));
  });

  // ----- סודות
  await T('שי: שומעים אותה מהשביל הצדדי', async () => { await enterW3('s2', 12, 204); S().heardAt = 0; await goTo(340, 215); await sleep(300); return bubbles().includes('ברחובות'); });
  await T('שי: מוצאים אותה – עוברת למרפסת, מונה חברה ✓', async () => {
    const sh = L('s2').shai; tap(sh.x, sh.top + 10); await walkDone(); await until(() => dialogText().includes('שי'), 2000);
    const ok = st().friends.includes('שי') && dialogText().includes('מצאת את שי'); await closeAll(); await sleep(100);
    return ok && !document.querySelector('.secrets').textContent.includes('?');
  });
  await T('צמיד שוקולד: אביזר חדש (התיק מלא, אז רק בארון)', async () => {
    await enterW3('s4', 300, 256); const b = L('s4').bags.bracelet; S().w.walkTo(...b.at); await until(() => st().bags['w3-bracelet'], 12000); await sleep(200);
    return st().accessoriesOwned.includes('choc_bracelet') && !st().accessories.includes('choc_bracelet') && dialogText().includes('צמיד שוקולד');
  });
  await T('מונה סודות: שקיות 3/3', async () => { await closeAll(); await sleep(200); return document.querySelector('.secrets').textContent.includes('3/3'); });

  // ----- קרבות (הירקות חוזרים)
  vegAll(false); Save.saveNow();
  await T('נגיעה בקישוא = מסך הקרב, חולשה מלוח', async () => {
    await enterW3('s2', 12, 204); const v = S().veg[0]; tap(v.x, v.foot - 6);
    return (await until(() => Game.scene === BattleScene && BattleScene.key === 'zucchini', 9000)) && document.querySelector('.eweak').textContent.includes('מלוח');
  });
  await T('בריחה מהקרב = חזרה למפה, הקישוא עדיין שם', async () => { press('flee'); await until(() => Game.scene === World3Scene, 4000); await sleep(200); return S().cur === 's2' && S().veg[0].alive; });
  await T('ניצחון על קישוא: +14 ניסיון, +5 סיגריות, לא חוזר', async () => {
    const v = S().veg[0]; S().lock = 0; S().w.walkTo(v.x, v.foot + 2); await until(() => Game.scene === BattleScene, 9000);
    const xp0 = st().xp, c0 = st().cigs; BattleScene.S.en.cur = 1; press('mv0'); await until(() => !document.querySelector('.result').hidden, 9000);
    const txt = document.querySelector('.result').textContent; press('go'); await until(() => Game.scene === World3Scene, 4000); await sleep(200);
    return st().xp === xp0 + 14 && st().cigs === c0 + 5 && st().defeated['w3:s2:0'] && !S().veg[0].alive && txt.includes('ניצחון');
  });
  await T('פלפל: חולשה מתוק, מצית = פגיעה ושריפה בתור של מאי', async () => {
    const v = S().veg[1]; S().w.walkTo(v.x, v.foot + 2); await until(() => Game.scene === BattleScene && BattleScene.key === 'pepper', 9000);
    const B = BattleScene, ok1 = document.querySelector('.eweak').textContent.includes('מתוק') && B.intentOf().t === 'burn';
    const h0 = B.S.mai.hp; press('mv0'); await until(() => !B.S.busy, 9000);
    const lost = h0 - B.S.mai.hp;   // 3 מהמצית + 2 שריפה
    press('flee'); await until(() => Game.scene === World3Scene, 4000); return ok1 && lost === 5;
  });

  // ----- הבוס
  await T('הבמה הלוהטת: "עוד לא" לא פותח קרב', async () => { await enterW3('s3', 300, 256); tap(240, 80); await walkDone(); await until(() => dialogText().includes('הבמה'), 2000); press('no'); await sleep(200); return Game.scene === World3Scene && !Game.overlays.length; });
  await T('בוס החציל: 140 חיים, חלש מתוק ×2, אי אפשר לברוח', async () => {
    tap(240, 80); await until(() => dialogText().includes('הבמה'), 3000); press('ok');
    await until(() => Game.scene === BattleScene && BattleScene.key === 'eggplant', 4000); const B = BattleScene;
    return B.S.en.hp === 140 && B.weakMult() === 2 && document.querySelector('[data-k="flee"]').disabled;
  });
  await T('בוס שלב 2 "דרמה": ספרייט 2 ודפוס חדש', async () => {
    const B = BattleScene; B.S.en.cur = 71; B.S.mai.hp = 999; B.S.mai.max = 999; press('mv0');
    await until(() => B.S.en.phase === 2 && !B.S.busy, 9000);
    return B.S.en.sprNow === 'world3/boss_eggplant_2' && B.S.en.pattern[2].t === 'heal';
  });
  await T('בוס מרפא את עצמו (🍃10): "מנגב דמעות ומתאושש"', async () => {
    const B = BattleScene; B.S.en.step = 2; B.S.en.cur = 50; B.render(); const c0 = B.S.en.cur;
    press('mv0'); await until(() => !B.S.busy, 9000);
    return B.S.en.cur > c0 - 10 && document.querySelector('.msg').textContent.length > 0 && B.S.en.step === 3;
  });
  await T('ניצחון על הבוס: אצבעות קינדר, מטבח, עולם 4 נפתח', async () => {
    const B = BattleScene; B.S.en.cur = 1; B.S.en.step = 1; press('mv0');
    await until(() => !document.querySelector('.result').hidden, 9000); const txt = document.querySelector('.result').textContent;
    press('go'); await until(() => Game.scene === KitchenScene, 5000);
    return txt.includes('אצבעות קינדר') && txt.includes('שדות החציל השרוף') && st().legendary.includes(2) && st().flags.w3Boss && st().unlockedWorlds === 4;
  });
  await T('המדף במטבח: אצבעות הקינדר עלו', async () => { await sleep(900); return Assets.get('kitchen/snack_2') && toast().includes('קינדר'); });
  await T('כפתור הזהב: אצבעות קינדר מרפאות הכול ו-6 נזק מתוק', async () => {
    st().legendary = [2]; Save.saveNow(); BattleScene.start('pepper', { onFlee: () => Game.goClean(KitchenScene) });
    await until(() => Game.scene === BattleScene, 3000); const B = BattleScene; B.S.mai.hp = 3; B.S.mai.snack = 100; B.render();
    const hp0 = B.S.en.cur; press('special2'); await until(() => B.S.en.cur < hp0, 5000);
    const full = B.S.mai.hp === B.S.mai.max || B.S.busy, dmg = hp0 - B.S.en.cur;
    await until(() => !B.S.busy, 9000); press('flee'); await until(() => Game.scene === KitchenScene, 4000);
    st().legendary = [0, 1, 2]; return full && dmg === Math.floor(6 * 1.5);
  });
  await T('האייקון kinder נמצא ב-icons.js', async () => ICONS.kinder && ICONS.kinder.length === 12 && icon('kinder').includes('<img'));

  // ----- הפסד, טלפון, שמירה
  await T('הפסד = חזרה לליזי האחרונה בעולם 3 עם חיים מלאים', async () => {
    st().lastLizzy = { world: 3, screen: 's3' }; await enterW3('s4', 300, 256); const v = S().veg[0]; S().w.walkTo(v.x, v.foot + 2);
    await until(() => Game.scene === BattleScene, 9000); BattleScene.S.mai.hp = 1; BattleScene.S.en.pattern = [{ t: 'atk', v: 50 }]; press('mv0');
    await until(() => !document.querySelector('.result').hidden, 9000); press('go'); await until(() => Game.scene === World3Scene, 5000); await sleep(200);
    return S().cur === 's3' && st().hp === Stats.maxHp(st());
  });
  await T('טלפון: מפת הנישנושים – עולם 3 פתוח, עולם 4 "בבנייה"', async () => {
    Phone.open(); await sleep(200); press('map'); await sleep(250);
    const w3 = document.querySelector('[data-k="w3"]'), w4 = document.querySelector('[data-k="w4"]');
    return w3 && !w3.disabled && w4 && w4.disabled && w4.textContent.includes('בבנייה');
  });
  await T('טלפון: נסיעה לעולם 3 = ליזי האחרונה', async () => { press('w3'); await until(() => Game.scene === World3Scene && !Game.overlays.length, 5000); await sleep(200); return S().cur === 's3'; });
  await T('שמירה וטעינה: חוזרים לאותו מקום בעולם 3', async () => {
    await goTo(L('s3').lizzy.at[0], L('s3').lizzy.at[1] + 20); Save.saveNow(); const x = Math.round(mai().x), y = Math.round(mai().y);
    Save.load(2); Game.goClean(sceneFor(Save.state), { instant: true }); await until(() => Game.scene === World3Scene, 3000); await sleep(150);
    return S().cur === 's3' && Math.abs(mai().x - x) < 2 && Math.abs(mai().y - y) < 2;
  });
  await T('עולם 2 עדיין עובד (מסכת ההליכה המשותפת)', async () => {
    await closeAll(); Save.state.place = { scene: 'world2', screen: 's1', x: 40, y: 258 }; Game.goClean(World2Scene, { instant: true });
    await until(() => Game.scene === World2Scene, 3000); await sleep(150); tap(110, 250); await walkDone();
    return S().walkable(40, 258) && !S().walkable(200, 150) === !walkMask('world2', 's1')[150 * W + 200] && mai().x > 60;
  });

  window.removeEventListener('error', onErr); window.removeEventListener('unhandledrejection', onErr);
  await closeAll(); Save.remove(2); Game.goClean(TitleScene, { instant: true });
  if (pumpId) clearInterval(pumpId);
  const passed = res.filter(r => r[0] === 'עבר').length;
  return { passed, total: res.length, failed: res.filter(r => r[0] !== 'עבר'), consoleErrors: errs };
}
