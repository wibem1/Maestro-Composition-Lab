# Maestro Linux – Engine-Zugriff (08.12.2026)

## Bezugsquelle und Identität
Arduino Martini, Maestro Score, Linux x86_64 Preview des Kommandozeilenwerkzeugs. Laut mitgelieferter README aus denselben Quellen wie Maestro 1.30 für Mac/Windows gebaut. 
- Originalarchiv: https://maestroscore.app/files/maestro-script-linux/maestro-script-linux-x86_64.tar.gz
- SHA-256 des am 08.12.2026 hochgeladenen Archivs: bbf32d679c4c99abe713ee9d49c94d8c64c6cc02bbc33c94c7ce047b1c4c9209
- Dokumentation: https://maestroscore.app/manual/scripts/
- Archiv enthält Programm, Partitura_Engraving.bundle und Localization. Zusammen belassen. glibc >= 2.35, libcurl und libxml2 erforderlich. Kein Binary oder Font-Redistributionsrecht für das Gesamtpaket nachgewiesen; daher Originaldownload referenzieren statt Paket in das öffentliche Repository einzubetten.

## Wiederherstellung
In einer Linux-x86_64-Umgebung Archiv vom Hersteller beziehen (bei fehlendem Netzwerk durch Benutzerupload), SHA-256 prüfen, bei Abweichung neue Fassung gesondert untersuchen. In temporäres Verzeichnis entpacken; keine dauerhaft verfügbare Chat-Sandbox voraussetzen. Programm per absolutem Pfad aufrufen. 
```sh
sha256sum maestro-script-linux-x86_64.tar.gz
tar -xzf maestro-script-linux-x86_64.tar.gz
cd maestro-script-linux-x86_64
./maestro-script version
./maestro-script --help
./maestro-script api --lua
```
MCP über stdin/stdout: ./maestro-script mcp --root /pfad/zum/testordner
Keine Option --allow-overwrite für Tests verwenden. describe_api vor run_script aufrufen. Kein --app unter Linux.

## Nachgewiesene Ergebnisse
Chat-Sandbox Linux x86_64, Debian glibc 2.41. Erneute tatsächliche Ausführung am 08.12.2026:
- version: maestro-script, API 1, Lua 5.4.
- Native Testdatei aus vorherigem MusicXML-Import geöffnet, Lua: assert(score.measureCount==1); local n=0; for e in score:entries() do n=n+1; print(e.notes[1].name) end; assert(n==4); print("PASS")
- Ausgabe C4, D4, E4, G4, PASS; Exit 0, no changes.
- MCP initialize erfolgreich: serverInfo name maestro-script, version 1 (API, keine Desktop-Versionsnummer), protocolVersion 2024-11-05.
- tools/list meldet genau acht Werkzeuge: describe_api, list_files, open_score, run_script, render_page, save_score, undo, close_score.
- --help bestätigt Exportformate maestro, musicxml, mxl, musx, midi.
- Vorheriger Chat-Test berichtete MusicXML-Import, nativen Export, API-Abfrage und Layoutberechnung als erfolgreich. Die native Datei lag bei erneuter Prüfung tatsächlich vor. Nicht alle früheren Einzeltests wurden hier erneut ausgeführt.

## Reproduzierbare Minimalprobe
Eine MusicXML-Partitur mit einem 4/4-Takt und vier Vierteln C4 D4 E4 G4 verwenden. Mit getrenntem Ausgabeordner:
```sh
./maestro-script eval 'assert(score.measureCount==1)' test.musicxml -o out/
./maestro-script eval 'local expected={"C4","D4","E4","G4"}; local n=0; for e in score:entries() do n=n+1; assert(e.notes[1].name==expected[n]) end; assert(n==4); print("PASS")' out/test.maestro
```
Die genaue Befehlsfolge ist als Reproduktionsanweisung gedacht; erneuter Durchlauf aus frischem Archiv offen.

## Konsequenzen und Grenzen
Echte dateibasierte Engine-Tests im normalen Chat sind nun möglich. Vorhandene Desktop-MCP-Anbindung nutzt --app und list_open_scores; diese nicht ungeprüft auf Linux übertragen. Linux bietet Dateimodus mit open_score und render_page als SVG laut README. Schreib-/Rücklese-/Undo-Test, SVG-Rendering und visueller Vergleich noch nachzuweisen. Keine Aussage über Desktop-Fenster, WebView2, Gesangswiedergabe oder vollständige Produktfreigabe. 
Nächster Schritt: separate Klavier-Testpartitur importieren, gezielte Tonhöhenänderung mit vollständigem Vorher/Nachher-Vergleich, Undo und SVG-Rendering prüfen. Danach erst über Integration in Composition Lab entscheiden. Bestehenden aktiven Branch und App-Version unverändert lassen.
