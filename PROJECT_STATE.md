# Projektstand vom 02.12.2026 · Maestro Composition Lab 3.0.6\n\n**Arbeitszweig:** `fix/lyrics-alignment-repair-3.0.6`. **Status:** Implementierung gesichert, automatisierte Prüfungen und Paketbau ausstehend; keine Freigabe.\n\n## Nutzerbefund und konkrete Ursache\n\nDer Diagnosebericht 3.0.5 erkannte die geöffnete Maestro-Zielpartitur mit drei Systemen und null Noten. Das passt zur leeren Zielpartitur und ist kein Fehler. Der exportierte Arbeitsstand zur Aufgabe „Komponiere ein Klavierstück mit Gesang“ enthielt den Validierungsfehler „Die zugeordneten Silben ergeben nicht den vollständigen Originaltext von Strophe 1.“ Die KI hatte die letzten zwei Liedzeilen in beiden Strophen erneut unterlegt. Die Noten und Begleitung waren vorhanden; die Textprüfung verhinderte die Einfügung. Die Reparaturfunktion behandelte zuvor nur rhythmische Stimmenfehler und gab bei diesem Textfehler eine allgemeine Meldung aus. Der Originalentwurf blieb erhalten.\n\n## Änderung 3.0.6\n\nDer Reparaturpfad kann die Silbenzuordnung jetzt separat korrigieren, ohne Noten oder Begleitung zu ändern. Danach werden Originaltext, Prosodie und gewünschte Wortspannen erneut geprüft. Beim Import eines fehlerhaften Arbeitsstands bleibt dessen genauer Validierungsfehler erhalten, damit die Reparatur weiter verfügbar ist. Ein zusätzlicher Prompt-Hinweis soll unbeabsichtigte Zeilenwiederholungen vermeiden.\n\n## Prüfung und offener Schritt\n\nRegressionstests für Textkorrektur, Notenerhalt und den Import fehlerhafter Entwürfe sind hinzugefügt. Die ersten CI-Läufe #53 und #58 deckten Testannahmen auf; die Importbehandlung ist jetzt auf Liedtextfehler begrenzt, und die betroffenen Tests wurden angepasst. GitHub Actions Lauf [46970995245](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/46970995245) ist für getesteten Quellstand `dbb5b19` erfolgreich: 128 Engine-Tests, 14 Selbsttests, 11 Mac-Hosttests, Windows-Desktoptests, UI-Simulationen und Paketbau für Windows, Intel-Mac und Apple Silicon. Windows-Prüfpaket SHA-256 `1ce0482ce816c201c93f0764924efd12b8888d475bc76ab4c6ee01d79a2dd68e`. Ein realer Maestro-Reparatur-, Schreib- und Hörtest steht noch aus. Die Reparatur erfordert bei Betätigung einen weiteren bewussten KI-Aufruf. Die konkrete Wort- und Silbenverteilung muss im zurückgegebenen Entwurf geprüft werden. Keine Veröffentlichung vor erfolgreichen CI-Läufen und dem Maestro-Integrationstest.\n\n---\n\n# Projektstand vom 02.12.2026 · Maestro Composition Lab 3.0.5

**Arbeitszweig:** `fix/windows-blank-start-3.0.5`. **Draft-PR #3:** https://github.com/wibem1/Maestro-Composition-Lab/pull/3. Der ältere 3.0.4-Entwurf #2 ist geschlossen.

## Nutzerbefund und Änderung

Der Nutzer meldete beim Start des Windows-Prüfpakets 3.0.4 ein vollständig leeres Fenster ohne Menü oder Ladeanzeige. Ein Screenshot belegt das Erscheinungsbild; auf dem Zielrechner liegt noch kein unabhängiger Diagnosebericht vor.

In 3.0.5 erhalten Menü, WebView2 und Status-/Fehleranzeige getrennte Tabellenlayout-Zeilen. Navigationsfehler zeigen nun den WebView2-Fehlerstatus in der sichtbaren Zeile. Die frühere Überlappung von Dock-Fill-Steuerelementen ist eine plausible Ursache, aber die konkrete Ursache des Nutzerfehlers ist noch nicht bestätigt.

## Prüfung und offener Schritt

GitHub Actions Lauf [46931446831](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/46931446831) für Programmcommit `8ec9125` ist erfolgreich: 125 Engine-Tests, 14 Selbsttests, 11 Mac-Hosttests, Windows- und Mac-UI-Simulationen, native Windows-Desktoptests und Paketbau/Bundleprüfung für Windows, Intel-Mac und Apple Silicon. Das Windows-Artefakt `Maestro-Composition-Lab-3.0.5-Windows` wurde erstellt (SHA-256 `a1df9a632af58727adb121e9dc1fe94efacdbb5153955ee970c3a395d385b66e`). Die Paketprüfung ist kein sichtbarer GUI-Starttest.

**Noch nötig:** Das Windows-Artefakt auf dem betroffenen Rechner starten. Menü und Oberfläche müssen sichtbar sein; falls nicht, den Text der Statuszeile und `%LOCALAPPDATA%\Maestro-Composition-Lab\Letzter-Startfehler.txt` sichern. Danach in Maestro Analyse, Dialog, ausdrückliche Bestätigung, „Gloria“ über genau drei Takte, Einfügung und Hörtest prüfen. Keine Veröffentlichung vor dem echten Windows-/Maestro-Integrationstest.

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
