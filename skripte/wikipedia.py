# -*- coding: utf-8 -*-
"""Wikipedia-Titel im Stapel prüfen: gibt es den Artikel, und wohin leitet er weiter?"""
import json
import subprocess
import time
from urllib.parse import urlencode, quote

UA = 'KalifornienCountdown/1.0 (privates Familienprojekt)'


def abfrage(titel, sprache='de', versuche=20):
    q = urlencode({'action': 'query', 'format': 'json', 'redirects': '1',
                   'titles': '|'.join(titel)})
    url = f'https://{sprache}.wikipedia.org/w/api.php?{q}'
    for i in range(versuche):
        p = subprocess.run(['curl', '-sS', '-H', f'User-Agent: {UA}',
                            '-w', '\n%{http_code}', url],
                           capture_output=True, timeout=90)
        roh = p.stdout
        t = roh.rfind(b'\n')
        if roh[t + 1:].decode().strip() == '200':
            return json.loads(roh[:t].decode())['query']
        time.sleep(min(4 + i * 4, 30))
    return None


def pruefe(titel, sprache='de'):
    """-> {gesuchter Titel: echter Titel oder None}"""
    raus = {}
    for i in range(0, len(titel), 40):
        teil = titel[i:i + 40]
        d = abfrage(teil, sprache)
        if d is None:
            for t in teil:
                raus[t] = '??'
            continue
        nach = {r['from']: r['to'] for r in d.get('redirects', [])}
        norm = {n['from']: n['to'] for n in d.get('normalized', [])}
        vorhanden = {p['title'] for p in d['pages'].values() if 'missing' not in p}
        for t in teil:
            ziel = nach.get(norm.get(t, t), norm.get(t, t))
            raus[t] = ziel if ziel in vorhanden else None
        time.sleep(3)
    return raus


if __name__ == '__main__':
    import sys
    titel = [z.strip() for z in sys.stdin if z.strip()]
    for gesucht, echt in pruefe(titel).items():
        if echt == gesucht:
            print(f'  OK        {gesucht}')
        elif echt == '??':
            print(f'  UNKLAR    {gesucht}  (Abfrage kam nicht durch)')
        elif echt:
            print(f'  UMLEITUNG {gesucht}  ->  {echt}')
        else:
            print(f'  FEHLT     {gesucht}')
