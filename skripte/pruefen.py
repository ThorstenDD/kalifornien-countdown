# -*- coding: utf-8 -*-
"""Prüft den Countdown auf Lücken, Dopplungen und gerissene Fäden.

Aufruf:  POST_KEY=... python3 skripte/pruefen.py

Beantwortet die Fragen, die sich von Hand nicht sicher beantworten lassen:
  Fehlt ein Tag?  Stimmt die Nummer?  Passt die Rubrik zum Wochentag?
  Kommt ein Thema zweimal vor?  Zeigt jeder Ausblick auf den richtigen Tag?
"""
import datetime as dt
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from krypto import entschluesseln  # noqa: E402

WURZEL = Path(__file__).resolve().parent.parent
BEITRAEGE = WURZEL / 'beitraege'
PLAN = WURZEL / 'plan.enc'

ERSTER = dt.date(2027, 1, 2)
LETZTER = dt.date(2027, 3, 25)
ABFLUG = dt.date(2027, 3, 26)

RUBRIK_JE_WOCHENTAG = {
    5: 'Die Zahl des Tages', 6: 'Die große Geschichte',
    0: 'Der Boden unter den Füßen', 1: 'Ottileins Tier der Woche',
    2: 'Was hier einmal geschah', 3: 'Ferdinands Maschinenraum',
    4: 'Teller und Leute',
}
# Der erste Tag hat eine eigene Rubrik.
AUSNAHMEN = {'2027-01-02': 'Tag eins'}

# Wörter, deren Wiederkehr nichts bedeutet
HAEUFIG = set("""der die das und oder in im am an auf aus bei mit von zu zum zur
für ist sind war waren hat haben wird werden man sich nicht ein eine einen einem
eines es als wie auch noch nur schon dann dort hier über unter vor nach den dem
des sie er wir ihr euch uns kalifornien kalifornischen morgen tag tage""".split())


class Pruefung:
    def __init__(self):
        self.fehler = []
        self.warnungen = []
        self.hinweise = []

    def fehler_(self, t): self.fehler.append(t)
    def warnung(self, t): self.warnungen.append(t)
    def hinweis(self, t): self.hinweise.append(t)


def alle_tage():
    t, raus = ERSTER, []
    while t <= LETZTER:
        raus.append(t)
        t += dt.timedelta(days=1)
    return raus


def main() -> int:
    schluessel = os.environ.get('POST_KEY', '')
    if not schluessel:
        print('POST_KEY fehlt.')
        return 2
    p = Pruefung()

    tage = alle_tage()
    print(f'Zeitraum {ERSTER} bis {LETZTER}: {len(tage)} Türchen erwartet.\n')

    beitraege = {}
    fehlend = []
    for i, tag in enumerate(tage, start=1):
        datei = BEITRAEGE / f'{tag.isoformat()}.enc'
        if not datei.exists():
            fehlend.append((i, tag))
            continue
        try:
            beitraege[tag.isoformat()] = entschluesseln(datei.read_bytes(), schluessel)
        except Exception as e:
            p.fehler_(f'{tag}: lässt sich nicht entschlüsseln ({type(e).__name__})')

    # 1 Lücken
    if fehlend:
        erste = fehlend[0]
        p.hinweis(f'{len(fehlend)} Türchen noch nicht geschrieben, '
                  f'das erste ist Nummer {erste[0]} am {erste[1]}.')
        luecken = []
        vorher = None
        for nr, tag in fehlend:
            if vorher is not None and nr != vorher + 1:
                luecken.append(tag)
            vorher = nr
        if luecken:
            p.fehler_('Löcher mitten in der Reihe, fehlende Tage nach einem '
                      'bereits geschriebenen: ' + ', '.join(str(x) for x in luecken))

    # 2 Nummer, Rubrik, Datum
    for i, tag in enumerate(tage, start=1):
        b = beitraege.get(tag.isoformat())
        if not b:
            continue
        if b.get('nummer') != i:
            p.fehler_(f'{tag}: Nummer {b.get("nummer")} statt {i}')
        if b.get('datum') != tag.isoformat():
            p.fehler_(f'{tag}: Datum im Beitrag lautet {b.get("datum")}')
        soll = AUSNAHMEN.get(tag.isoformat(), RUBRIK_JE_WOCHENTAG[tag.weekday()])
        if b.get('rubrik') != soll:
            p.warnung(f'{tag} ({tag.strftime("%A")}): Rubrik "{b.get("rubrik")}" '
                      f'statt "{soll}"')

    # 3 Dopplungen bei Überschriften
    titel = Counter(b['titel'].strip().lower() for b in beitraege.values())
    for t, n in titel.items():
        if n > 1:
            p.fehler_(f'Überschrift kommt {n} mal vor: "{t}"')

    # 4 Auffällig wiederkehrende Stichwörter in Überschriften
    woerter = Counter()
    for b in beitraege.values():
        for w in re.findall(r'[A-Za-zÄÖÜäöüß]{5,}', b['titel'].lower()):
            if w not in HAEUFIG:
                woerter[w] += 1
    for w, n in woerter.items():
        if n >= 3:
            wo = [d for d, b in sorted(beitraege.items()) if w in b['titel'].lower()]
            p.warnung(f'"{w}" steht in {n} Überschriften: {", ".join(wo)}')

    # 5 Der Faden: jeder Ausblick braucht einen Folgetag
    for tag in tage:
        b = beitraege.get(tag.isoformat())
        if not b:
            continue
        morgen = tag + dt.timedelta(days=1)
        if not b.get('morgen'):
            if tag != LETZTER:
                p.warnung(f'{tag}: kein Ausblick auf den nächsten Morgen')
        elif morgen <= LETZTER and morgen.isoformat() not in beitraege:
            p.hinweis(f'{tag}: Ausblick zeigt auf {morgen}, der noch fehlt')
        if tag == LETZTER and b.get('morgen'):
            p.hinweis(f'{tag}: letzter Tag hat noch einen Ausblick, '
                      f'das passt nur, wenn er auf den Abflug zeigt')

    # 6 Form
    for d, b in sorted(beitraege.items()):
        if '–' in b['text'] or '–' in b['titel']:
            p.fehler_(f'{d}: Gedankenstrich im Text')
        for l in b.get('links') or []:
            if not l.get('titel') or not str(l.get('url', '')).startswith('http'):
                p.fehler_(f'{d}: unvollständiger Link {l}')
        if len(b['text'].split()) < 60:
            p.warnung(f'{d}: sehr kurz ({len(b["text"].split())} Wörter)')

    # 7 Abgleich mit dem Redaktionsplan
    if PLAN.exists():
        plan = entschluesseln(PLAN.read_bytes(), schluessel)
        themen = plan.get('themen', {})
        for tag in tage:
            if tag.isoformat() not in themen:
                p.fehler_(f'{tag}: steht nicht im Redaktionsplan')
        gelueftet = [(d, v[1]) for d, v in sorted(themen.items()) if v[1]]
        vier_wochen = (ABFLUG - dt.timedelta(days=28)).isoformat()
        for d, was in gelueftet:
            if d < vier_wochen:
                p.fehler_(f'{d}: Lüftung "{was}" liegt vor dem {vier_wochen}')
        doppelt = [w for w, n in Counter(w for _, w in gelueftet).items() if n > 1]
        if doppelt:
            p.fehler_('Lüftung doppelt geplant: ' + ', '.join(doppelt))
        p.hinweis(f'{len(gelueftet)} Lüftungen geplant, alle in den letzten vier Wochen.')
    else:
        p.warnung('Kein Redaktionsplan hinterlegt.')

    # Bericht
    for name, liste, zeichen in (('FEHLER', p.fehler, '!'),
                                 ('WARNUNG', p.warnungen, '?'),
                                 ('HINWEIS', p.hinweise, '.')):
        for z in liste:
            print(f'{zeichen} {name}: {z}')
    print(f'\n{len(beitraege)} von {len(tage)} geschrieben. '
          f'{len(p.fehler)} Fehler, {len(p.warnungen)} Warnungen.')
    return 1 if p.fehler else 0


if __name__ == '__main__':
    raise SystemExit(main())
