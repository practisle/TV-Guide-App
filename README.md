# TV Favoriten

Werbefreies Fernsehprogramm als Web-App fürs iPhone. Du legst deine Lieblingssender fest und siehst, was gerade läuft, um 20:15 oder an den nächsten Tagen. Eine Suche gibt es auch.

Jede Nacht holt GitHub automatisch die neuen Programmdaten (XMLTV von epgshare01) und veröffentlicht die App kostenlos über GitHub Pages.

## Einrichtung (einmalig, ca. 10 Minuten)

1. **GitHub-Account** anlegen: https://github.com/signup (kostenlos).
2. **Neues Repository** anlegen: https://github.com/new
   - Name z. B. `tv`
   - **Public** auswählen (GitHub Pages ist nur für öffentliche Repos kostenlos)
   - Auf „Create repository“ tippen.
3. **Dateien hochladen:** Im neuen Repo auf „uploading an existing file“ tippen und den **Inhalt** der ZIP-Datei hochladen, also die Ordner `scripts`, `site`, `.github` und diese README.
   - Achtung: Der Ordner `.github` ist versteckt. Am einfachsten geht der Upload am Computer per Drag & Drop. Falls `.github` fehlt, legst du ihn so an: „Add file“ → „Create new file“, als Namen `.github/workflows/update.yml` eingeben und den Inhalt der Datei hineinkopieren.
4. **Pages einschalten:** Repo → **Settings** → **Pages** → unter „Source“ **GitHub Actions** auswählen.
5. **Ersten Lauf starten:** Repo → **Actions** → „Programm aktualisieren“ → **Run workflow**. Nach 1–2 Minuten ist alles fertig.
6. Deine App läuft dann unter `https://DEINNAME.github.io/tv/`.

## Aufs iPhone holen

Öffne die Adresse in **Safari**, tippe auf **Teilen** → **Zum Home-Bildschirm**. Danach startet die App wie eine normale App im Vollbild.

## Bedienung

- **Programm:** Tag und Uhrzeit oben wählen (Jetzt, 20:15 …). Tippst du auf einen Sender, siehst du sein ganzes Tagesprogramm. Tippst du dort auf eine Sendung, klappt die Beschreibung auf.
- **Suche:** sucht in den Sendungstiteln, wahlweise nur bei deinen Sendern.
- **Sender:** Mit ☆/★ wählst du Favoriten aus, mit ↑ änderst du die Reihenfolge. Die Auswahl wird auf dem Gerät gespeichert.

## Anpassen

- **Weitere Länder:** In `.github/workflows/update.yml` bei `EPG_SOURCES` weitere Quellen mit Komma anhängen, z. B. `…_AT1.xml.gz` für Österreich oder `…_CH1.xml.gz` für die Schweiz.
- **Uhrzeit des Updates:** Ändere die `cron`-Zeile (die Zeit ist in UTC angegeben).

## Hinweis

Die Programmdaten kommen aus einer freien Community-Quelle. Es kann Lücken geben, und ein einzelner Sender kann mal fehlen. Wenn ein Lauf fehlschlägt, bleibt die letzte Version online. GitHub schickt dir dann eine E-Mail.
