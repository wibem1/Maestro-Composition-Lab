# 3.0.7 — 02. Dezember 2026 · Prüfkandidat

- Die Kompositionsanweisung richtet die Gesangslinie an deutscher Wort- und Satzbetonung aus, verlangt vollständige Textverteilung und beendet die Gesangslinie mit dem Text.
- Neue, untextierte Gesangsnoten in Takten nach dem Liedtext werden zurückgewiesen; gebundene Ausklänge bleiben möglich.
- Regressionstests für überlange Gesangsnachläufe und gebundene Ausklänge ergänzt.
- GitHub Actions Lauf #82 erfolgreich: 130 Engine-Tests, 14 Selbsttests, 11 Mac-Hosttests sowie Windows- und Mac-Paketprüfungen. Echter Maestro-Hörtest offen; keine Freigabe.

# 3.0.6 — 02. Dezember 2026 · Prüfkandidat\n\n- Ursache aus dem Nutzer-Arbeitsstand eingegrenzt: In beiden Strophen wiederholte die KI Liedzeilen in der Textunterlegung. Die Originaltext-Prüfung wies den Entwurf deshalb zurück.\n- Neue Reparatur korrigiert nur die Silbenzuordnung und validiert den vollständigen Liedtext erneut; Noten und Begleitung bleiben erhalten.\n- Fehlerhafte, gespeicherte Entwürfe bleiben nach dem Import für diese Reparatur verfügbar.\n- 128 Engine-Tests, 14 Selbsttests, 11 Mac-Hosttests, native Windows-Desktoptests, UI-Simulationen und Windows-/Mac-Paketbau in CI erfolgreich (Lauf 46970995245). Maestro-Integration und Hörprüfung offen. Keine Freigabe.\n\n# 3.0.5 — 02. Dezember 2026 · Prüfkandidat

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
