# Projektstand — 01.12.2026
UNGETESTETER Entwicklungsstand; keine Freigabe. Basis: release/v3.0.1-repair (3.0.1, 17 Commits gegenüber dem gemeinsamen Vorfahren von main). main enthält die zentralen Standards, die für diesen Branch ebenfalls verbindlich sind: https://github.com/wibem1/AI-Development-Standards/blob/main/DEVELOPMENT_STANDARDS.md

## Ziel
Bestehende Kompositions- und Bearbeitungsfunktionen mit Maestro Score von Arduino Martini 1.24.1 und nachfolgenden Versionen zuverlässig betreiben. Keine Neuimplementierung der Engine.

## Erreicht
- Separater Branch dev/maestro-compatibility, bestehende Stimmreparaturen erhalten.
- Eigenständige Diagnose engine/maestro_compatibility.py, Werkzeugversion 0.1.0; App-Version bleibt 3.0.1 des Basisbranches. Für eine spätere neue App-Fassung 3.0.2 vorsehen.
- Diagnose erfasst MCP-Serverinformationen, Werkzeugliste, run_script-Schema, API-Beschreibung (nur Stichwortindikatoren), explizit ausgewählte Partitur, zwei vollständige Read-only-Snapshots und Guard-Stabilität. Keine KI-Anfragen, keine Schreiboperationen.
- Fünf isolierte Regressionstests hinzugefügt; nicht ausgeführt. Historische Testergebnisse in TESTSTAND.txt gelten nicht als neue Testergebnisse.
- Keine native Anwendung, kein realer Maestro-Host, keine CI-Ausführung in dieser Sitzung. Keine Veröffentlichung.

## Nächster einzelner Schritt
Auf Windows oder Mac die fünf Tests ausführen: python -m unittest discover -s engine -p test_maestro_compatibility.py
Anschließend auf derselben Plattform mit geöffneter entbehrlicher Testpartitur und aktivierter MCP-App-Anbindung:
python engine/maestro_compatibility.py
Dann explizit eine der ausgegebenen IDs wählen:
python engine/maestro_compatibility.py --score-id ID
Optional --maestro PFAD zum maestro-script angeben. ServerInfo.version ist nicht zwingend die Desktop-App-Version; diese separat in Maestro prüfen. Ausgabe vor Weitergabe auf private Titel/Pfade prüfen. Bei Fehler stoppen, keine Retry-Schleife. Status read_only_passed beweist keine Schreibkompatibilität.

## Danach, nicht Teil des aktuellen Pakets
1. Kontrollierter Schreib-/Rücklesetest an einer ausschließlich dafür angelegten Testpartitur: exakt eine Note ändern, alle übrigen musikalischen Daten und Struktur prüfen, Änderung zurücksetzen; keine automatische Anwendung auf produktive Partituren. Bestehende feste Lua-Schreiber verwenden, keine Modellskripte.
2. Nach bestandener realer Prüfung und Regressionstests Branch-Integration mit main koordinieren; App-Version 3.0.2 vergeben und erst dann freigeben. Vorher alte Reparaturbranch-Prüfungen und native Buildnachweise klären.
3. 3.1.x: musikalische Analyseskripte auf tatsächlich dokumentierte Aufrufbarkeit und strukturierte Ergebnisse prüfen, erst dann integrieren.
4. 3.2.x: begrenzter Analyse-/Revisionszyklus mit expliziter Benutzerfreigabe kostenpflichtiger Aufrufe.
5. 3.3.x: Layout und visuelle Kontrolle; 3.4.x: Wiedergabe/Gesang nur nach Schnittstellennachweis.
Offizielle Referenz: https://www.maestroscore.app/manual/scripts/ ; API-Stichworte sind keine Funktionsnachweise.
