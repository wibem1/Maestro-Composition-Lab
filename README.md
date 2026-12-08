# Maestro Composition Lab 4.0.0

Die App analysiert deutsche Liedtexte vor der Vertonung und führt einen Dialog über Silbenverteilung, Wort- und Satzbetonung, Melodie und Begleitung. Die Komposition beginnt erst nach ausdrücklicher Freigabe. 3.0.8 behebt die fehlenden WebView2-Dateien im Windows-Paket und prüft beim Paketbau die Initialisierung des tatsächlichen WinForms-Fensters. Die deutschen Liedtextverbesserungen aus 3.0.7 bleiben enthalten.

Im Maestro-Mixer für die Gesangsstimme Deutsch als Liedtextsprache und eine passende installierte deutsche Stimme auswählen. Die tatsächliche Aussprache hängt von dieser Maestro-Auswahl ab.

Gemeinsame Engine, getrennte Mac- und Windows-Oberflächen. Native Hosts: AppKit/WKWebView und WinForms/WebView2.

**Version 4.0.0 · Score Intelligence.** „Lokal prüfen“ untersucht die eingelesene Partitur ohne KI-Abfrage. In der Überarbeitung entsteht für eindeutig lösbare Stellen ein Vorschlag in der markierten Auswahl. Die bestehende Schaltfläche „Änderungen anwenden“ überträgt ihn mit Quellschutz und Rückleseprüfung. Der neue Kompositionsweg behält Liedtext, Ausdruck und Bearbeitungsabläufe bei und schreibt auch verschachtelte N-tolen nativ.

Installationspakete, realer Testumfang und ausstehende Desktop-Abnahme stehen im [Projektstand](PROJECT_STATE.md).

- [Architektur und Funktionsgleichheit](ARCHITEKTUR.md)
- [Teststand und Einschränkungen](TESTSTAND.txt)
- [Installation](LIESMICH.txt)
- [Änderungen](VERSIONS.md)

Die unveränderte ZIP-Grundlage ist im Branch `reference/v3.0-source-package` erhalten. Archivierte Integrationsdateien werden nicht ausgeliefert.
