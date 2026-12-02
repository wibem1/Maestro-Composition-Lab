# Projektstand vom 02.12.2026 · Maestro Composition Lab 3.0.5

**Arbeitszweig:** `fix/windows-blank-start-3.0.5`, auf Basis des 3.0.4-Prüfstands. **Draft-PR #3:** https://github.com/wibem1/Maestro-Composition-Lab/pull/3. Der ältere 3.0.4-Entwurf #2 ist geschlossen.

## Aktueller Befund

Der Nutzer meldete am 02.12.2026 beim Start des Windows-Prüfpakets 3.0.4 ein vollständig leeres Fenster. Im Screenshot sind weder Menü noch Lade-/Fehleranzeige zu sehen. Der Fehler ist auf dem Zielrechner noch nicht unabhängig reproduziert; der reale Start bleibt deshalb der Nutzerbefund.

Die Windows-Oberfläche legte zuvor WebView2, Ladeanzeige und Menü als überlappende Dock-Fill-Steuerelemente direkt in dasselbe Formular. Das ist eine plausible Ursache dafür, dass ein fehlgeschlagener WebView2-Start nur als leeres Fenster erscheint. 3.0.5 ordnet Menü, WebView und sichtbare Status-/Fehlerzeile in getrennte Tabellenlayout-Zeilen. Navigationsfehler werden mit WebView2-Fehlerstatus in der Statuszeile gezeigt. Das ist eine gezielte Korrektur der Fensterstruktur; die Ursache auf dem Benutzerrechner ist damit noch nicht bestätigt.

## Stand 3.0.5

Die bereits in 3.0.4 enthaltene Liedtextanalyse, der pausierende KI-Dialog, die erneute Analyse nach Textänderungen, die Bestätigung vor dem Komponieren und die Prüfung konkreter Wortspannen bleiben enthalten. Die neue Kandidatenfassung erhält eine eigene Versionsnummer. Paketbau, CI und erneuter Starttest in der echten Maestro-Umgebung stehen noch aus. Keine Freigabe.

## Nächster Schritt

3.0.5 über CI bauen und die Windows-Desktoptests ausführen. Anschließend das Paket auf dem Zielrechner starten. Menü und Statuszeile müssen sichtbar sein; bei einem Fehler muss die Statuszeile den Start-/Navigationsfehler anzeigen. Danach die Liedtextanalyse, den Dialog, die ausdrückliche Bestätigung und „Gloria“ über genau drei Takte in Maestro testen.

---
## Historischer Projektstand vom 02.12.2026 · Maestro Composition Lab 3.0.2

**Entwicklungszweig `dev/maestro-compatibility`.** Unter „Neu komponieren“ wird ein deutscher Liedtext als zusätzliche einstimmige Gesangspartie mit bis zu sechs Strophen vertont. Die vorhandene Besetzung begleitet. Beide Oberflächen, KI-Auftrag, Import, Rhythmusreparatur und Lua-Schreiber verwenden die erweiterte Zuordnung. Der Schreiber kontrolliert die übertragenen Texte, Strophennummern und Bindestriche am erzeugten Eintrag.

Das Eintragsformat wurde anhand der Herstellerdateien [Greensleeves](https://maestroscore.app/esempi/greensleeves.maestro), [Amazing Grace](https://maestroscore.app/esempi/amazing-grace.maestro) und [Fra Martino](https://maestroscore.app/esempi/fra-martino.maestro) überprüft. Drei neue Regressionstests bestanden in Python mit Lua 5.4 und simuliertem Maestro-Modell, einschließlich vollständiger Zuordnung über Taktgrenzen, zweiter Strophe, Umlauten, Begleitung, Import und Fehlerfällen. Die KI-Antwort im Test ist fest vorgegeben.

[GitHub Actions für Quellcommit 865e558](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/46837789590) hat die vollständige Engine-Testsuite, den Selbsttest, die Mac-Hosttests unter Linux und beide UI-Ablaufsimulationen erfolgreich abgeschlossen.

**Nächster Schritt:** Einen kurzen Zweistropher in Maestro auf dem Mac oder unter Windows einsetzen, als Maestro-Datei erneut öffnen und mit einer deutschen Gesangsstimme anhören. Der reale Host war hier nicht verfügbar. Wortbetonung, Aussprache und Audio sind offen. Keine Freigabe.

---

## Historischer Projektstand 3.0.1 und Kompatibilitätsprüfbericht vom 01.12.2026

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

## Testpartitur vorbereitet am 02.12.2026

[maestro-compatibility.musicxml](engine/fixtures/maestro-compatibility.musicxml) ist eine eigens angelegte Importvorlage in C-Dur mit zwei Systemen (Flöte und Violoncello), zwei 4/4-Takten, sieben Noten und einer Pause. Die Datei wurde mit Python als XML eingelesen und gegen die Sollwerte einschließlich Tonhöhen, Reihenfolge und Taktdauern geprüft. Der Import in Maestro und alle realen Hosttests stehen aus.

| System | Takt 1 | Takt 2 |
| --- | --- | --- |
| Flöte | C4 Viertel, E4 Viertel, G4 Halbe | F4 Halbe, halbe Pause |
| Violoncello | C3 Ganze | F3 Halbe, C3 Halbe |

Für den Realtest die Vorlage in Maestro öffnen und als separate, entbehrliche Maestro-Partitur speichern. Für die gezielte Änderung die zweite Note der Flöte in Takt 1 von E4 (MIDI 64) nach F4 (MIDI 65) setzen und anschließend auf E4 zurücksetzen. Nach beiden Schritten den vollständigen Partiturstand gegen den erwarteten Stand vergleichen. Für die Analysebeispiele sind bei Bedarf weitere separate Partituren mit passendem musikalischem Material anzulegen.
