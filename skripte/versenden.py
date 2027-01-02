# -*- coding: utf-8 -*-
"""Türchen des Tages aufschließen und auf die Webseite stellen.

Läuft einmal am Morgen über GitHub Actions:
  1. Beitrag des heutigen Tages entschlüsseln
  2. auf der Webseite freischalten

Nötig ist nur ein Geheimnis: POST_KEY, der Schlüssel für die Beiträge.

Der Mailversand liegt still, weil web.de die Anmeldung von außen
abgelehnt hat. Der Programmteil dafür bleibt erhalten. Wer ihn wieder
einschalten will, setzt MAIL_AKTIV auf ja und hinterlegt MAIL_USER,
MAIL_PASS und MAIL_TO.
"""
import datetime as dt
import html
import json
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from krypto import entschluesseln  # noqa: E402

WURZEL = Path(__file__).resolve().parent.parent
BEITRAEGE = WURZEL / 'beitraege'
DOCS = WURZEL / 'docs'
ARCHIV = DOCS / 'beitraege.json'

ZONE = ZoneInfo('Europe/Berlin')
ABFLUG = dt.date(2027, 3, 26)
SEITE = os.environ.get('SEITEN_URL', '').rstrip('/')

TEAL = '#0F6E6E'
RUST = '#B0741F'
DUNKEL = '#233038'
CREME = '#FBF8F2'
GRAU = '#6B7A82'


# ---------------------------------------------------------------- Hilfen
def heute() -> dt.date:
    vorgabe = os.environ.get('DATUM', '').strip()
    if vorgabe:
        return dt.date.fromisoformat(vorgabe)
    return dt.datetime.now(ZONE).date()


def faellige_tage(archiv: list) -> list:
    """Alle Tage, die heute offen sein muessten, aber noch zu sind.

    Die Uhr von GitHub ist nicht verlaesslich: ein geplanter Lauf kann
    sich verspaeten oder ganz ausfallen. Darum schaut jeder Lauf nicht
    nur auf den heutigen Tag, sondern holt alles nach, was liegen
    geblieben ist. Ein verpasster Morgen heilt sich so von selbst.
    """
    vorgabe = os.environ.get('DATUM', '').strip()
    if vorgabe:
        return [dt.date.fromisoformat(vorgabe)]

    bis = dt.datetime.now(ZONE).date()
    offen = {e['datum'] for e in archiv}
    erzwingen = os.environ.get('ERZWINGEN', '').lower() in ('1', 'true', 'ja')

    tage = []
    for datei in sorted(BEITRAEGE.glob('*.enc')):
        try:
            tag = dt.date.fromisoformat(datei.stem)
        except ValueError:
            continue
        if tag > bis:
            continue
        if tag.isoformat() in offen and not (erzwingen and tag == bis):
            continue
        tage.append(tag)
    return tage


def absatzweise(text: str) -> list:
    return [t.strip() for t in text.split('\n\n') if t.strip()]


def fett(text: str) -> str:
    """*Sternchen* werden zu fettem Text, der Rest wird maskiert."""
    teile = text.split('*')
    raus = []
    for i, teil in enumerate(teile):
        sicher = html.escape(teil)
        raus.append(f'<strong>{sicher}</strong>' if i % 2 else sicher)
    return ''.join(raus)


# ---------------------------------------------------------------- E-Mail
def mail_html(b: dict, rest: int) -> str:
    absaetze = ''.join(
        f'<p style="margin:0 0 16px;font-size:17px;line-height:1.62;color:{DUNKEL}">{fett(a)}</p>'
        for a in absatzweise(b['text'])
    )
    links = ''
    if b.get('links'):
        zeilen = ''.join(
            f'<li style="margin:0 0 8px;font-size:15px;line-height:1.5">'
            f'<a href="{html.escape(l["url"])}" style="color:{TEAL};text-decoration:underline">'
            f'{html.escape(l["titel"])}</a></li>'
            for l in b['links']
        )
        links = (
            f'<div style="margin:26px 0 0;padding:18px 20px;background:#F2EFE7;border-radius:10px">'
            f'<div style="font-size:12px;letter-spacing:1.4px;text-transform:uppercase;'
            f'color:{GRAU};margin-bottom:10px">Zum Nachlesen</div>'
            f'<ul style="margin:0;padding-left:18px;color:{DUNKEL}">{zeilen}</ul></div>'
        )
    morgen = ''
    if b.get('morgen'):
        morgen = (
            f'<div style="margin:26px 0 0;padding-top:18px;border-top:1px solid #E2DCCF">'
            f'<div style="font-size:12px;letter-spacing:1.4px;text-transform:uppercase;'
            f'color:{RUST};margin-bottom:6px">Morgen früh</div>'
            f'<p style="margin:0;font-size:16px;line-height:1.55;color:{DUNKEL};font-style:italic">'
            f'{fett(b["morgen"])}</p></div>'
        )
    fussnote = ''
    if SEITE:
        fussnote = (
            f'<p style="margin:22px 0 0;font-size:13px;color:{GRAU};text-align:center">'
            f'<a href="{SEITE}" style="color:{TEAL}">Alle bisherigen Türchen ansehen</a></p>'
        )
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#EAE5DA">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"
       style="background:#EAE5DA;padding:22px 12px">
<tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"
       style="max-width:610px;background:{CREME};border-radius:14px;overflow:hidden">
  <tr><td style="background:{TEAL};padding:20px 28px">
    <div style="font-size:12px;letter-spacing:2.2px;text-transform:uppercase;color:#9FD3CE">
      Kalifornien &amp; Nevada 2027</div>
    <div style="font-size:27px;font-weight:700;color:#FFFFFF;margin-top:5px">
      Noch {rest} {'Tag' if rest == 1 else 'Tage'}</div>
  </td></tr>
  <tr><td style="padding:28px 28px 30px">
    <div style="font-size:12px;letter-spacing:1.6px;text-transform:uppercase;color:{RUST};
                margin-bottom:8px">{html.escape(b['rubrik'])}</div>
    <h1 style="margin:0 0 18px;font-size:24px;line-height:1.28;color:{DUNKEL}">
      {html.escape(b['titel'])}</h1>
    {absaetze}{links}{morgen}
  </td></tr>
  <tr><td style="background:#F2EFE7;padding:14px 28px;text-align:center;
                 font-size:12px;color:{GRAU}">
    Türchen {b['nummer']} von 83 &nbsp;·&nbsp; Abflug am 26. März 2027
  </td></tr>
</table>
{fussnote}
</td></tr></table></body></html>"""


def mail_text(b: dict, rest: int) -> str:
    zeilen = [f"NOCH {rest} {'TAG' if rest == 1 else 'TAGE'}",
              '', b['rubrik'].upper(), b['titel'], '']
    zeilen += absatzweise(b['text'].replace('*', ''))
    if b.get('links'):
        zeilen += ['', 'Zum Nachlesen:']
        zeilen += [f"  {l['titel']}: {l['url']}" for l in b['links']]
    if b.get('morgen'):
        zeilen += ['', 'Morgen früh: ' + b['morgen'].replace('*', '')]
    zeilen += ['', f"Türchen {b['nummer']} von 83. Abflug am 26. März 2027."]
    return '\n\n'.join(zeilen)


def versenden(b: dict, rest: int) -> None:
    roh_user = os.environ['MAIL_USER']
    roh_pass = os.environ['MAIL_PASS']
    absender = roh_user.strip()
    passwort = roh_pass.strip()
    empfaenger = [e.strip() for e in os.environ['MAIL_TO'].split(',') if e.strip()]

    # Diagnose ohne Preisgabe: das Protokoll dieses Projekts ist oeffentlich.
    if absender != roh_user:
        print('Hinweis: Im Benutzernamen steckten Leerzeichen, die wurden entfernt.')
    if passwort != roh_pass:
        print('Hinweis: Im Passwort steckten Leerzeichen, die wurden entfernt.')
    if '@' not in absender:
        print('Achtung: MAIL_USER ist keine vollstaendige Adresse.')
    print(f'Anmeldung bei smtp.web.de, Empfaenger: {len(empfaenger)}')

    nachricht = EmailMessage()
    nachricht['Subject'] = f"Noch {rest} {'Tag' if rest == 1 else 'Tage'}: {b['titel']}"
    nachricht['From'] = formataddr(('Kalifornien 2027', absender))
    nachricht['To'] = ', '.join(empfaenger)
    nachricht.set_content(mail_text(b, rest))
    nachricht.add_alternative(mail_html(b, rest), subtype='html')

    with smtplib.SMTP('smtp.web.de', 587, timeout=60) as server:
        server.ehlo()
        server.starttls(context=ssl.create_default_context())
        server.login(absender, passwort)
        server.send_message(nachricht)
    print(f'Mail verschickt an {len(empfaenger)} Empfänger.')


# ---------------------------------------------------------------- Ablauf
def oeffnen(tag: dt.date, archiv: list) -> bool:
    """Ein einzelnes Tuerchen aufschliessen. Gibt zurueck, ob sich etwas aenderte."""
    quelle = BEITRAEGE / f'{tag.isoformat()}.enc'
    if not quelle.exists():
        print(f'Kein Beitrag für {tag}. Nichts zu tun.')
        return False

    beitrag = entschluesseln(quelle.read_bytes(), os.environ['POST_KEY'])
    rest = max((ABFLUG - tag).days, 0)

    if os.environ.get('NUR_PROBE', '').lower() in ('1', 'true', 'ja'):
        print(mail_text(beitrag, rest))
        return False

    # Der Mailversand ist abgeschaltet. Die Webseite ist der Weg.
    # Zum Wiedereinschalten: MAIL_AKTIV auf ja setzen und gueltige
    # Zugangsdaten in MAIL_USER, MAIL_PASS und MAIL_TO hinterlegen.
    if os.environ.get('MAIL_AKTIV', '').lower() in ('1', 'true', 'ja'):
        try:
            versenden(beitrag, rest)
        except Exception as fehler:
            print(f'Versand nicht moeglich ({type(fehler).__name__}). '
                  f'Der Beitrag geht trotzdem auf die Webseite.')

    beitrag['rest'] = rest
    for i, vorhanden in enumerate(archiv):
        if vorhanden['datum'] == beitrag['datum']:
            archiv[i] = beitrag
            break
    else:
        archiv.append(beitrag)
    print(f'Türchen {beitrag["nummer"]} vom {tag} auf der Webseite freigeschaltet.')
    return True


def main() -> int:
    archiv = json.loads(ARCHIV.read_text('utf-8')) if ARCHIV.exists() else []
    tage = faellige_tage(archiv)

    if not tage:
        print('Alles offen, was offen sein soll. Nichts zu tun.')
        return 0
    if len(tage) > 1:
        print(f'Es sind {len(tage)} Türchen fällig, davon wurden welche '
              f'verpasst. Sie werden jetzt nachgeholt.')

    geaendert = False
    for tag in tage:
        if oeffnen(tag, archiv):
            geaendert = True

    if geaendert:
        archiv.sort(key=lambda e: e['datum'])
        DOCS.mkdir(exist_ok=True)
        ARCHIV.write_text(json.dumps(archiv, ensure_ascii=False, indent=1), 'utf-8')
        print(f'{len(archiv)} Türchen stehen nun auf der Webseite.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
