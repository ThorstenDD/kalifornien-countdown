# Kalifornien und Nevada 2027: der Countdown

Jeden Morgen um 6:30 Uhr öffnet sich ein Türchen auf
https://thorstendd.github.io/kalifornien-countdown/

83 Stück, vom 2. Januar bis zum 25. März 2027. Dazu eine Kalenderdatei, die
jeden Morgen erinnert und direkt auf die Seite führt.

Die Beiträge liegen **verschlüsselt** im Ordner `beitraege/`. Auch wer dieses
Projekt öffnet, kann nicht vorblättern. Erst der tägliche Lauf entschlüsselt
den Beitrag des Tages und stellt ihn auf die Seite.

---

## Was eingerichtet ist

* Ein Geheimnis: `POST_KEY`, der Schlüssel für die Beiträge.
* Unter Settings, Actions: **Read and write permissions**, damit der Lauf
  die Seite fortschreiben darf.
* Unter Settings, Pages: **Deploy from a branch**, `main`, Ordner `/docs`.

## Der Mailversand liegt still

Ursprünglich sollte der Beitrag zusätzlich per Mail kommen. web.de hat die
Anmeldung von außen in vier Anläufen mit `535 Authentication credentials
invalid` abgelehnt, obwohl der Zugriff für externe Programme freigeschaltet
war. Der Programmteil dafür ist erhalten, aber abgeschaltet.

Zum Wiedereinschalten, etwa über einen Versanddienst wie Brevo:

1. Unter Settings, Secrets and variables, Actions, Reiter **Variables** eine
   Variable `MAIL_AKTIV` mit dem Wert `ja` anlegen.
2. Die Geheimnisse `MAIL_USER`, `MAIL_PASS` und `MAIL_TO` hinterlegen.
3. In `skripte/versenden.py` in der Funktion `versenden` den Server
   `smtp.web.de` durch den des neuen Anbieters ersetzen.

## Qualitätssicherung

`POST_KEY=... python3 skripte/pruefen.py` prüft den ganzen Kalender:
fehlende Tage, falsche Nummern, Rubrik gegen Wochentag, doppelte
Überschriften, wiederkehrende Stichwörter, gerissene Ausblicke auf den
nächsten Morgen, Gedankenstriche, unvollständige Links und den Abgleich
mit dem Redaktionsplan. Vor jeder neuen Charge laufen lassen.

### Regel für Links

Jeder Beitrag bekommt ein bis zwei Links, und zwar nach Möglichkeit auf die
deutsche Wikipedia. Grund: Diese Adressen lassen sich automatisch prüfen, alle
anderen nicht. `pruefen.py` fragt jeden Wikipedia-Link bei Wikipedia selbst ab
und meldet fehlende Artikel als Fehler und Weiterleitungen als Warnung.

Ein Link auf eine andere Seite ist erlaubt, wenn er echten Mehrwert bringt, etwa
eine Live-Kamera. Er muss dann vorher von Hand geprüft und die Adresse aus einer
Quelle übernommen worden sein, nie aus dem Gedächtnis gebildet.

Die Wikipedia-Abfrage ist stark gedrosselt. Meldet die Prüfung, dass Abfragen
nicht durchkamen, hilft es, sie eine Minute später noch einmal laufen zu lassen.
`OHNE_NETZ=ja` überspringt diesen Teil.

Der Redaktionsplan liegt verschlüsselt als `plan.enc` im Projekt: für alle
83 Tage das Thema und die Angabe, welcher Höhepunkt an welchem Tag gelüftet
wird. Er gehört verschlüsselt dorthin, weil er sonst alles vorwegnimmt.

## Einen Beitrag nachschalten oder wiederholen

Reiter **Actions**, links **Countdown am Morgen**, rechts **Run workflow**.

* *Abweichendes Datum*: etwa `2027-01-09`
* *Nur anzeigen*: `ja` zeigt den Beitrag nur im Protokoll, ohne ihn
  freizuschalten. Achtung, das Protokoll ist öffentlich lesbar.
* *Erzwingen*: `ja` schaltet noch einmal frei, auch wenn es schon geschehen ist.

Ein versehentlich zu früh geöffnetes Türchen nimmt man zurück, indem man in
`docs/beitraege.json` den betreffenden Eintrag entfernt. Ganz zurücksetzen:
Inhalt durch `[]` ersetzen.

## Wann genau läuft es?

Der Zeitplan steht auf 5:30 Uhr Weltzeit, also 6:30 Uhr deutscher Winterzeit.
GitHub startet solche Aufträge gelegentlich ein paar Minuten später. Der
Countdown endet am 25. März, also vor der Zeitumstellung am 28. März.

## Wenn etwas klemmt

| Meldung im Protokoll | Ursache |
|---|---|
| `InvalidToken` | `POST_KEY` stimmt nicht |
| `Kein Beitrag für …` | für dieses Datum liegt keine Datei in `beitraege/` |
| `Permission denied` beim Hochladen | Read and write permissions fehlen |

Schlägt ein Lauf fehl, schickt GitHub eine Nachricht an die Kontoadresse.

## Aufbau

```
beitraege/            ein verschlüsselter Beitrag je Tag
docs/                 die Webseite, beitraege.json wächst täglich
docs/bilder/          Kopfbilder je Reiseabschnitt und das Symbol
skripte/versenden.py  der tägliche Lauf
skripte/krypto.py     Ver- und Entschlüsselung
skripte/pruefen.py    Prüfung auf Lücken, Dopplungen und tote Links
skripte/wikipedia.py  Wikipedia-Titel im Stapel abfragen
plan.enc              Redaktionsplan, verschlüsselt
.github/workflows/    der Zeitplan
```

Die unverschlüsselten Texte liegen nicht in diesem Projekt.
