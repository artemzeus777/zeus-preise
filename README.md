# zeus-preise

Preis-Verlauf für das WoW-Addon **Zeus** (WoW Forever, EU, Server „Normal“, Allianz).

- Jede Stunde holt GitHub die öffentlichen TSM-Preise und speichert den Verlauf im Branch **`data`**
  (`fine.dat`: jede TSM-Aktualisierung, 14 Tage · `daily.dat`: ein Punkt pro Tag, 90 Tage).
- Der Sammler auf dem PC (`!ZeusTSM\zeus_history.ps1`) lädt das herunter und gibt es an Zeus weiter.
- Läuft auch, wenn der PC aus ist. Kostet nichts (öffentliches Projekt).

Quelle: https://tradeskillmaster.com/public-data
