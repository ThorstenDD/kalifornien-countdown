# -*- coding: utf-8 -*-
"""Beiträge aus inhalt/ verschlüsselt nach beitraege/ schreiben.

Aufruf:   POST_KEY=... python3 skripte/verschluesseln.py
"""
import importlib.util
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from krypto import verschluesseln  # noqa: E402

WURZEL = Path(__file__).resolve().parent.parent
QUELLE = WURZEL / 'inhalt'
ZIEL = WURZEL / 'beitraege'

PFLICHT = ('datum', 'nummer', 'rubrik', 'titel', 'text')


def laden(pfad: Path) -> list:
    spec = importlib.util.spec_from_file_location(pfad.stem, pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul.BEITRAEGE


def main() -> int:
    schluessel = os.environ.get('POST_KEY', '')
    if not schluessel:
        print('POST_KEY fehlt.')
        return 1

    ZIEL.mkdir(exist_ok=True)
    gesamt = 0
    for datei in sorted(QUELLE.glob('*.py')):
        for b in laden(datei):
            fehlend = [f for f in PFLICHT if not b.get(f)]
            if fehlend:
                print(f'  FEHLER {datei.name}: {fehlend} fehlt in {b.get("datum")}')
                return 1
            if '–' in b['text'] or '–' in b['titel']:
                print(f'  FEHLER: Gedankenstrich in {b["datum"]}')
                return 1
            (ZIEL / f'{b["datum"]}.enc').write_bytes(verschluesseln(b, schluessel))
            gesamt += 1
    print(f'{gesamt} Beiträge verschlüsselt nach {ZIEL.name}/')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
