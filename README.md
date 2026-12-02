# Maestro Composition Lab 3.0.5

Unter **Neu komponieren → Deutschen Liedtext vertonen** den Originaltext einfügen. Leerzeilen trennen bis zu sechs Strophen auf derselben Melodie. Das Modell analysiert den Text in zwei bis drei kurzen Sätzen und ordnet Silben und Wortbetonung jeder Zeile zu. Die Anzeige erklärt die Begriffe und kennzeichnet musikalische Ideen als Vorschläge. Ein zweiter Modellaufruf erhält diese Analyse für Melodie und Begleitung. Das Lab ergänzt vor der gewählten Begleitung ein eigenes Gesangssystem. Wörter, Satzzeichen und Silbenzuordnung werden vor dem Einsetzen geprüft. Im Maestro-Mixer für dieses System eine deutsche Gesangsstimme und Deutsch als Liedtextsprache auswählen.

Gemeinsame Engine, getrennte Mac- und Windows-Oberflächen. Native Hosts: AppKit/WKWebView und WinForms/WebView2.

**Prüfkandidat, noch keine Freigabe.** Nach einem Nutzerbericht über ein leeres Windows-Fenster wurde die native Fensteraufteilung angepasst; 3.0.5 muss noch gebaut und im echten Windows-/Maestro-Start geprüft werden. Der vorherige 3.0.4-Prüfstand ist nicht als funktionsfähig bestätigt.\n\n- [Architektur und Funktionsgleichheit](ARCHITEKTUR.md)
- [Teststand und Einschränkungen](TESTSTAND.txt)
- [Installation](LIESMICH.txt)
- [Änderungen](VERSIONS.md)

Die unveränderte ZIP-Grundlage ist im Branch `reference/v3.0-source-package` erhalten. Archivierte Integrationsdateien werden nicht ausgeliefert.
