# 4.0.0 — 08. Dezember 2026 · Score Intelligence

- Native Prüfung und musikalisch begrenzte Revision mit Vorschau, Quellschutz und Nachprüfung.
- Originale Herstelleranalysen bei verfügbarer geprüfter Skriptfassung.
- Native verschachtelte N-tolen, mit Herstellerengine geprüft.
- Gemeinsamer Funktionsstand für Windows und Mac. Einzelheiten im Projektstand.

# 3.0.8 — 03. Dezember 2026 · CI-geprüfter Prüfkandidat

- Windows-Paketierung stellt WebView2 Core, WinForms und den x64 Loader ausdrücklich bereit und prüft deren Vorhandensein.
- Neuer Windows-UI-Selbsttest initialisiert das Hauptfenster und prüft Menü, WebView2-Control und Statuszeile.
- Windows-Host, Dienst, UI und Pakete auf 3.0.8 vereinheitlicht.
- Vollständige GitHub Actions einschließlich Windows-Paketbau und WinForms-Fensterinitialisierung bestanden (Lauf 47113328079). Start auf dem Nutzerrechner und Maestro-Integration noch offen; Prüfpaket, keine endgültige Freigabe.

# 3.0.7 — 02. Dezember 2026 · gesperrt

- Liedtextkomposition nach deutscher Sprachmelodie und vollständiger Textverteilung nachgeschärft; untextierte Gesangsnoten in Takten nach dem Liedtext werden zurückgewiesen.
- Nutzerprotokoll belegte im Windows-Paket eine fehlende `Microsoft.Web.WebView2.WinForms`-Assembly oder Abhängigkeit.
- Vorherige CI prüfte nicht das sichtbare Hauptfenster. Version 3.0.7 ist nicht freigabefähig.

# 3.0.6 — 02. Dezember 2026 · Prüfkandidat

- Ursache aus dem Nutzer-Arbeitsstand eingegrenzt: In beiden Strophen wiederholte die KI Liedzeilen in der Textunterlegung. Die Originaltext-Prüfung wies den Entwurf deshalb zurück.
- Neue Reparatur korrigiert nur die Silbenzuordnung und validiert den vollständigen Liedtext erneut; Noten und Begleitung bleiben erhalten.
- Fehlerhafte, gespeicherte Entwürfe bleiben nach dem Import für diese Reparatur verfügbar.
- 128 Engine-Tests, 14 Selbsttests, 11 Mac-Hosttests, native Windows-Desktoptests, UI-Simulationen und Windows-/Mac-Paketbau in CI erfolgreich (Lauf 46970995245). Maestro-Integration und Hörprüfung offen. Keine Freigabe.

# 3.0.5 — 02. Dezember 2026 · Prüfkandidat

- Windows-Fensteraufbau reserviert getrennte Layoutzeilen für Menü, WebView2 und Start-/Fehlerstatus.
- WebView2-Navigationsfehler werden sichtbar im Fenster gemeldet.
- Ursache des leeren 3.0.4-Fensters auf dem Zielrechner noch nicht unabhängig bestätigt.
- CI und Paketbau erfolgreich; echter Windows-/Maestro-Praxistest offen. Keine Freigabe.

# 3.0.5 — 02. Dezember 2026 · Prüfkandidat

- Liedtextanalyse in beiden Oberflächen verständlich beschriftet; Legende erläutert Silbentrennung und vermutete Betonung.
- Analyseprompt fordert kurze, klare Sprache und markiert musikalische Vorschläge ausdrücklich als unverbindlich.
- Atemstellen folgen Satzbau und Zeichensetzung; ein Zeilenumbruch ist für sich genommen keine Pause und kein Atemverbot.
- Versionsnummern von Oberfläche, Mac-App, Windows-App, Test und Paketierung auf 3.0.5 gesetzt.
- Die Bestätigung für Textlinien prüft jetzt systemweite Angaben sowie Textlinien aller Takte und Systeme; sie war zuvor auf den ersten Takt beschränkt.
- Liedtextvertonung pausiert nach Analyse; der mehrteilige Dialog klärt Wünsche und Rückfragen vor dem Komponieren.
- Bewegte Melodie über mehrere Silben und Takte wird von Melisma und Tonartwechsel unterschieden; konkrete Wortspannen werden im Partiturentwurf geprüft.
- Änderungen am Liedtext erzwingen eine erneute Analyse; eine offene KI-Rückfrage sperrt die Freigabe. Erst ausdrückliches Bestätigen startet die Komposition.
- Automatisierte Prüfungen und echter Maestro-Hosttest noch offen; keine Freigabe.

# 3.0.0 — 20. Oktober 2026

Prüfung des zusammengeführten Quellpakets; gemeinsame Engine und getrennte Oberflächen beibehalten.

- Windows zeigt nun ebenfalls Warnungen zur lokalen KI-Antwortkorrektur.
- Versionsangaben in Oberflächen, Windows-Assembly, Hosttests und Paketprüfer vereinheitlicht.
- UI-Tests verwenden beide tatsächlich ausgelieferten HTML-Dateien.
- Mac-Hosttestpfade nach Zusammenführung korrigiert.
- Mac-Build verwendet das vorhandene Icon und vollständige Begleitdokumente; fertige App bleibt für native Selbsttests verfügbar.
- Windows-Paketierung mit eigener Python-Laufzeit ergänzt.
- Actions für Kernprüfung und native Pakete auf Windows, Mac Intel und Apple Silicon.
- Referenzpaket separat und unverändert erhalten.

Freigabegrenzen und aktuelle Testergebnisse: TESTSTAND.txt und GitHub Actions.
