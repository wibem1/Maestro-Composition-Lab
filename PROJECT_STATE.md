# Entwicklung 4.0.0 · Score Intelligence

Arbeitszweig: dev/score-intelligence-4.0.0. Ausgangspunkt: 3.0.8, Commit cdbb3fc. [Entwicklungsauftrag](DEVELOPMENT_4.0.0.md).

Lokale Qualitätsprüfung für Entwürfe und native Bestandsaufnahmen. Der Workflow protokolliert eindeutige Korrekturen von Klavier-Registerausreißern, extremen Zweitongriffen, einer klar begrenzten rhythmischen Entwurfslücke und vorbereiteten SATB-Konstellationen. In bestehenden Partituren gelten Auswahl, Quellprüfung, atomare Anwendung, vollständiger Vergleich der Noteneinträge und erneute Prüfung. Kontextabhängige Stellen verbleiben als Befunde.

Die Linux-Originalengine bestätigte native Erstellung, verschachtelte N-tolen mit korrekten Einsatz-Ticks, Liedtext, Save/Reopen und Undo. Sie führte die drei verifizierten Herstelleranalysen schreibgeschützt aus und bestätigte die Ablehnung einer veralteten Korrektur. 133 Engine-Tests, 14 Dienst-Selbsttests, 11 Mac-Hosttests unter Linux und beide UI-Regressionsläufe wurden geprüft. CI [48141425746](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/48141425746) bestand für den vorherigen Quellcommit auf Windows, macOS Apple Silicon und macOS Intel. Die Desktop-Verbindung zu einer laufenden Original-Maestro-App und Audio sind offen.

## Installationspakete des Quellstands e2123eb

Die Engine- und UI-Prüfungen sowie die nativen Pakettests für Windows x64 und Mac Intel aus [GitHub Actions 48142328056](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/48142328056) sind erfolgreich. SHA-256 unten bezeichnet das jeweilige GitHub-Artefaktarchiv. Das enthaltene ZIP bietet eine eigene SHA256SUMS-Datei.

- [Maestro-Composition-Lab-4.0.0-Windows](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/48142328056/artifacts/16208260361) · sha256:9e98e095741f0baeb87983dce08008900c1e119159fc7c98813571dbbff92f94
- [Maestro-Composition-Lab-4.0.0-Mac-Intel](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/48142328056/artifacts/16205936963) · sha256:0a308c88d864cd75401ec16bd962d3bf19ddd5ef5b3d772538608ddb28c5b670

Apple Silicon wartet in [Lauf 48142328056](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/48142328056) auf macOS 15 ARM. Ein separater, auf denselben Quellcommit festgelegter [Ersatzlauf 48143603491](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/48143603491) prüft den Paketbau auf macOS 26 ARM. Der verbleibende Praxistest ist die Verbindung des installierten Pakets mit einer laufenden Original-Maestro-Desktop-Sitzung einschließlich Speichern und Liedtext-Hörprüfung.


---

# Projektstand vom 03.12.2026 · Maestro Composition Lab 3.0.8

**Arbeitszweig:** `fix/lyrics-alignment-repair-3.0.6`. **Status:** CI und Paketbau bestanden; Zielrechner-Test offen, keine endgültige Freigabe.

## Nutzerbefund und Ursache

Der Windows-Startfehler aus 3.0.7 wurde durch das Nutzerprotokoll identifiziert: Beim Erzeugen des Hauptfensters fehlte `Microsoft.Web.WebView2.WinForms, Version=1.0.4191.47` oder eine dazugehörige Assembly. Das Paket enthielt nicht alle benötigten WebView2-Dateien.

Der CI-Test war unzureichend: Er startete den Backend-Dienst, IPC/Import und den Host-`--self-test`, instanziierte aber nicht `MainWindow`. Deshalb blieb der fehlende Windows-UI-Verweis unentdeckt. Zusätzlich waren Host und Dienst noch auf Version 3.0.6, obwohl Paket und Oberfläche 3.0.7 hießen.

## Änderung 3.0.8

Die Windows-Paketierung kopiert jetzt WebView2 Core, WinForms und den x64 Loader ausdrücklich aus dem wiederhergestellten NuGet-Paket und prüft, dass alle Dateien im Paket liegen. Ein neuer `--ui-self-test` initialisiert das echte WinForms-Hauptfenster und prüft Menü, WebView2-Control und Statuszeile; der Build führt ihn vor dem Backendtest aus. Versionsangaben werden auf 3.0.8 vereinheitlicht. Die Liedtextverbesserungen aus 3.0.7 bleiben enthalten.

## Prüfung und offene Schritte

GitHub Actions [47113328079](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/47113328079) bestanden. Der Windows-Paketbau enthält die WebView2-Abhängigkeiten; der UI-Selbsttest initialisiert das WinForms-Hauptfenster erfolgreich. Als nächstes muss der Nutzer das Prüfpaket auf dem Zielrechner starten und die sichtbare Oberfläche sowie die Maestro-Integration bestätigen. Kein endgültiges Release vor diesem Integrationstest.

---

---

# Historischer Projektstand vom 02.12.2026 · Maestro Composition Lab 3.0.2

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
