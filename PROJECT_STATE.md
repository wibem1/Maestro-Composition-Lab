# Projektstand und Kompatibilitätsprüfbericht vom 01.12.2026

**Regressionstests bestanden. Reale Maestro-Kompatibilität offen, keine Freigabe.**

## Ziel und geprüfter Stand

Maestro Composition Lab soll mit Maestro Score von Arduino Martini ab 1.24.1 zusammenarbeiten. Geprüft wurde der mit GitHub abgeglichene Quellcommit `fab416bc4c937c5d32bc5b31a00688e70b86d2c8` auf `dev/maestro-compatibility`. Die Lab-Version ist 3.0.1, die Diagnoseversion 0.1.0. Die projektspezifische [AGENTS.md auf main](https://github.com/wibem1/Maestro-Composition-Lab/blob/main/AGENTS.md) und die [zentralen Standards](https://github.com/wibem1/AI-Development-Standards/blob/main/DEVELOPMENT_STANDARDS.md) gelten auch für diesen Branch.

## Ausgeführte Prüfungen

Linux x86_64 in Codex Cloud mit Python 3.12.14, Node 24.22.1 und Lua 5.4. Alle folgenden Regressionsbefehle endeten mit Status 0.

| Befehl | Ergebnis |
| --- | --- |
| `python -m unittest discover -s engine -p 'test_*.py' -v` | 120 bestanden, darunter alle 5 Kompatibilitätstests und Lua-Tests gegen simulierte Partiturmodelle |
| `python engine/selftest.py` | 14 bestanden, einschließlich MCP-Protokolltests mit Testserver |
| `python -m unittest discover -s macos/mac_tests -v` | 11 bestanden unter Linux |
| `node engine/ui_selftest.js windows` und `node engine/ui_selftest.js mac` | Beide bestanden |

Die Mac-Host- und UI-Tests ersetzen keine nativen Prüfungen auf macOS oder Windows. Es wurden keine Pakete gebaut und keine kostenpflichtigen KI-Aufrufe ausgeführt.

## Realtest und Blocker

`python engine/maestro_compatibility.py` endete mit Status 2. Der Bericht lieferte `status: error`, `checks: {}`, `write_test: not_run` und die Meldung **maestro-script nicht gefunden**. In der ausgewählten Linux-Cloud waren bei der Prüfung der Installationsorte, Prozesse und des Suchpfads weder eine Maestro-Desktop-Installation noch die CLI auffindbar. Die tatsächlich installierte Version auf dem Zielrechner bleibt offen. Der Diagnoseabbruch erfolgte vor dem MCP-Handshake.

Damit blieben Anlage und vollständiges Auslesen einer separaten Testpartitur, die gezielte Lua-Notenänderung mit anschließendem Vergleich sowie das Rücksetzen mit erneutem Vergleich offen. Es gab keine Partiturzugriffe oder Schreiboperationen und keinen Befund zu einer Inkompatibilität der Engine. Dieser Prüfstand enthält nur eine Dokumentationsänderung. Version 3.0.2 wurde weder vergeben noch veröffentlicht.

## Analyse und Layout laut Hersteller

Das [Maestro-Handbuch](https://www.maestroscore.app/manual/scripts/) dokumentiert Lua-Beispielskripte zur Stimmführung, zum Spezieskontrapunkt, zur Fugenanalyse und zum Layout. `score:layout()` liefert laut Handbuch einen lesenden Snapshot mit Seiten, Systemen, Takten und Eintragsgeometrie. Die App-Anbindung über `maestro-script mcp --app` läuft laut Handbuch lokal im selben Benutzerkonto und setzt die Freigabe für Assistentenzugriff voraus. Die konkrete Aufrufbarkeit, die Ausgabeformate und die Seiteneffekte dieser Funktionen über Lua und MCP sind auf der installierten Version noch zu prüfen. Einige Analysebeispiele färben Noten laut Handbuch und gehören daher ausschließlich auf die Testpartitur.

## Nächster Schritt

Auf dem macOS- oder Windows-Zielrechner die tatsächliche Desktop-App-Version erfassen. Dort eine entbehrliche Testpartitur mit vorab bekannten Noten, Takt- und Systemzahlen anlegen und die Diagnose lokal mit aktivierter MCP-App-Anbindung ausführen. Erst die Partitur-ID mit `python engine/maestro_compatibility.py` ermitteln, dann explizit mit `--score-id ID` auswählen. Bei benutzerdefiniertem CLI-Pfad `--maestro PFAD` angeben. Ein erfolgreicher Lesetest soll die erwarteten Inhalte und zwei stabile Snapshots bestätigen. Anschließend den vorhandenen Lua-Schreiber für eine einzelne Tonhöhenänderung verwenden, den vollständigen Partiturstand auf genau diese Änderung vergleichen und nach dem Rücksetzen erneut gegen den Ausgangsstand prüfen. Für Analyse und Layout die lokal mitgelieferten Beispiele und API-Definitionen heranziehen und die tatsächlichen Rückgaben über Lua und MCP erfassen.
