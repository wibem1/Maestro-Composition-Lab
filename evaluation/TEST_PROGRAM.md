# Maestro Engine Evaluation Program 1.0 — 08.12.2026

## Auftrag und Grenzen
Eigenständige Erprobung von Maestro Score (Arduino Martini) vor jedem Umbau des Composition Lab. Keine Änderungen am App-Code, keine App-Version, keine Veröffentlichung, keine kostenpflichtigen API-Aufrufe. Zentrale Entwicklungsstandards und AGENTS.md lesen. Projektstand und MAESTRO_LINUX.md sind Ausgangspunkt, nicht Ersatz für neue Messungen. Die bisherigen Klavier-/Layoutversuche im Chat gelten als Vorbefunde, bis reproduzierbare Artefakte vorliegen.

## Ablauf für Work
1. Zugriff auf GitHub und ausführbare Linux-x86_64-Umgebung nachweisen. Herstellerarchiv laut MAESTRO_LINUX.md beziehen; Prüfsumme, Version, Abhängigkeiten, Hilfe und tatsächliches API-Schema erfassen. Bei fehlendem Zugriff nur dieses Hindernis melden. Kein öffentliches Einchecken der Hersteller-Binaries.
2. Separaten Branch research/maestro-engine-evaluation von main anlegen bzw. vorhandenen Branch fortsetzen; keine Änderungen an aktiven App-Branches. Tests und Ergebnisse unter evaluation/ halten. Temporäre Laufzeitdaten außerhalb des Repositories; keine lokalen Work-Dokumente auf dem Nutzerrechner.
3. Pro Paket selbst erstellte oder eindeutig freigegebene Fixtures, explizite Sollwerte und kleine reproduzierbare Python-/Lua-Testprogramme erstellen. CLI und dateibasiertes MCP getrennt prüfen; describe_api vor run_script. Keine produktiven Dateien überschreiben. Native Dateien, strukturierte Snapshots, relevante Renderings und knappe Logs sichern, soweit Rechte und Größe es erlauben.
4. Je Paket: Ausgangsstand messen, Operation ausführen, Rücklesen und Vergleich, bei Grafik echtes Rendering mit visueller Sichtprüfung, Fehler lokalisieren. Höchstens zwei gezielte Korrekturversuche; danach Befund dokumentieren und unabhängige Pakete fortsetzen. Keine falschen Erfolgsmeldungen. Bei fehlender Schnittstelle keine erfundenen API-Aufrufe; als nicht zugänglich kennzeichnen.
5. Nach jedem abgeschlossenen Paket Commit/Push und Fortschrittsübersicht in evaluation/STATUS.md aktualisieren. Bei Kontingentgrenze den letzten gesicherten Stand und nächsten konkreten Test festhalten. Keine unnötigen Builds oder Actions. Nutzer nur bei echten Blockern oder notwendiger fachlicher Abnahme einbeziehen.

## Testmatrix (Reihenfolge verbindlich, unabhängige Pakete bei Blocker fortsetzen)
| ID | Paket | Mindestprüfung und Abnahme |
|---|---|---|
| 01 | Engine | Vier bekannte Noten importieren, nativ speichern, neu öffnen; CLI/MCP-Handshake, Lua-API, gezielte Tonhöhenänderung, read_only und Undo, Export und SVG; vollständige Soll-Ist-Prüfung. |
| 02 | Klavier | 32 Takte, zwei Systeme, mehrere Stimmen, Ton-/Taktwechsel, Triolen, Pedal, Dynamik, Bögen; alle Notenwerte und Stimmen gegen Quelle prüfen, jede Seite rendern. |
| 03 | Layout | Ausgewogene Seiten, Systemumbrüche, Instrumentenkürzel, enge Takte, Vorzeichen/Bögen; Geometrie vor/nach erfassen, legitime Überlagerungen von Kollisionen unterscheiden; musikalische Daten unverändert. |
| 04 | Grafik | Eigene Dornröschen-Testillustrationen bzw. rechtlich freigegebene Vorlage; Bildimport, Einbettung/Verankerung, Größe, Position, Titelseite, Textrahmen, Typografie, Farbe, Vektor/Raster soweit unterstützt. Umbruch nach Takteinfügung, erneutes Öffnen und Rendering aller Seiten; Musik vollständig erhalten. Keine externen Bildgenerator-API-Kosten. |
| 05 | Orchester | 16–32 Takte, mindestens 8 Instrumente, B-/F-Transposition, Gruppen, Schlagzeug, Einzelstimmen; klingende/geschriebene Tonhöhen und Stimmenauszug prüfen. |
| 06 | Kontrapunkt | Vierstimmige Fugen-/Kontrapunktfixture, bekannte echte/tonale Antworten, absichtlich eingebaute Parallelquinten; Herstelleranalysen auf Aufrufbarkeit, Ausgabe, Treffer und Fehlalarme prüfen. |
| 07 | Vokal | SATB, deutsche Silben, Melisma, zwei Strophen, Umlaute, Bindestriche; Zuordnungen pro Note und Stimme, Export und Render. Audio nur falls tatsächlich verfügbar; keine Behauptung über Gesangsqualität ohne Hörtest. |
| 08 | Moderne Notation | Verschachtelte N-tolen, Polyrhythmik, Vorschlagsnoten, Vierteltöne, grafische Symbole; mathematische Taktfüllung und visuelle Bedeutung prüfen. |
| 09 | Musikqualität | Referenzfälle mit absichtlichen und unbeabsichtigten Dissonanzen, Tonumfang, Handspannweite, Stimmkreuzung; Befunde mit musikalischem Kontext, keine pauschale Dissonanzbeseitigung. |
| 10 | Austausch | MusicXML/MXL, MIDI, MuseScore/Finale soweit tatsächlich unterstützt und rechtlich verfügbare Fixtures vorliegen; semantische Verluste pro Format dokumentieren, keine Gleichsetzung von MIDI mit Notensatz. |
| 11 | Revision | Gezielte Änderung einer vorhandenen komplexen Partitur, alle übrigen Eigenschaften einschließlich Liedtext, Bögen, Grafik und Layout vergleichen; Undo, Save/Reopen, Schutz vor falschem Ziel. |
| 12 | Last | 100 und 300 Takte mit 8–16 Systemen, Laufzeit und Peak-RSS messen, Lesen/Schreiben/Rendering; begrenzte Prozesszeit (120 s pro Standardoperation, 300 s für Lastfälle), bei Timeout sauber abbrechen. Keine Hochrechnung als Messung. |

## Ergebnisformat
Je Paket: Version/Hash, Fixture und erwartete Werte, exakte Befehle, Exitcodes, objektive Vergleiche, visuelle/musikalische Befunde, Einschränkungen, Belegpfade, Empfehlung. Status PASS / PARTIAL / FAIL / BLOCKED / NOT_RUN; Teilprüfungen einzeln kennzeichnen. Zusätzlich unterscheiden: native Maestro-Funktion, programmatisch steuerbar, KI-gestützt korrigierbar, nur Desktop, nicht nachgewiesen. Visuell nicht geprüfte Seiten ausdrücklich nennen. Keine Freigabe aus bloßem Render-Erfolg ableiten.

## Endergebnis
evaluation/REPORT.md mit Fähigkeitsmatrix, priorisierten Empfehlungen für Composition Lab (Score, Layout, Design, Testsystem), konkreten API-Belegen und Risiken. Keine Implementierung der vorgeschlagenen App-Erweiterungen. Stop nach allen 12 Paketen oder nicht auflösbarem globalen Blocker/Kontingentgrenze, mit gesichertem Zwischenstand. 
