# Maestro Composition Lab 3.0.6

Unter **Neu komponieren → Deutschen Liedtext vertonen** den Originaltext einfügen. Leerzeilen trennen bis zu sechs Strophen auf derselben Melodie. Das Modell analysiert den Text in zwei bis drei kurzen Sätzen und ordnet Silben und Wortbetonung jeder Zeile zu. Die Anzeige erklärt die Begriffe und kennzeichnet musikalische Ideen als Vorschläge. Ein zweiter Modellaufruf erhält diese Analyse für Melodie und Begleitung. Das Lab ergänzt vor der gewählten Begleitung ein eigenes Gesangssystem. Wörter, Satzzeichen und Silbenzuordnung werden vor dem Einsetzen geprüft. Im Maestro-Mixer für dieses System eine deutsche Gesangsstimme und Deutsch als Liedtextsprache auswählen.

Gemeinsame Engine, getrennte Mac- und Windows-Oberflächen. Native Hosts: AppKit/WKWebView und WinForms/WebView2.

**Prüfkandidat, noch keine Freigabe.** 3.0.6 ergänzt eine Reparatur für falsche Liedsilben-Zuordnungen. Dabei bleiben alle erzeugten Noten unverändert. Ein fehlerhafter Arbeitsstand lässt sich nach dem Import weiter reparieren. Zusätzlich enthält die Version die Windows-Fensterkorrektur aus 3.0.5. CI und Paketbau sind erfolgreich. Der Test der reparierten Silbenzuordnung und das Einsetzen in Maestro stehen noch aus.

- [Architektur und Funktionsgleichheit](ARCHITEKTUR.md)
- [Teststand und Einschränkungen](TESTSTAND.txt)
- [Installation](LIESMICH.txt)
- [Änderungen](VERSIONS.md)

Die unveränderte ZIP-Grundlage ist im Branch `reference/v3.0-source-package` erhalten. Archivierte Integrationsdateien werden nicht ausgeliefert.
