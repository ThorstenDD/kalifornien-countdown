# Kalifornien und Nevada 2027: der Countdown

Jeden Morgen um 6:30 Uhr eine kleine Geschichte per E-Mail, vom 2. Januar bis zum
25. März 2027. Dazu eine Webseite, auf der alle bisherigen Türchen stehen.

Die Beiträge liegen **verschlüsselt** im Ordner `beitraege/`. Auch wer dieses
Repository öffnet, kann nicht vorblättern. Erst der tägliche Lauf entschlüsselt
den Beitrag des Tages, verschickt ihn und stellt ihn auf die Webseite.

---

## Einrichtung in sechs Schritten

### 1. Versand über externe Programme bei web.de freischalten

Bei web.de anmelden, dann: **Einstellungen**, Bereich **POP3/IMAP Abruf**, dort
den Zugriff für externe Programme aktivieren. Ohne diesen Haken lehnt web.de
jeden Versand ab.

Wer die Zwei-Faktor-Anmeldung nutzt, legt zusätzlich unter **Sicherheit** ein
anwendungsspezifisches Passwort an und verwendet dieses statt des normalen.

Hinweis: Wird der Zugang lange nicht genutzt, schaltet web.de ihn wieder ab.
Falls der Versand irgendwann ohne erkennbaren Grund scheitert, zuerst hier nachsehen.

### 2. Repository anlegen

Auf github.com oben rechts auf **+**, dann **New repository**.

* Name: `kalifornien-countdown`
* Sichtbarkeit: **Public**. Die Beiträge sind verschlüsselt, es ist nichts lesbar.
  Öffentlich muss es sein, weil die Webseite sonst Geld kostet.
* Kein Häkchen bei „Add a README file“.

Danach den Inhalt dieses Ordners hochladen: auf der leeren Repository-Seite auf
**uploading an existing file**, alle Dateien und Ordner hineinziehen, unten auf
**Commit changes**.

### 3. Die drei Geheimnisse hinterlegen

Im Repository: **Settings**, links **Secrets and variables**, darunter
**Actions**, dann **New repository secret**. Vier Stück anlegen:

| Name | Inhalt |
|---|---|
| `POST_KEY` | der Schlüssel für die Beiträge (kommt separat von mir) |
| `MAIL_USER` | `Thorsten.rehmeyer@web.de` |
| `MAIL_PASS` | das Web.de-Passwort aus Schritt 1 |
| `MAIL_TO` | `Thorsten.rehmeyer@web.de,Simone.rehmeyer@yahoo.com` |

Die Namen müssen exakt so geschrieben sein, Groß- und Kleinschreibung zählt.

### 4. Webseite einschalten

**Settings**, links **Pages**. Unter *Source* **Deploy from a branch** wählen,
Branch `main`, Ordner `/docs`, dann **Save**.

Nach ein bis zwei Minuten steht dort die Adresse der Seite, etwa
`https://deinname.github.io/kalifornien-countdown/`.

Diese Adresse noch eintragen: **Settings**, **Secrets and variables**,
**Actions**, Reiter **Variables**, **New repository variable**,
Name `SEITEN_URL`, Wert die Adresse. Dann steht in jeder Mail ein Link darauf.

### 5. Probelauf ohne Versand

Reiter **Actions**, links **Countdown am Morgen**, rechts **Run workflow**.

* *Abweichendes Datum*: `2027-01-02`
* *Nur anzeigen*: `ja`

Starten. Nach etwa einer Minute lässt sich im Protokoll der ganze Beitrag lesen.
Wenn das klappt, stimmen Schlüssel und Dateien.

### 6. Echter Probelauf

Dasselbe noch einmal, aber *Nur anzeigen* auf `nein`. Jetzt geht die Mail
tatsächlich raus. Wenn sie ankommt, ist alles fertig, und ab dem nächsten
Morgen läuft es von allein.

Falls beim Probelauf ein Türchen versehentlich zu früh freigeschaltet wurde:
in `docs/beitraege.json` den Inhalt wieder durch `[]` ersetzen.

---

## Wann genau kommt die Mail?

Der Zeitplan steht auf 5:30 Uhr Weltzeit, also 6:30 Uhr deutscher Winterzeit.
GitHub startet solche Aufträge gelegentlich ein paar Minuten später, wenn gerade
viel los ist. Das ist normal.

Der Countdown endet am 25. März, also vor der Zeitumstellung am 28. März. Die
Uhrzeit bleibt deshalb den ganzen Zeitraum über richtig.

## Wenn etwas klemmt

| Meldung im Protokoll | Ursache |
|---|---|
| `SMTPAuthenticationError` | Versand für externe Programme bei web.de nicht freigeschaltet, oder falsches Passwort |
| `InvalidToken` | `POST_KEY` stimmt nicht |
| `KeyError: 'MAIL_TO'` | ein Secret fehlt oder ist falsch geschrieben |
| `Kein Beitrag für …` | für dieses Datum liegt keine Datei in `beitraege/` |

Jeder Lauf steht unter **Actions** im Protokoll. Schlägt ein Lauf fehl,
schickt GitHub automatisch eine Nachricht an die Kontoadresse.

## Einen Beitrag nachschicken

**Actions**, **Run workflow**, Datum eintragen, *Erzwingen* auf `ja`.

## Aufbau der Dateien

```
beitraege/           ein verschlüsselter Beitrag je Tag
docs/                die Webseite, beitraege.json wächst täglich
skripte/versenden.py der tägliche Lauf
skripte/krypto.py    Ver- und Entschlüsselung
skripte/verschluesseln.py   aus inhalt/ neue Beiträge erzeugen
.github/workflows/   der Zeitplan
```

Der Ordner `inhalt/` mit den unverschlüsselten Texten gehört **nicht** ins
Repository. Er bleibt bei mir.
