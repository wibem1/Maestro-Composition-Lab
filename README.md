# Maestro Composition Lab 3.0.8

Die App analysiert deutsche Liedtexte vor der Vertonung und führt einen Dialog über Silbenverteilung, Wort- und Satzbetonung, Melodie und Begleitung. Die Komposition beginnt erst nach ausdrücklicher Freigabe. 3.0.8 behebt die fehlenden WebView2-Dateien im Windows-Paket und prüft beim Paketbau die Initialisierung des tatsächlichen WinForms-Fensters. Die deutschen Liedtextverbesserungen aus 3.0.7 bleiben enthalten.

Im Maestro-Mixer für die Gesangsstimme Deutsch als Liedtextsprache und eine passende installierte deutsche Stimme auswählen. Die tatsächliche Aussprache hängt von dieser Maestro-Auswahl ab.

Gemeinsame Engine, getrennte Mac- und Windows-Oberflächen. Native Hosts: AppKit/WKWebView und WinForms/WebView2.

**Prüfkandidat, nicht freigegeben.** Das Nutzerprotokoll aus 3.0.7 belegte eine fehlende WebView2.WinForms-Assembly oder Abhängigkeit. Die neue Paketprüfung soll diesen Fehler vor dem Bereitstellen abfangen. GitHub Actions und Windows-Integrationstest für 3.0.8 stehen noch aus.

- [Architektur und Funktionsgleichheit](ARCHITEKTUR.md)
- [Teststand und Einschränkungen](TESTSTAND.txt)
- [Installation](LIESMICH.txt)
- [Änderungen](VERSIONS.md)

Die unveränderte ZIP-Grundlage ist im Branch `reference/v3.0-source-package` erhalten. Archivierte Integrationsdateien werden nicht ausgeliefert.
