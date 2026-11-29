#!/usr/bin/env python3
"""שרת מקומי לבדיקות בדפדפן (פיתוח בלבד). כמו python3 -m http.server, אבל אומר לדפדפן לא לשמור עותקים ישנים,
כדי שכל שינוי בקוד יופיע מיד אחרי רענון. הרצה מתיקיית המשחק: python3 tools/serve.py [פורט]"""
import http.server, sys

class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
http.server.ThreadingHTTPServer(('127.0.0.1', port), NoCache).serve_forever()
