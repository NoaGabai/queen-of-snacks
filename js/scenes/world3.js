// =====================================================================
// עולם 3 – שדות החציל השרוף. 4 מסכים במעגל (art-world3.md, world3_screen.html):
//   s3 הבמה הלוהטת (ליזי 2 + הבוס)   ↔   s4 עיקול הטחינה (צמיד שוקולד, סוד)
//   s1 הכניסה (ליזי 1, 2 שקיות)       ↔   s2 תחנת האוטובוס (שי, סוד)
// מעגל: s1 ← מזרח ← s2 ← צפון ← s4 ← מערב ← s3, וגם קיצור s1 ← צפון ← s3.
// הולכים לפי מסכת הליכה (ART.world3[s].walk). לנהר הטחינה לא נכנסים. גשרים = רשתות מנגל.
// ירקות שהובסו לא חוזרים. נגיעה בירק / בבמה = מסך הקרב (battle.js).
// =====================================================================

const W3_NAMES = { s1: 'הכניסה לשדה', s2: 'תחנת האוטובוס', s3: 'הבמה הלוהטת', s4: 'עיקול הטחינה' };
const W3_VEG_NAMES = { zucchini: 'קישוא', pepper: 'פלפל' };
const W3_EXITS = {
  s1: [{ box: [472, 190, 480, 218], to: 's2', spawn: [10, 204] }, { box: [288, 0, 312, 6], to: 's3', spawn: [300, 256] },
       { box: [0, 262, 96, 270], msg: 'מכאן נכנסים לשדה. חזרה למטבח: "נישנוש אקספרס" בטלפון.' }],
  s2: [{ box: [0, 190, 8, 218], to: 's1', spawn: [468, 204] }, { box: [288, 0, 312, 6], to: 's4', spawn: [300, 256] }],
  s3: [{ box: [288, 265, 312, 270], to: 's1', spawn: [300, 14] }, { box: [472, 128, 480, 158], to: 's4', spawn: [12, 142] }],
  s4: [{ box: [288, 265, 312, 270], to: 's2', spawn: [300, 14] }, { box: [0, 128, 8, 158], to: 's3', spawn: [468, 143] }],
};
const W3_BAGS = {   // מה יש בכל שקית
  move:     { key: 'w3-move', sub: 'על חציל שרוף', title: 'שקית הפתעה!', line: 'שורף!',
              body: () => `מהלך חדש: <b>רוטב צ׳ילי</b>. חריף, עולה <bdi>${MOVES.chili.cost}</bdi> קראנץ׳, כוח <bdi>${MOVES.chili.pow}</bdi>, ושורף <bdi>${MOVES.chili.burn}</bdi>.` },
  bracelet: { key: 'w3-bracelet', sub: 'על האי שבעיקול', title: 'שקית הפתעה!', line: 'מה יש בזה?',
              body: () => `אביזר חדש: <b>צמיד שוקולד</b>. מהלכים מתוקים מרפאים עוד <bdi>${CFG.accessories.choc_bracelet.heal}</bdi>, ורואים אותו על מאי.` },
  coin:     { key: 'w3-coin', sub: 'חצי מוסתרת בין החצילים' },
};
const W3_BAG_KEYS = ['w3-move', 'w3-coin', 'w3-bracelet'];
const W3_PAWS = { s1: 'עקבות של חתול… מעבר לגשר', s2: 'עקבות של חתול… בין השיחים', s4: 'עקבות של חתול… לתוך העשן' };
// עננים של עשן שנעים לאט על כל המפה
const W3_DRIFT = [{ x: -60, y: 70, s: 1.2, v: 6 }, { x: 200, y: 10, s: 1.4, v: 4 }, { x: 340, y: 170, s: 1.1, v: 7 }, { x: 90, y: 200, s: 1.3, v: 5 }, { x: 420, y: 90, s: 1, v: 4.5 }];

const WORLD3_IMAGES = () => {
  const list = ['kitchen/friend_shai', 'world3/bag_move', 'world3/bag_coin', 'world3/bag_bracelet', 'world3/smoke',
    'world3/veg_zucchini_map', 'world3/veg_pepper_map'];
  for (const s in ART.world3) {
    const L = ART.world3[s];
    list.push(`world3/${s}/ground`);
    for (const o of L.objects) list.push(`world3/${s}/obj_${o.id}`);
    for (const f in (L.fogbanks || {})) list.push(`world3/${s}/${f}`);
  }
  return list;
};

const World3Scene = {
  id: 'world3', countsTime: true,

  enter() {
    const st = Save.state, pl = st.place;
    this.w = new Walker({
      walkable: (x, y) => this.walkable(x, y), targets: () => this.targets(), use: t => this.use(t), speed: 70,
      click: t => this.click(t), blocked: p => this.tapTahini(p),
    });
    this.L = Layer(walkLayerHTML('<div class="panel secrets"></div><div class="panel where"></div>'), { screen: true }).mount();
    this._sec = null;
    wirePhoneButton(this.L);
    this.drift = W3_DRIFT.map(c => ({ ...c }));
    this.fade = 0; this.fadeTo = null; this.lock = World3Scene.returnLock ? performance.now() + 2500 : 0; this.heardAt = 0;
    World3Scene.returnLock = false; this.inBattle = false;
    // איפה מתחילים: המקום השמור, או ליזי האחרונה בעולם הזה, או הכניסה
    if (pl.scene === 'world3' && ART.world3[pl.screen]) this.go(pl.screen, [pl.x, pl.y]);
    else if (st.lastLizzy && st.lastLizzy.world === 3) { const s = st.lastLizzy.screen; this.go(s, ART.world3[s].lizzy.at); }
    else { this.go('s1', [46, 258]); this.w.mai.dir = 'up'; setTimeout(() => { if (Game.scene === this) WalkUI.bubble(this.L, 'שדות החציל השרוף', 28, 206, 2000); }, 500); }
    st.world = 3;
  },
  exit() { this.L.unmount(); canvas.style.cursor = 'default'; },

  // מעבר למסך אחר במפה
  go(sid, spawn) {
    this.cur = sid; this.Lay = ART.world3[sid]; this.mask = walkMask('world3', sid);
    this.veg = (this.Lay.veggies || []).map((v, i) => ({ ...v, key: `w3:${sid}:${i}`, t: Math.random() * 1000, dir: 1, alive: !Save.state.defeated[`w3:${sid}:${i}`], poof: 0 }));
    this.puffs = []; this.embersUp = [];
    this.w.place(spawn[0], spawn[1]);
    this.L.q('.where').innerHTML = `שדות החציל השרוף · <span class="sub">${W3_NAMES[sid]}</span>`;
    this.L.el.querySelectorAll('.say.walk').forEach(e => e.remove());
  },

  walkable(x, y) {
    if (x < 2 || x > 478 || y < 2 || y > 268) return false;
    if (!this.mask[Math.round(y) * W + Math.round(x)]) return false;
    for (const o of this.Lay.objects) if (o.block) { const [x0, y0, x1, y1] = o.block; if (x >= x0 && x <= x1 && y >= y0 && y <= y1) return false; }
    return true;
  },
  // לחיצה על הטחינה: אם יש שביל ממש ליד – הולכים לשם, ואם לא – "איכ לא, טחינה"
  tapTahini(p) {
    for (let r = 2; r <= 8; r += 2) for (const [dx, dy] of [[r, 0], [-r, 0], [0, r], [0, -r]]) if (this.walkable(p.x + dx, p.y + dy)) { this.w.walkTo(p.x + dx, p.y + dy); return; }
    this.sayMai('איכ לא, טחינה', 1300);
  },

  bagsLeft() { return Object.keys(this.Lay.bags || {}).filter(k => !Save.state.bags[W3_BAGS[k].key]); },
  shaiFound() { return Save.state.friends.includes(FRIENDS[2]); },

  targets() {
    const L = this.Lay, t = [];
    if (L.lizzy) t.push({ id: 'lizzy', box: [L.lizzy.x - 18, L.lizzy.foot - 18, L.lizzy.x + 18, L.lizzy.foot], stand: L.lizzy.at, label: 'ליזי', sub: 'שמירה ומילוי' });
    if (this.cur === 's1') t.push({ id: 'sign', box: [14, 212, 44, 248], label: 'שדות החציל השרוף', sub: 'עולם 3' });
    if (L.paw_prints) t.push({ id: 'paws', box: L.paw_prints, label: 'עקבות של חתול', sub: 'לאן הן מובילות?', passive: true });
    if (L.gap) t.push({ id: 'gap', box: L.gap, label: 'פרצה בין השיחים', sub: 'עקבות חתול', passive: true });
    if (L.shai && !this.shaiFound()) t.push({ id: 'shai', box: [L.shai.x - 12, L.shai.top, L.shai.x + 12, L.shai.foot], stand: L.shai.at, label: 'שי', sub: '' });
    if (L.gate) t.push({ id: 'gate', box: L.gate, stand: L.gate_at, label: 'הבמה הלוהטת', sub: 'החציל' });
    (L.braziers || []).forEach(([bx, by], i) => t.push({ id: 'brazier:' + i, box: [bx - 20, by - 22, bx + 20, by + 14], label: 'מנגל', sub: 'חציל על האש', passive: true }));
    for (const kind of this.bagsLeft()) {
      const b = L.bags[kind];
      t.push({ id: 'bag:' + kind, box: [b.x - 8, b.foot - 20, b.x + 8, b.foot], stand: b.at, label: 'שקית הפתעה', sub: W3_BAGS[kind].sub });
    }
    this.veg.forEach((v, i) => { if (v.alive) t.push({ id: 'veg:' + i, box: [v.x - 8, v.foot - 22, v.x + 8, v.foot], label: W3_VEG_NAMES[v.kind], sub: 'קרב' }); });
    return t;
  },

  // לחיצה על ירק = הולכים אליו (הקרב נפתח כשנוגעים); על רמז = הולכים לשם; על מנגל = הולכים ומסתכלים
  click(t) {
    if (t.id.startsWith('veg:')) { const v = this.veg[+t.id.split(':')[1]]; this.w.walkTo(v.x, v.foot + 2); return true; }
    if (t.id === 'paws' || t.id === 'gap') {
      const [x0, y0, x1, y1] = t.box;
      this.w.walkTo((x0 + x1) / 2, (y0 + y1) / 2, () => { if (t.id === 'paws') this.sayMai(W3_PAWS[this.cur], 1800); });
      return true;
    }
    if (t.id.startsWith('brazier:')) { const [ax, ay] = this.w.approach(t); this.w.walkTo(ax, ay, () => { this.w.face(t); this.sayMai('מה יש בזה?', 1600); }); return true; }
    return false;
  },

  use(t) {
    const [kind, arg] = t.id.split(':');
    if (kind === 'lizzy') this.lizzy();
    else if (kind === 'sign') WalkUI.bubble(this.L, 'שדות החציל השרוף', 28, 206, 1800);
    else if (kind === 'bag') this.openBag(arg);
    else if (kind === 'shai') this.findShai();
    else if (kind === 'gate') this.gate();
    else if (kind === 'veg') this.battle(this.veg[+arg]);
  },

  sayMai(text, ms) { WalkUI.bubble(this.L, text, this.w.mai.x, this.w.mai.y - 40, ms); },

  // ליזי = שמירה + מילוי חיים ורוגלך, וזוכרים לאן לחזור
  lizzy() {
    const st = Save.state, lz = this.Lay.lizzy;
    Stats.refill(st); st.lastLizzy = { world: 3, screen: this.cur };
    this.savePlace(); Save.saveNow();
    this.w.sparkle([lz.x - 12, lz.foot - 22, lz.x + 12, lz.foot - 6], ['#F29CC0', '#FFFFFF']);
    WalkUI.bubble(this.L, 'ליזי ישנה על פיתה חמה', lz.x, lz.foot - 30, 2000);
    Game.say(`נשמר במשבצת <bdi>${Save.slot + 1}</bdi> · החיים והרוגלך התמלאו`);
  },

  openBag(kind) {
    const st = Save.state, B = W3_BAGS[kind], b = this.Lay.bags[kind];
    st.bags[B.key] = true;
    if (kind === 'coin') {
      gainCigs(CFG.bags.coinCigs, t => this.sayMai(t, 1800)); this.w.sparkle([b.x - 10, b.foot - 20, b.x + 10, b.foot]);
      Game.say(`שקית הפתעה: <bdi>${CFG.bags.coinCigs}</bdi> ${icon('cig')}`); this.savePlace(); Save.saveNow(); return;
    }
    if (kind === 'move' && !st.movesUnlocked.includes('chili')) { st.movesUnlocked.push('chili'); if (st.moves.length < 4) st.moves.push('chili'); }
    if (kind === 'bracelet' && !st.accessoriesOwned.includes('choc_bracelet')) {
      st.accessoriesOwned.push('choc_bracelet');
      if (st.accessories.length < 2) st.accessories.push('choc_bracelet');
    }
    this.savePlace(); Save.saveNow();
    this.w.sparkle([b.x - 10, b.foot - 28, b.x + 10, b.foot], kind === 'move' ? ['#FFAE48', '#EE6A2A', '#FFFFFF'] : ['#F29CC0', '#8B5A2B', '#FFFFFF']);
    const first = !st.flags.firstBag; st.flags.firstBag = true;
    Dialog(`<div class="top"><div class="pv dark"><div class="pvimg" style="background-image:url(assets/world3/bag_${kind}.png);background-size:56px 68px;width:56px;height:68px"></div></div>
        <div><h2>${B.title}</h2><p>${B.body()}</p>${first ? '<p class="dimtxt">בכל עולם מוחבאות 3 שקיות. המונה למעלה מראה כמה מצאת.</p>' : ''}</div></div>`,
      [{ k: 'ok', title: 'יש!', onPress: () => { Game.pop(); this.sayMai(B.line, 1800); } }]);
  },

  findShai() {
    const st = Save.state, R = this.Lay.shai;
    st.friends.push(FRIENDS[2]); this.savePlace(); Save.saveNow();
    this.w.sparkle([R.x - 12, R.top, R.x + 12, R.foot], ['#ABA3AE', '#FFE066', '#FFFFFF']);
    Dialog(`<div class="top"><div class="pv cream"><div class="pvimg" style="background-image:url(assets/kitchen/friend_shai.png);background-size:72px 93px;width:72px;height:93px"></div></div>
        <div><h2>מצאת את שי!</h2><p>״${FRIEND_LINES[2]}״</p><div class="price">שי עולה על האוטובוס הבא ועוברת למרפסת של המטבח.</div></div></div>`,
      [{ k: 'ok', title: 'נתראה במרפסת' }]);
  },

  // הבמה הלוהטת: הווילון הסגול הוא שער הבוס (פעם אחת)
  gate() {
    const st = Save.state;
    if (st.flags.w3Boss) {
      Dialog(`<h2>הבמה הלוהטת</h2><p>הווילון פתוח והבמה ריקה. ההופעה של החציל נגמרה.</p>`, [{ k: 'ok', title: 'מה יש בזה?' }]);
      return;
    }
    Dialog(`<h2>הבמה הלוהטת</h2><p>מאחורי הווילון, על רשת מעל גחלים לוהטות, מחכה החציל להופעה שלו. מבוס אי אפשר לברוח, אז כדאי לעבור קודם אצל ליזי.</p>`,
      [{ k: 'ok', title: 'מה יש בזה?', onPress: () => { Game.pop(); this.boss(); } }, { k: 'no', title: 'עוד לא' }], { focus: 'no' });
  },
  boss() {
    const st = Save.state; this.w.stop(); this.savePlace(); Save.saveNow();
    BattleScene.start('eggplant', {
      onWin: () => {
        if (!st.legendary.includes(2)) st.legendary.push(2);
        st.flags.w3Boss = true; st.unlockedWorlds = Math.max(st.unlockedWorlds, 4);
        st.place = { scene: 'travel' }; Save.saveNow();
        Game.go(KitchenScene);                                   // אחרי הבוס: חזרה אוטומטית למטבח, והנישנוש עולה למדף
        setTimeout(() => Game.say('אצבעות הקינדר עלו למדף · עולם 4 נפתח במפת הנישנושים', 3.2), 700);
      },
      onLose: () => this.lose(),
    });
  },

  // קרב: עוברים למסך הקרב, ובסוף חוזרים לכאן
  battle(v) {
    if (this.inBattle) return;
    this.inBattle = true; this.w.stop();
    const st = Save.state, m = this.w.mai;
    this.savePlace(); Save.saveNow();
    const a = Math.atan2(m.y - v.foot, m.x - v.x);
    let fx = m.x, fy = m.y; for (let i = 0; i < 14; i++) { if (this.walkable(fx + Math.cos(a), fy + Math.sin(a))) { fx += Math.cos(a); fy += Math.sin(a); } }
    const back = (place, lock) => { this.inBattle = false; st.place = place; World3Scene.returnLock = lock; Save.saveNow(); Game.go(World3Scene); };
    BattleScene.start(v.kind, {
      onWin: () => { st.defeated[v.key] = true; back({ scene: 'world3', screen: this.cur, x: Math.round(m.x), y: Math.round(m.y) }, false); },
      onFlee: () => back({ scene: 'world3', screen: this.cur, x: Math.round(fx), y: Math.round(fy) }, true),
      onLose: () => this.lose(),
    });
  },

  // הפסד: חוזרים לליזי האחרונה של העולם עם חיים מלאים וכל הניסיון (או לכניסה)
  lose() {
    const st = Save.state; this.inBattle = false; Stats.refill(st);
    const lz = st.lastLizzy && st.lastLizzy.world === 3 ? st.lastLizzy.screen : null;
    st.place = lz ? { scene: 'world3', screen: lz, x: ART.world3[lz].lizzy.at[0], y: ART.world3[lz].lizzy.at[1] } : { scene: 'world3', screen: 's1', x: 46, y: 258 };
    World3Scene.returnLock = true; Save.saveNow(); Game.go(World3Scene);
    setTimeout(() => Game.say('ליזי שמרה עלייך. החיים והרוגלך התמלאו.'), 600);
  },

  savePlace() { const m = this.w.mai; Save.state.place = { scene: 'world3', screen: this.cur, x: Math.round(m.x), y: Math.round(m.y) }; },

  update(dt) {
    if (this.fadeTo) {
      this.fade = Math.min(1, this.fade + dt / 0.18);
      if (this.fade >= 1) { const ex = this.fadeTo; this.fadeTo = null; this.go(ex.to, ex.spawn); }
      return;
    }
    if (this.fade > 0) this.fade = Math.max(0, this.fade - dt / 0.18);
    this.w.update(dt);
    const m = this.w.mai, now = performance.now();
    // יציאות
    for (const ex of W3_EXITS[this.cur]) {
      const [x0, y0, x1, y1] = ex.box;
      if (m.x >= x0 && m.x <= x1 && m.y >= y0 && m.y <= y1) {
        if (ex.to) { this.fadeTo = ex; this.w.stop(); Input.drag = null; }
        else if (now > this.lock) { Game.say(ex.msg); this.lock = now + 2500; m.y -= 8; this.w.stop(); }
      }
    }
    // ירקות מקפצים בטווח שלהם (הפלפל מהיר יותר); נגיעה = קרב
    for (const v of this.veg) {
      if (!v.alive) continue;
      if (now > this.lock && Math.hypot(v.x - m.x, (v.foot - m.y) * 1.4) < 13) { this.battle(v); break; }
      v.t += dt * 1000; const [x0, , x1] = v.range; v.x += v.dir * dt * (v.kind === 'pepper' ? 16 : 10);
      if (v.x < x0 || v.x > x1) { v.dir *= -1; v.x = Math.max(x0, Math.min(x1, v.x)); }
    }
    // שקית שמאי עומדת עליה נפתחת לבד
    if (!Game.overlays.length) for (const kind of this.bagsLeft()) {
      const b = this.Lay.bags[kind], [sx, sy] = b.at || [b.x, b.foot + 6];
      if (Math.hypot(m.x - sx, m.y - sy) < 7) { this.w.stop(); this.openBag(kind); break; }
    }
    // שומעים את שי מהשביל הצדדי לפני שמוצאים אותה
    if (this.Lay.shai && !this.shaiFound()) {
      const [x0, y0, x1, y1] = this.Lay.shai.hear;
      if (m.x >= x0 && m.x <= x1 && m.y >= y0 && m.y <= y1 && now > this.heardAt) { this.heardAt = now + 5000; WalkUI.bubble(this.L, `״${FRIEND_LINES[2]}״`, 400, 168, 2400, 'far'); }
    }
    this.effects(dt * 1000);
    this.savePlace();
    WalkUI.hud(this.L); WalkUI.label(this.L, this.w); this.secretsHUD();
    if (phoneButtonPressed()) { Sound.select(); Phone.open(); }
  },

  // עשן וניצוצות: מהמנגלים, מהכתמים החרוכים הגדולים ומהבמה (כמו באב-הטיפוס)
  effects(ms) {
    const L = this.Lay, P = this.puffs, E = this.embersUp, r = Math.random;
    for (const [bx, by] of (L.braziers || [])) {
      if (r() < ms / 140) P.push({ x: bx - 8 + r() * 16, y: by - 12, t: 0, life: 1800 + r() * 900, big: 0 });
      if (r() < ms / 400) E.push({ x: bx - 10 + r() * 20, y: by - 10, t: 0, life: 800 + r() * 700, vx: (r() - .3) * .012 });
    }
    for (const [cx, cy, rx] of (L.burns || [])) {
      if (rx > 10 && r() < ms / (520 - rx * 10)) P.push({ x: cx - rx * .4 + r() * rx * .8, y: cy, t: 0, life: 2600 + r() * 1600, big: 1 });
      if (r() < ms / 700) E.push({ x: cx - rx * .5 + r() * rx, y: cy, t: 0, life: 900 + r() * 900, vx: (r() - .3) * .012 });
    }
    if (L.fans) for (let i = 0; i < 4; i++) if (r() < ms / 600) E.push({ x: 150 + r() * 180, y: 98, t: 0, life: 900 + r() * 900, vx: (r() - .5) * .02 });
    for (const p of P) p.t += ms;
    for (const e of E) e.t += ms;
    this.puffs = P.filter(p => p.t < p.life).slice(-260);
    this.embersUp = E.filter(e => e.t < e.life);
    for (const c of this.drift) { c.x += c.v * ms / 1000; if (c.x > 500) c.x = -150; }
  },

  // מונה סודות: "שקיות x/3 · חברה ?/✓"
  secretsHUD() {
    const st = Save.state, n = W3_BAG_KEYS.filter(k => st.bags[k]).length, f = this.shaiFound();
    const key = n + '|' + f; if (this._sec === key) return; this._sec = key;
    this.L.q('.secrets').innerHTML = `<span>שקיות <bdi dir="ltr">${n}/3</bdi></span><span class="sep"></span><span>חברה ${f ? icon('heart') : '<bdi>?</bdi>'}</span>`;
  },

  draw(t) {
    const T = t * 1000, L = this.Lay, sid = this.cur;
    drawImg(`world3/${sid}/ground`, 0, 0);
    // גחלים חיות על הכתמים החרוכים
    (L.embers || []).forEach(([x, y], i) => {
      const p = (T / 90 + i * 37) % 40; if (p >= 14) return;
      ctx.fillStyle = p < 5 ? '#FFE69A' : p < 10 ? '#FFAE48' : '#EE6A2A'; ctx.fillRect(x, y, 1, 1); if (p < 4) ctx.fillRect(x + 1, y, 1, 1);
    });
    const dr = [];
    for (const o of L.objects) {
      const sway = o.id.startsWith('fan') ? Math.round(Math.sin(T / 260 + o.x) * 1.2) : 0;
      dr.push({ foot: o.foot, draw: () => { if (o.block && !/bush|lizzy|charred|dead|fan|stage/.test(o.id)) shadowAt(o.x + o.w / 2, o.foot - 1, o.w * .38); drawImg(`world3/${sid}/obj_${o.id}`, o.x + sway, o.y); } });
    }
    if (L.shai && !this.shaiFound()) dr.push({ foot: L.shai.foot + 6, draw: () => drawImg('kitchen/friend_shai', L.shai.x - 12, L.shai.top + (Math.floor(T / 900) % 2)) });
    for (const kind of this.bagsLeft()) {
      const b = L.bags[kind];
      dr.push({ foot: b.order || b.foot - 6, draw: () => {
        const bob = kind === 'move' ? Math.round(Math.sin(T / 420)) : 0;
        drawImg('world3/bag_' + kind, b.x - 7, b.foot - 17 + bob);
        if (kind === 'move') twinkle(b.x, b.foot - 21, T);
      } });
    }
    for (const v of this.veg) {
      if (!v.alive && v.poof <= 0) continue;
      dr.push({ foot: v.foot, draw: () => {
        if (!v.alive) { v.poof -= 16; ctx.globalAlpha = Math.max(0, v.poof / 600); }
        const im = Assets.get(`world3/veg_${v.kind}_map`); if (!im) return;
        const hop = v.kind === 'pepper' ? Math.abs(Math.round(Math.sin(v.t / 110) * 3)) : Math.abs(Math.round(Math.sin(v.t / 220)));
        shadowAt(v.x, v.foot, 6);
        ctx.save(); if (v.dir < 0) { ctx.translate(Math.round(v.x) * 2, 0); ctx.scale(-1, 1); }
        ctx.drawImage(im, Math.round(v.x - im.width / 2), v.foot - im.height - hop); ctx.restore(); ctx.globalAlpha = 1;
        // הלהבה על הגבעול של הפלפל מהבהבת
        if (v.alive && v.kind === 'pepper' && (T / 140 | 0) % 3 === 0) { ctx.fillStyle = '#FFC24A'; ctx.fillRect(Math.round(v.x) + (v.dir < 0 ? -1 : 0), v.foot - im.height - hop - 2, 1, 1); }
      } });
    }
    dr.push({ foot: this.w.mai.y, draw: () => this.w.drawMai() });
    dr.sort((a, b) => a.foot - b.foot).forEach(d => d.draw());
    // ענן העשן מעל הדרך הסודית (נושם לאט)
    for (const id in (L.fogbanks || {})) {
      const [fx, fy, , , al] = L.fogbanks[id], im = Assets.get(`world3/${sid}/${id}`); if (!im) continue;
      ctx.globalAlpha = al * (.85 + .15 * Math.sin(T / 1400)); ctx.drawImage(im, fx + Math.round(Math.sin(T / 2200) * 3), fy); ctx.globalAlpha = 1;
    }
    // עמודי עשן וניצוצות שעולים
    for (const p of this.puffs) {
      const k = p.t / p.life, r = p.big ? 2 + k * 13 : 1 + k * 5;
      ctx.globalAlpha = .46 * (1 - k * .9); ctx.fillStyle = p.big ? (k < .35 ? '#3E2E3C' : '#6E5E6C') : '#A898A6';
      ctx.beginPath(); ctx.arc(Math.round(p.x + Math.sin(p.t / 350) * 3 + k * (p.big ? 26 : 10)), Math.round(p.y - k * (p.big ? 80 : 40)), r, 0, 7); ctx.fill();
    }
    for (const e of this.embersUp) {
      const k = e.t / e.life; ctx.globalAlpha = 1 - k * .8; ctx.fillStyle = k < .4 ? '#FFE69A' : k < .7 ? '#FFAE48' : '#EE6A2A';
      ctx.fillRect(Math.round(e.x + e.vx * e.t + Math.sin(e.t / 120) * 1.5), Math.round(e.y - k * 28), 1, 1);
    }
    ctx.globalAlpha = 1;
    const smoke = Assets.get('world3/smoke');
    if (smoke) for (const c of this.drift) { ctx.globalAlpha = .3; ctx.drawImage(smoke, Math.round(c.x), c.y, Math.round(130 * c.s), Math.round(56 * c.s)); ctx.globalAlpha = 1; }
    this.w.drawMarks();
    if (Game.overlays.length) WalkUI.label(this.L, this.w);   // מסתירים את התווית כשחלון פתוח
    if (this.fade > 0) { ctx.fillStyle = `rgba(11,15,26,${this.fade})`; ctx.fillRect(0, 0, W, H); }
  },
};
