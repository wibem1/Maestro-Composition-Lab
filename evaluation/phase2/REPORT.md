# Maestro Engine Evaluation – Phase II

**8. Dezember 2026 · Originale Linux-Preview von Arduino Martini · API 1 · Lua 5.4**

**Entscheidung für Composition Lab.** Native Lua-Erstellung und kontrollierte Revision sind die beste Grundlage für Score Intelligence. Die Engine setzt verschachtelte N-tolen und kann PNG/JPEG mitsamt Bildankern speichern. Layout und Design sind als eigenständige Arbeitsstufen realistisch. Sie brauchen eigene Abstandsregeln, visuelle Abnahme und formatbezogene Regressionstests.

[Phase I](../REPORT.md) · [Prüfprogramme](.) · [Messdaten](results/) · [Partituren und Originalrender](evidence/) · [Gesamtschau der drei Editionen](visual/editionen.png)

## Fähigkeitsmatrix

| Paket / Fähigkeit | Status | Nachweis | Grenze |
| --- | --- | --- | --- |
| [13 · Native Bilder](results/13.json) | **Teilweise** | PNG/JPEG über Lua erzeugt und platziert. Seite, Takt, Systemanfang sowie Speichern, Rücklesen und Umbruch. | SVG gespeichert, aber im Linux-SVG unsichtbar. Bildobjekte erzeugten keinen Umfluss. |
| Bildbearbeitung und Platzbedarf | **Belegt** | Größe und x-Position per Lua geändert. Expliziter oberer Seitenrand reserviert Platz. | Das ist eine Seitenregel. Lokale Kollisionsfreiheit und Freiräume zwischen Akkoladen bleiben Aufgaben der Layoutstufe. |
| [14 · Partiturgestaltung](results/14.json) | **Teilweise** | Drei originale 16-taktige Klavierstudien mit eigenem Deckblatt, Farbgestaltung und jeweils drei echten Renderseiten. Native Textgröße, Schrift, Breite, Fettdruck, Kursiv und Systembezug. | Deckblatt ist eine eingebettete PNG-Komposition mit editierbarer SVG-Quelle. Zwei native Farbversuche für bearbeitbaren Text scheiterten. |
| [15 · Layoutoptimierung](results/15.json) | **Teilweise** | Vier begrenzte Kandidaten auf zwei realen Seiten, drei angenommen. Bildüberdeckung entfernt und Seitenbalance verbessert. Unveränderte Einträge und Takte. | Heuristik für Hüllrechtecke und Bogenkurven. Allgemeine Kollisionsfreiheit ist offen. |
| [16 · Herstelleranalysen](results/16.json) | **Teilweise** | Die drei ausgelieferten Skripte wurden unverändert mit Herstellerengine ausgeführt. Außenstimmenquinte, Leitton, Dissonanz und Fugenvarianten wie erwartet unterschieden. | Gezielte kleine Stichprobe. Stilübergreifende Trefferquote offen. |
| [17 · Native Komposition](results/17.json) | **Belegt im Testumfang** | Mit MusicXML, Lua und nativem JSON 62 identische Tonereignisse über drei Stimmen, eine Quintole, vier Silben, Bogen und Dynamik. Mit Lua und JSON zusätzlich Grafik und echte verschachtelte N-tolen. | Lua benötigt im Dateimodus einen öffnungsfähigen leeren nativen Startstand. Generische Felder sind versionsabhängig. |
| MusicXML und verschachtelte N-tolen | **Teilweise** | Alle Wege erreichen den erwarteten Zeitraster. Die von Lua und JSON erzeugte Verschachtelung blieb beim getesteten Export und Wiederimport erhalten. | Beim Einlesen der handgeschriebenen MusicXML-Variante kollabierte die Hierarchie zu drei 9:4-Gruppen. |
| [18 · Automatisierte musikalische Revision](results/18.json) | **Teilweise** | Fünf gezielte Korrekturen in Klavier und SATB mit Neulesen, vollständigem nativem Diff und transaktionalem Fehlertest. Absichtliches D♯5 erhalten. | Regeln nutzen musikalischen Kontext der Testfälle. Freie Stilentscheidung, umfassende Rhythmusdiagnose, Audio und Desktop-Abnahme bleiben offen. |

## 13 · Native Bildintegration

Das native Modell speichert ein Array **pageImages**. Ein Objekt führt eine UUID, Base64-Bildbytes, x, y, width, pages und scope. Die beobachteten Werte **pages="first"** und **scope="score"** funktionieren. Der optionale Taktbezug verwendet **anchor={staff, staffID, measure, fromSystemStart}**. Die verwendeten Indizes des nativen Modells sind nullbasiert. Die Lua-Noten-/Taktlisten arbeiten einsbasiert. Ein Deckblatt lässt sich über **blankPage** an die UUID eines Eintrags in **score.blankPages** binden.

**score:set("pageImages", …)** legte vier Objekte an. Änderungen an **pageImages.1.width** und **pageImages.1.x** veränderten das erste Bild gezielt. Der kontrollierte Eingriff in native JSON-Daten ergab dieselben drei sichtbaren Rasterbilder. PNG- und JPEG-Bytehashes stimmten im Render mit dem Eingang überein. Das vierte Objekt mit SVG-Bytes blieb im gespeicherten Score erhalten, erschien im Linux-Render aber nicht. Rasterisierte SVG-Quellen erwiesen sich als praktikabler Weg.

Nach Takteinfügung und Umbruch wechselten die beiden verankerten Objekte von Blatt 1 auf Blatt 2. Der gespeicherte Taktindex stieg von 8 auf 9. Das Seitenbild blieb auf Blatt 1 und änderte sich von 70 × 35 auf 96 × 48 pt. Der unterschiedliche x-Bezug für Takt und System blieb nachvollziehbar. Die Bilder allein änderten die Systemgeometrie nicht. Eine explizite Reserve über **pageFormat.top** verschob die erste Akkolade von y = 148,16 auf 271,97 pt.

Eine Desktop-Referenz war für diesen Linux-Nachweis nicht nötig. Für eine plattformübergreifende Abnahme ist eine native Partitur mit mindestens zwei Musikseiten zweckmäßig. Sie soll ein PNG auf dem Deckblatt, ein JPEG auf Seite 1 und je ein PNG am Takt und am Beginn einer Akkolade enthalten. Größe, Ebene vor/hinter der Musik, Takt und Instrument müssen eindeutig bezeichnet sein. Dazu gehören die genaue Desktop-Version, unveränderte Quellbilder mit Hashes, ein PDF und eine separat gespeicherte Kopie mit einer Takteinfügung vor dem Anker und einem absichtlichen Seitenwechsel einschließlich ihres PDFs.

[Bildanker vorher/nachher](visual/bildanker.png) · [Native Proben](evidence/paket-13.zip) · [Maestro-Handbuch zu Bildern und Layout](https://maestroscore.app/manual/layout-and-printing/)

## 14 · Drei gestalterische Testpartituren

| Partitur | Gestalterische Entscheidungen | Visuelle und musikalische Bewertung |
| --- | --- | --- |
| [Dornröschen](visual/dornroeschen.pdf) | Warmes Papier, dunkler Schloss-Scherenschnitt, gedämpftes Rosenrot. Zwei kleine, taktbezogene Silhouetten auf den Musikseiten. | Die Illustrationen stehen im Freiraum. Ruhiges 3/4-Metrum, Moll und die hellere höhere Lage ab Takt 9 geben den Bildern einen Verlauf. Die zweite Notenseite endet mit einer kurzen Akkolade und bleibt sichtbar lockerer. |
| [Drehung um i](visual/drehung.pdf) | Kühles Blaugrün, vier Positionen auf der Gaußschen Ebene, Formeln auf Deckblatt und Musikseite. Das Diagramm ist als Vektorquelle reproduzierbar. | Der Wechsel zwischen C und G♭/F♯ und die C-Dur-Aufhellung am Schluss greifen Gegenüberstellung und Rückkehr auf. Die Musik folgt einer freien Transformation. |
| [Di sera](visual/konzert.pdf) | Elfenbein, kleine Goldlinie, zurückhaltendes Ornament, ruhige Serifentypografie. Spielanweisung direkt an der Akkolade. | Melodische Linie, D-Dur-Kadenz und Dynamik ergeben eine klassische Miniatur. Die Musikseiten behalten großzügigen Weißraum. |

Jede Edition ist dreiseitig und nativ wieder geöffnet worden. Zählung mit Akkorden als Eintrag: **78 / 88 / 88**. Vor und nach Bild, Rahmen und Roundtrip blieb der musikalische Snapshot gleich. Alle neun Endseiten wurden visuell betrachtet. Der erste Entwurf zeigte einen zusätzlichen Rahmen über dem Deckblatttitel und ein kleines Bild in einer Akkolade. Systembezogener Text und explizite Freizonen beseitigten diese Überlagerung. Beim Rendern erscheint der Deckblattträger in der SVG-Datei zusätzlich außerhalb der sichtbaren Musikseite und wird abgeschnitten. Eine Druckausgabe in Maestro Desktop wurde nicht getestet.

Editierbare Textfelder umfassen **size**, **font**, **width**, **bold**, **italic**, **systemMeasure** und **systemSide**. Damit ist der in Phase I mit **fontSize** erfolglose Versuch präzisiert. Ein benannter Farbwert und eine RGB-Tabellenform unter **runs[].color** wurden verworfen. Die Farben in den drei Editionen stammen aus den gestalteten Bildplatten.

[Originale Maestro-Partituren und SVG-Gestaltungsvorlagen](evidence/paket-14.zip) · [Neun Seiten in der Übersicht](visual/editionen.png)

## 15 · Iterative Layoutoptimierung

Testgrundlage ist die 32-taktige Klavierpartitur aus Phase I mit einer absichtlich überdeckenden Bildplatte. Kandidaten werden im nativen Modell angewendet, gerendert, nach Bewertung angenommen oder rückgängig gemacht. Die Kostenfunktion berücksichtigt Seitenzahl, System-Bild-Überschneidungen, potenzielle Notensatzüberschneidungen, angenäherte Bogenkontakte, Phrasengrenzen und die Differenz der unteren Freiräume. Das Ziel war ein zweitseitiger Ausschnitt mit je vier Akkoladen und möglichen Phrasenstarts in Abständen von vier Takten.

| Zustand | Kosten | Bild trifft Akkolade | Unterschied des unteren Freiraums | Entscheidung |
| --- | ---: | ---: | ---: | --- |
| Ausgang | 550,066 | 1 | 344,35 pt | Referenz |
| Bild in Kopfzone | 250,066 | 0 | 344,35 pt | angenommen |
| Systemhöhe und Abstand | 89,728 | 0 | 96,48 pt | angenommen |
| Phrasenraster und Akkoladenabstand | 71,195 | 0 | 84,96 pt | angenommen |
| Alternativer Seitenwechsel | 1.348,032 | 0 | 443,46 pt | rückgängig |

Der minimale vertikale Akkoladenabstand wurde auf beiden Seiten **65 pt**. Ausgangsbefund **121,38 / 34,11 pt**. Der vertikal belegte Bereich der vorhandenen Systeme wurde von **76,70 / 44,58 %** auf **58,32 / 57,13 %** angeglichen. Der engste Takt wurde von **97,37** auf **95,70 pt** etwas schmaler. Seitenbalance und Verteilung des Freiraums verbesserten sich in der Sichtprüfung.

Notenkopf-, Vorzeichen-, Artikulations- und Liedtextrechtecke werden im selben System paarweise geprüft. Ein gleichzeitiger identischer Ton kann sich absichtlich einen Kopf teilen und wird entsprechend behandelt. Bogenkontakte sind Stichproben auf angenäherten Kurven ohne die exakte Glyphenkontur. In diesem Test lieferte die Heuristik keine Treffer für interne Kollisionskategorien. Die entfernte, sichtbar falsche Bildüberdeckung belegt die Bildprüfung. Bögen blieben visuell lesbar, einschließlich des Übergangs am Systemende. Der native Rücklesetest verifizierte Endgeometrie und Musikbestand. Andere Instrumentierungen, fontabhängige Grenzen und absichtlich konstruierte interne Positivkollisionen sind für die Abnahme als Nächstes erforderlich.

[Grafischer Vergleich beider Seiten](visual/layout.png) · [Render aller Kandidaten und Geometrie](evidence/paket-15.zip)

## 16 · Musikalische Herstelleranalysen

Phase I hatte im entpackten Verzeichnis keine Herstellerdateien gefunden. Phase II fand die drei vollständigen Lua-Quellen als eingebettete UTF-8-Ressourcen im verifizierten Originalbinary. Das Programm extrahiert sie zur Laufzeit als unveränderte Dateien, prüft die Namen und dokumentiert die SHA-256-Werte. Die Skripte wurden per Hersteller-CLI mit englischer Ausgabe und deaktivierter Einfärbung ausgeführt. Ihre Quellen werden im Repository nicht weiterverteilt.

| Bewerteter Zielbefund | TP | FN | FP | TN | Kontext |
| --- | ---: | ---: | ---: | ---: | --- |
| Parallele Quinten der Außenstimmen | 1 | 0 | 0 | 1 | SATB-Kadenz und absichtlich veränderte Außenstimmen |
| Nicht aufgelöster Leitton | 1 | 0 | 0 | 1 | Vierstimmige Kadenz, B3→B♭3 gegen B3→C4 |
| Dissonanz auf starker Zeit | 1 | 0 | 0 | 1 | Erste Spezies, F3–B3 gegen F3–A3 |
| Fugen-Antwort vorhanden | 2 | 0 | 0 | 1 | Echte Antwort, tonale Antwort, bewusst verfremdete Variante |

Das Stimmführungsskript gab für die korrigiert angelegte SATB-Referenz keine Befunde aus. In der Quintenvariante meldete es weitere überprüfbare Folgeerscheinungen, etwa parallele Oktaven und einen Tritonussprung. Die Tabelle wertet ausschließlich die vorher definierten Zielbefunde. Das Fugenwerkzeug benannte die Antwort im Bass in Takt 3 richtig als **real** bzw. **tonal** und erkannte in der Mutante nur das Thema. Die Gegenstimme erzeugte im tonalen Fall noch einen Hinweis auf die sich bei Umkehrung ergebende Quarte. Die Testfugen sind sechs Takte lange Expositionsproben.

Die Phase-I-Regel fand die vorbereitete Außenstimmenquinte. Das Herstellerskript bestätigte dieselbe Stelle und beschrieb zusätzliche Befunde zu Harmonie und inneren Stimmen. Die wenigen Paare reichen für diesen Nachweis. Eine allgemeine Bewertung über Satzstile oder dissonante Musik benötigt einen wesentlich breiteren Korpus.

[Referenz- und Fehlerpartituren, CLI-Ausgaben](evidence/paket-16.zip) · [Herstellerdokumentation der Beispielskripte](https://maestroscore.app/manual/scripts/)

## 17 · Der beste Erstellungsweg hängt am benötigten Funktionsumfang

| Weg | Gemeinsames Stück „Abendstimmen“ | Verschachtelte 3:2-in-3:2-Notation | Aufwand und Risiko |
| --- | --- | --- | --- |
| A · MusicXML | 62 Ereignisse und vier Silben gleich. Zwei Systeme, zusätzliche Stimme, Quintole, Dynamik, Bogen, Umbruch bei Takt 5. | Zeitraster beim Import richtig, Gruppierung als drei 9:4-Gruppen. | Leicht austauschbar. Semantische Lücken beim Import auf komplexen Darstellungen und Grafik. |
| B · Native Lua | Identische Ereignisse auf leerem nativem Startstand erzeugt. Bildobjekt zusätzlich sichtbar. | **tuplet** und **innerTuplet** zusammen erhalten, Layout zeigt äußere und innere Dreiergruppen. Rundung durch Engine. | Klare öffentliche Operationen für Noten, generische Felder für Details. Beste Grundlage für Edition und Revision. |
| C · Native Daten | Aus eigener Ereignisliste als JSON aufgebaut, gelesen und erneut nativ gespeichert. Bildobjekt sichtbar. | Hierarchie erhalten. Zunächst 1917 statt 1920 Ticks. Drei anhand rationaler Division erzeugte **tickAdjust=1** korrigieren das. | Formatnah, erfordert IDs, Pflichtfelder, präzise Zeitrechnung und zusätzliche Validierung. Geeignet für Testfixtures und eng begrenzte Migrationen. |

Für den gemeinsamen Acht-Takt-Vergleich wurden die Noten nach System, Takt, Stimme, geschriebenem Ton, Tick, Dauer, N-tole und Silbe verglichen. Dazu kamen Bogenendpunkte und Dynamik. Bei Weg A war der importierte Umbruch als gesperrt markiert, bei B und C blieb er ungesperrt. Die einmaligen Messungen für Öffnen und ggf. Lua-Erstellung lagen im Bereich weniger bis einiger Dutzend Millisekunden. Sie schließen Quellgenerierung, Speichern und Rendern aus und erlauben keine belastbare Rangfolge der Geschwindigkeit.

In der isolierten verschachtelten Figur lauten die Einsätze **0, 213, 427, 640, 853, 1067, 1280, 1493, 1707, 1920** bei 960 Ticks pro Viertel. Die Halbnote setzt exakt am dritten Viertel ein. B und C bewahrten bei diesem Test auch nach MusicXML-Export und Wiederimport die innere Gruppierung. Das grenzt den ursprünglichen Fehler auf die getestete MusicXML-Eingangsdarstellung ein. Die strenge Phase-I-XML-Differenz von 21/22 Ereignissen wird dadurch eingeordnet. Der Export enthält andere rationale Zeitquantisierung und unter anderem die Taktnummer 0. Ein anschließendes Einlesen in die Engine ergab in Phase II denselben bereits beim A-Import abgeflachten Snapshot mit 22/22 Ereignissen. Die Hierarchie war schon vor dem Export verloren gegangen.

[Grafischer N-tolen-Vergleich](visual/ntolen.png) · [A-, B- und C-Partituren samt Exporten](evidence/paket-17.zip)

## 18 · Geschlossene Revision mit überprüfbarem Änderungsumfang

Die Klavierfassung verwendet eine 16-taktige Studie. Der SATB-Fall verwendet eine 12-taktige Kadenzstudie mit harmonischem Kontext und bewusst fixierten Stellen. Die Pipeline liest Einsätze, Dauer, Tonhöhe und IDs, markiert Abweichungen, schlägt lokale Eingriffe vor und prüft nach Anwendung dieselben Regeln nochmals. Die Kadenzauflösung nutzt die vorgegebene Funktion G7→C. Die Quintenreparatur sucht in den erlaubten F-Dur-Tönen eine möglichst kleine Bewegung mit Blick auf die angrenzenden Soprantöne.

| Teststelle | Eingang | Ausgabe | Entscheidung |
| --- | --- | --- | --- |
| Klavier T. 2, rechte Hand | F♯8 jenseits der Tastatur | F♯5 | gleiche Tonklasse im Register der unmittelbaren Nachbarn |
| Klavier T. 4, linke Hand | E3–C♯6 | E3–C♯4 | Umlegung in eine spielbare Spanne, harmonische Töne bleiben |
| Klavier T. 7, rechte Hand | letztes Achtel hinterlässt 480 Ticks | letzte Viertel | vorgegebener voller 4/4-Takt ohne absichtliche Lücke |
| SATB T. 2, Sopran | C5 erzeugt gegenüber dem Bass Parallelquinten | F4 | Akkordton, weniger melodischer Sprung |
| SATB T. 4, Alt | B♭3 nach Leitton B3 | C4 | erwartete Auflösung der annotierten Dominante |
| Klavier T. 9 | absichtlich gesetztes D♯5 | D♯5 | freigegebene chromatische Reibung |

Beide Transaktionen haben einen Schutztest bestanden. Ein absichtlich falscher letzter Guard bricht ab, auch wenn frühere Operationen der Transaktion bereits erreicht wurden. Die Eingabe blieb unverändert. Nach erfolgreicher Anwendung und Save/Reopen glich der komplette native Dokumentvergleich bis auf die fünf erwarteten Felder. Sortierbare Umbruchmengen und Speicherstempel wurden normalisiert.

Das Hersteller-Stimmführungsskript meldete im SATB-Test sechs Befunde vorher und drei nachher. Entfernt wurden die Außenstimmenquinten, die fehlende Leittonauflösung und die daraus folgende Behandlung eines als Septime erkannten Tons. Fehlende Terz in T. 1, Bass-Sprung in T. 3 und parallele Oktaven in T. 11 wurden bewusst nicht mitkorrigiert. Die Kriterien Tastenumfang und vollständiger annotierter Takt sind objektiv testbar. Eine Spannenwarnung bleibt abhängig von Handverteilung und Arpeggierung. Dissonanz und Stimmführung brauchen einen erklärten musikalischen Rahmen.

[Grafischer Vorher-Nachher-Vergleich](visual/revision.png) · [Native Eingaben, Ergebnisse und Lua-Transaktionen](evidence/paket-18.zip)

## Architekturentscheidung und Entwicklungsplan

| Baustein | Realisierbarkeit | Empfohlener Umfang der ersten Implementierung |
| --- | --- | --- |
| **Maestro Score Intelligence** | Hoch für native Erzeugung und gezielte Revision | Versionsgebundener Lua-Adapter, Ereignismodell in rationaler Zeit, Vorbedingungen anhand Partitur, System, Takt, Stimme und Eintrag, semantische Diff-Vorschau. Objektive Befunde und Stilhinweise mit eigener Schwere und Quellenangabe. |
| **Maestro Layout Intelligence** | Gut für begrenzte Kandidatensuche | Ausgangslayout einfrieren, wenige reversible Kandidaten rendertesten und je Kandidat sichtbare Befunde zeigen. Harte Grenzen für abgeschnittene Inhalte, Gegengewicht für musikalisch schlechte Umbrüche. Zu einem geprüften Layout zurückkehren können. |
| **Maestro Design Intelligence** | Gut für gestaltete Editionen, teilweise für frei editierbare Grafiktypografie | Vorlagen mit Titel- und Kapitelplatten aus editierbarem SVG, als PNG eingebettet. Native Seiten-/Taktanker und explizite Freiflächen. Kritische Textinhalte als native Rahmen. Font-, Farb- und Mehrplattformnachweise separat. |
| **Maestro Engine Testsystem** | Hoch für Linux-Dateimodus | Hashgeprüfte Engine, API-Fähigkeitsprobe, Fixture-Korpus, semantischer Roundtrip, Stichprobenrender und deterministische Messwerte. Für Desktop ein eigener Abnahmesatz. |

1. **Testsystem absichern.** Engine pinnen, kleine unabhängige Fixtures und stabile Sollwerte übernehmen, die Rückgängig- und Konflikttests aus Paket 18 automatisieren. Die App-Basis erst in einem eigenen Auftrag ändern.
2. **Native Score-Erstellung und Revision.** Einen einzigen Ablauf für Arrangement- und Liedtextdaten durchgängig implementieren. JSON bleibt ein internes musikalisches Zwischenmodell. Lua steuert Maestro. MusicXML bleibt Austauschprofil. Genaue Fehlergründe und eine verifizierte neu gespeicherte Version sind Abnahmekriterien.
3. **Layoutprüfung vor automatischer Freigabe.** Zuerst lesende Befunde, danach begrenzte Layoutkandidaten. Den Korpus um reale enge Takte, Hals-/Bogenkonflikte, Mehrsystemchöre und Text-Bild-Konflikte erweitern.
4. **Designpaket und Desktop-Abnahme.** Die drei Vorlagen auf mindestens eine unabhängige längere Partitur übertragen. PNG-/JPEG-Anker und Druck auf Mac/Windows anhand der oben definierten Referenz vergleichen. Editierbarer Farbtext und skalierbare Grafik brauchen einen überprüfbaren Export.
5. **Kontextbezogene musikalische Regeln erweitern.** Haltezeiten, Pausen, Stimmführung und harmonische Funktionen vollständig erfassen. Herstellerbefunde einlesen und erklären. Audio-Abnahme und geprüfte stilistische Fallpaare ergänzen, bevor Korrekturvorschläge generell automatisch angewendet werden.

## Reproduktion

Voraussetzungen sind Linux x86_64, Python 3.10+ mit Pillow, Inkscape, DejaVu Sans/Serif und für die PDF-Ausgaben pdfunite. Herstellerarchiv und SHA-256 stehen in [MAESTRO_LINUX.md](../../MAESTRO_LINUX.md). Das Prüfprogramm verlangt für die Linux-Datei exakt den verifizierten SHA-256 **1b4a3aa15399aeed5e7a3dec92e071a67680f429e746007bf08e50e5c4125e94**. Es führt für jedes Paket einen echten MCP-Handshake samt describe_api und einen CLI-Versionsaufruf aus. Hersteller-Skripte werden aus dem Binary zur Laufzeit gewonnen. Das frühere [Phase-I-Archiv](../results/evidence.zip) stellt die Ausgangspartituren.

    cd evaluation/phase2
    python run.py /absoluter/pfad/maestro-script /tmp/maestro-phase2 13 14 15 16 17 18
    python verify.py /tmp/maestro-phase2
    python presentation.py /tmp/maestro-phase2 /tmp/maestro-phase2-visual

Die Prüfung vergleicht alle sechs Messberichte semantisch. Laufzeiten und neu generierte Ereignis-IDs werden aus diesem Vergleich herausgenommen. Alle Editionen und Vorher-Nachher-Vergleiche entstehen aus im Lauf erzeugten Maestro-SVGs. Die visuelle Abnahme erfolgte anhand der Renderings. Audio und plattformübergreifende Desktop-Prüfungen waren in dieser Phase offen.

**Frischer GitHub-Checkout geprüft.** Auf Commit e17045385c6e20c1d1ed7208b40265aa353aaa78 reproduzierte der obige Lauf alle sechs semantischen Messberichte. Die fünf PNG-Vergleichstafeln waren byteidentisch. Die drei PDFs enthielten jeweils drei Seiten und denselben extrahierten Text. Alle sechs Belegarchive bestanden die ZIP-Integritätsprüfung. Der Branch-Diff zu Phase I umfasst ausschließlich Dateien in evaluation. Es wurden keine kostenpflichtigen API-Aufrufe oder App-Releases ausgelöst.
