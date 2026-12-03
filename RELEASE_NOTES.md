# Maestro Composition Lab 3.0.8 — CI-geprüfter Prüfkandidat

- Stellt die WebView2 Core- und WinForms-Assemblies und den x64 Loader ausdrücklich im Windows-Paket bereit.
- Initialisiert das WinForms-Hauptfenster beim Paket-Selbsttest; fehlende UI-Abhängigkeiten stoppen den Build.
- Versionsangaben von Windows-Host, Dienst, Oberfläche und Paket auf 3.0.8 angeglichen.
- Engine-, Mac- und Windows-CI einschließlich Windows-Paketbau und WinForms-UI-Selbsttest bestanden (Lauf 47113328079). Start auf dem Nutzerrechner noch offen; Prüfpaket, keine endgültige Freigabe.

# Maestro Composition Lab 3.0.7 — gesperrt

Der Nutzer meldete ein leeres Windows-Fenster. Das Protokoll belegte eine fehlende WebView2.WinForms-Assembly oder Abhängigkeit. Die grüne CI hatte das Hauptfenster nicht gestartet; 3.0.7 ist nicht freigabefähig.

# Maestro Composition Lab 3.0.6 – Prüfkandidat

- Erkennt den konkreten Fall, in dem die KI Liedtextzeilen wiederholt und dadurch die Silbenzuordnung den Originaltext verfehlt.
- Repariert ausschließlich die Silbenzuordnung; Noten, Takte und Begleitung bleiben unverändert. Der korrigierte Entwurf wird vollständig erneut geprüft.
- Ungültige gespeicherte Entwürfe bleiben nach dem Import mit ihrem ursprünglichen Fehler für eine unterstützte Reparatur verfügbar.
- Enthält die Windows-Fensterkorrektur aus 3.0.5.

Die Arbeitsstanddatei des Nutzers zeigte doppelte Liedzeilen in beiden Strophen. Die ursprüngliche Komposition blieb erhalten. CI-Lauf [46970995245](https://github.com/wibem1/Maestro-Composition-Lab/actions/runs/46970995245) ist erfolgreich; Windows- und Mac-Pakete wurden gebaut. Keine Freigabe vor Prüfung des reparierten Arbeitsstands und dem Maestro-Integrationstest.

# Maestro Composition Lab 3.0.5 – Prüfkandidat

- Windows-Fensteraufbau geändert: Menü, WebView2 und Status-/Fehleranzeige liegen in getrennten Layoutzeilen.
- Fehler beim Laden der Oberfläche zeigen nun den WebView2-Navigationsstatus in einer reservierten Statuszeile.
- Die Liedtextanalyse und der bestätigungspflichtige Dialog aus 3.0.4 bleiben enthalten.

3.0.4 zeigte auf dem Zielrechner des Nutzers beim Start ein leeres Fenster. CI und Paketbau für 3.0.5 sind erfolgreich; der neue Windows-Startpfad ist noch nicht auf diesem Rechner bestätigt. 3.0.5 bleibt ein Prüfkandidat, bis Paketstart, Maestro-Integration und Hörtest bestanden sind.
