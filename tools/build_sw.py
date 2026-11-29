#!/usr/bin/env python3
"""
בונה את sw.js – ה-Service Worker של האפליקציה (PWA). טיקט #1.

  python3 tools/build_sw.py           כותב sw.js מחדש
  python3 tools/build_sw.py --check   רק בודק שה-sw.js מעודכן (יוצא עם שגיאה אם לא)

• רשימת הקבצים = כל מה שהמשחק צריך כדי לרוץ בלי אינטרנט (index.html, css, js, assets).
• הגרסה = טביעת אצבע של התוכן של כל הקבצים. כל שינוי בקובץ כלשהו ← גרסה חדשה ← הטלפון מוריד את
  העדכון בפעם הבאה שפותחים את האפליקציה. לכן: **להריץ את זה לפני כל commit שמשנה את המשחק.**
• התמונות האמיתיות (assets/photos/, photos_real.png, photo_*.jpg) לא נכנסות לרשימה ולא נשמרות אף פעם.
"""
import hashlib, os, sys, fnmatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'sw.js')

INCLUDE_DIRS = ['css', 'js', 'assets']
TOP_FILES = ['index.html', 'manifest.webmanifest']
EXCLUDE = ['assets/photos/*', 'assets/kitchen/photos_real.png', 'assets/kitchen/photo_*',   # פרטיות
           '*.ttf', '*.md', '*.json', '*/.DS_Store', '.DS_Store']                             # לא צריך בזמן משחק (layout.json כבר בתוך art-data.js)


def files():
    out = [f for f in TOP_FILES if os.path.exists(os.path.join(ROOT, f))]
    for d in INCLUDE_DIRS:
        for base, _, names in os.walk(os.path.join(ROOT, d)):
            for n in names:
                rel = os.path.relpath(os.path.join(base, n), ROOT).replace(os.sep, '/')
                if not any(fnmatch.fnmatch(rel, p) for p in EXCLUDE): out.append(rel)
    return sorted(set(out))


def build():
    fl = files(); h = hashlib.sha1()
    for f in fl:
        h.update(f.encode()); h.update(open(os.path.join(ROOT, f), 'rb').read())
    version = h.hexdigest()[:12]
    lst = ',\n  '.join(f"'{f}'" for f in fl)
    return f"""// נוצר אוטומטית ע"י tools/build_sw.py – לא לערוך ידנית. טיקט #1 (PWA).
// שומר את כל קובצי המשחק בטלפון, כדי שיעבוד גם בלי אינטרנט. גרסה חדשה = כל שינוי בקבצים.
const VERSION = '{version}';
const CACHE = 'qos-' + VERSION;
const FILES = [
  './',
  {lst}
];

// התקנה: מורידים את כל הקבצים של הגרסה הזו (תמיד מהרשת, לא מעותק ישן)
self.addEventListener('install', e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {{ cache: 'reload' }})))).then(() => self.skipWaiting()));
}});
// הפעלה: מוחקים את הגרסאות הקודמות
self.addEventListener('activate', e => {{
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('qos-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
}});
// כל בקשה: קודם מהקבצים השמורים; מה שלא ברשימה (למשל התמונות האמיתיות) – רק מהרשת, ולא נשמר
self.addEventListener('fetch', e => {{
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(c => c.match(req, {{ ignoreSearch: true }})
    .then(hit => hit || (req.mode === 'navigate' ? c.match('./') : null))
    .then(hit => hit || fetch(req))));
}});
"""


if __name__ == '__main__':
    text = build()
    if '--check' in sys.argv:
        ok = os.path.exists(OUT) and open(OUT, encoding='utf-8').read() == text
        print('sw.js מעודכן' if ok else 'sw.js לא מעודכן – להריץ: python3 tools/build_sw.py')
        sys.exit(0 if ok else 1)
    open(OUT, 'w', encoding='utf-8').write(text)
    print('sw.js נכתב ·', len(files()), 'קבצים · גרסה', text.split("VERSION = '")[1][:12])
