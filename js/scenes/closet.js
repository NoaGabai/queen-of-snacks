// =====================================================================
// הארון של מאי (art-closet-phone.md ← 1, closet_screen.html). נפתח מהארון במטבח.
//   משמאל: הארון הפתוח, ומאי בגודל כפול על השטיח – משתנה בזמן אמת לפי האביזרים.
//   מימין: לוח עם שתי לשוניות – 4 מהלכים (מתוך 12) ו-2 אביזרים (מתוך 6).
// כללים: לפחות מהלך אחד תמיד נשאר. כשהמשבצות מלאות לא מחליפים לבד – מבקשים להוריד קודם.
// המספרים (כמה משבצות, האפקטים) באים מ-js/config.js.
// =====================================================================

const MOVE_BAG_WORLD = { glasses: 1, cracker: 2, chili: 3, chili_gross: 4 };   // מהלכים שנמצאים בשקית, ובאיזה עולם
const ACC_BAG_WORLD = { pouch: 1, slippers: 2, choc_bracelet: 3, red_polish: 4, salt_shaker: 5 };   // ותיק הנישנושים: כל 5 החברות
const CLOSET_MAI = { x: 170, foot: 256 };   // איפה מאי עומדת (בעולם 480×270), על השטיח

const CLOSET_IMAGES = () => {
  const ics = Object.values(CFG.accessories).map(a => a.ic), list = ['closet/bg_closet', 'closet/mai_none'];
  ics.forEach((a, i) => { list.push('closet/mai_' + a); ics.slice(i + 1).forEach(b => list.push(`closet/mai_${a}_${b}`)); });
  return list;
};

const ClosetScene = {
  id: 'closet', countsTime: true,

  enter() {
    this.tab = 'moves'; this.focusId = null; this.spark = null; this.T = 0;
    this.L = Layer(`<div class="panel closet">
        <div class="head"><h2>הארון של מאי</h2>${act({ k: 'close', title: 'סגירה', cls: 'close' })}</div>
        <div class="tabs">${act({ k: 'tab:moves', title: 'מהלכים', cls: 'tab' })}${act({ k: 'tab:acc', title: 'אביזרים', cls: 'tab' })}</div>
        <div><div class="lbl"></div><div class="slots"></div></div>
        <div class="grid"></div>
        <div class="info"></div>
      </div>`, { screen: true }).mount();
    this.L.on('close', () => this.close()).on('tab:moves', () => this.setTab('moves')).on('tab:acc', () => this.setTab('acc'));
    this.render('tab:moves');
  },
  exit() { this.L.unmount(); },
  close() { Save.saveNow(); KitchenScene.quiet = true; Game.go(KitchenScene); },
  setTab(t) { this.tab = t; this.focusId = null; this.render('tab:' + t); },

  // ---------------- מה יש ----------------
  list() { return this.tab === 'moves' ? Object.keys(CFG.moves) : Object.keys(CFG.accessories); },
  eq() { return this.tab === 'moves' ? Save.state.moves : Save.state.accessories; },
  max() { return this.tab === 'moves' ? CFG.closet.moves : CFG.closet.accessories; },
  isMove(id) { return id in CFG.moves; },
  owned(id) { const st = Save.state; return this.isMove(id) ? st.movesUnlocked.includes(id) : st.accessoriesOwned.includes(id); },
  name(id) { return this.isMove(id) ? MOVE_NAMES[id] : ACCESSORY_NAMES[id]; },
  ic(id) { return this.isMove(id) ? CFG.moves[id].ic : CFG.accessories[id].ic; },
  // איפה מוצאים פריט נעול
  lockShort(id) {
    const lv = Object.keys(CFG.levels.moves).find(l => CFG.levels.moves[l] === id), w = MOVE_BAG_WORLD[id] || ACC_BAG_WORLD[id];
    return lv ? `רמה <bdi>${lv}</bdi>` : w ? `שקית · עולם <bdi>${w}</bdi>` : 'כל 5 החברות';
  },
  lockLong(id) {
    const lv = Object.keys(CFG.levels.moves).find(l => CFG.levels.moves[l] === id), w = MOVE_BAG_WORLD[id] || ACC_BAG_WORLD[id];
    return lv ? `נפתח ברמה <bdi>${lv}</bdi>` : w ? `שקית מוחבאת ב${WORLD_NAMES[w]}` : 'מוצאים את כל 5 החברות';
  },
  // מה הפריט עושה (המספרים מ-config.js)
  effect(id) {
    if (this.isMove(id)) {
      const m = CFG.moves[id]; if (m.d) return m.d;
      const p = [];
      if (m.pow) p.push(`<bdi>${m.pow}</bdi> נזק`);
      if (m.heal) p.push(`ריפוי <bdi>${m.heal}</bdi>`);
      if (m.burn) p.push(`שורף <bdi>${m.burn}</bdi>`);
      if (m.pierce) p.push('מתעלם מהגנה');
      return p.join(', ');
    }
    const A = CFG.accessories[id];
    return {
      pouch: `מתחילים קרב עם <bdi>+${A.crunch}</bdi> קראנץ׳`, slippers: `<bdi>+${A.hp}</bdi> חיים מקסימליים`,
      choc_bracelet: `מהלכים מתוקים מרפאים עוד <bdi>${A.heal}</bdi>`, red_polish: `שריפה <bdi>+${A.burn}</bdi>`,
      salt_shaker: `מהלכים מלוחים <bdi>+${A.salty}</bdi> נזק`, snack_bag: `<bdi>+${A.rugelach}</bdi> רוגלך לכל יציאה`,
    }[id];
  },
  cost(m) { return m.cost ? Array(m.cost).fill(icon('crunch')).join('') : 'חינם'; },

  // ---------------- הלוח ----------------
  render(focus) {
    const st = Save.state, L = this.L, eq = this.eq(), moves = this.tab === 'moves';
    L.q('[data-k="tab:moves"] .t').innerHTML = `מהלכים <bdi class="n">${st.moves.length}/${CFG.closet.moves}</bdi>`;
    L.q('[data-k="tab:acc"] .t').innerHTML = `אביזרים <bdi class="n">${st.accessories.length}/${CFG.closet.accessories}</bdi>`;
    L.q('[data-k="tab:moves"]').classList.toggle('on', moves); L.q('[data-k="tab:acc"]').classList.toggle('on', !moves);
    L.q('.lbl').innerHTML = moves ? `<bdi>${CFG.closet.moves}</bdi> המהלכים שלוקחים לקרב` : `<bdi>${CFG.closet.accessories}</bdi> אביזרים שמאי לובשת`;
    L.q('.slots').innerHTML = Array.from({ length: this.max() }, (_, i) => eq[i]
      ? `<button class="act slot full" tabindex="-1" data-k="slot${i}" aria-label="${esc(this.name(eq[i]))}">${icon(this.ic(eq[i]))}<span class="x">✕</span></button>`
      : `<div class="slot"></div>`).join('');
    L.q('.grid').innerHTML = this.list().map(id => {
      const own = this.owned(id), on = eq.includes(id), m = CFG.moves[id];
      const d = !own ? this.lockShort(id) : moves ? `${FLAV[m.flav].he} · ${m.cost ? `<bdi>${m.cost}</bdi> קראנץ׳` : 'חינם'}` : 'אביזר';
      return act({ k: 'it:' + id, ic: this.ic(id), flav: moves ? m.flav : null, title: this.name(id), desc: d,
        cls: (on ? 'on' : '') + (own ? '' : ' locked'), side: `<span class="chk">${on ? '✓' : ''}</span>` });
    }).join('');
    eq.forEach((id, i) => L.on('slot' + i, () => this.pick(id)));
    for (const id of this.list()) {
      L.on('it:' + id, () => this.pick(id));
      const b = L.q(`[data-k="it:${id}"]`); b.onpointerenter = e => { if (e.pointerType === 'mouse') { this.focusId = id; this.info(); } };
    }
    L.focus.refresh(focus);
    this.info();
  },
  info(msg) {
    const box = this.L.q('.info');
    if (msg) { box.innerHTML = msg; return; }
    const id = this.focusId;
    if (!id || !this.list().includes(id)) {
      box.innerHTML = this.tab === 'moves' ? `נגיעה במהלך מוסיפה או מורידה אותו. בקרב יש מקום ל-<bdi>${CFG.closet.moves}</bdi>.`
        : `אפשר ללבוש <bdi>${CFG.closet.accessories}</bdi> אביזרים בבת אחת, ורואים אותם על מאי.`;
      return;
    }
    const m = CFG.moves[id];
    box.innerHTML = `<b>${this.name(id)}</b>${m ? ` · ${FLAV[m.flav].he} · <span class="cost">${this.cost(m)}</span>` : ''}<br><span class="eff">${this.effect(id)}</span>${this.owned(id) ? '' : ` · ${this.lockLong(id)}`}`;
  },

  // נגיעה בפריט / במשבצת: מוסיפה או מורידה
  pick(id) {
    const eq = this.eq(), moves = this.isMove(id); this.focusId = id;
    if (!this.owned(id)) { this.info(`<b>${this.name(id)}</b> עוד נעול: ${this.lockLong(id)}.`); return; }
    const i = eq.indexOf(id);
    if (i >= 0) {
      if (moves && eq.length === 1) { this.info('צריך לפחות מהלך אחד לקרב.'); return; }
      eq.splice(i, 1); Sound.back();
    } else if (eq.length >= this.max()) {
      this.info(moves ? 'כל המשבצות מלאות. נגעי במהלך מסומן (או במשבצת) כדי להוריד אותו.' : 'כבר יש שני אביזרים. נגעי באחד כדי להוריד אותו.');
      return;
    } else {
      eq.push(id); Sound.select();
      if (!moves) { this.spark = { t: 0 }; if (id === 'snack_bag') this.say('נישנושיםםםם!'); }
    }
    Save.saveNow();
    this.render('it:' + id);
  },
  say(text) { WalkUI.bubble(this.L, text, CLOSET_MAI.x, 58, 1500); },

  // מאי עם האביזרים (לפי הסדר של הקבצים: pouch, slippers, bracelet, nails, shaker, bag)
  maiImg() {
    const order = Object.values(CFG.accessories).map(a => a.ic);
    const k = Save.state.accessories.map(a => CFG.accessories[a].ic).sort((a, b) => order.indexOf(a) - order.indexOf(b)).join('_');
    return 'closet/mai_' + (k || 'none');
  },

  update(dt) {
    this.T += dt * 1000;
    if (Input.was('b')) { Sound.back(); this.close(); return; }
    this.L.focus.update();
  },

  draw() {
    drawImg('closet/bg_closet', 0, 0);
    const im = Assets.get(this.maiImg()), bob = Math.round(Math.sin(this.T / 420)), M = CLOSET_MAI;
    ctx.fillStyle = 'rgba(58,38,24,.28)'; ctx.beginPath(); ctx.ellipse(M.x, M.foot - 4, 40, 6, 0, 0, 7); ctx.fill();
    if (im) ctx.drawImage(im, M.x - 64, M.foot - 192 + bob, 128, 192);   // בגודל כפול – החריג היחיד, כדי שיראו את הצמיד והלק
    // נצנוץ זהב קטן כשמחליפים אביזר
    const S = this.spark;
    if (S) {
      S.t += 16; const p = S.t / 420;
      if (p >= 1) this.spark = null;
      else for (let i = 0; i < 14; i++) {
        const a = i / 14 * Math.PI * 2, r = 18 + p * 46; ctx.fillStyle = i % 2 ? '#FFF6C8' : '#E2C178';
        ctx.fillRect(Math.round(M.x + Math.cos(a) * r * .8), Math.round(150 + Math.sin(a) * r * 1.1), p < .6 ? 3 : 2, p < .6 ? 3 : 2);
      }
    }
  },
};
