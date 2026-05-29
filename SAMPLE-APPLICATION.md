# Anwendung zur Verwaltung und Planung von Band-Setlists

Die Anwendung soll eine Band dabei unterstützen, Konzert-Setlists effizient zu planen, zu verwalten und an unterschiedliche Auftrittssituationen anzupassen. Die Band spielt regelmäßig Konzerte, deren maximale Spieldauer durch den jeweiligen Veranstalter vorgegeben wird. Die Setlist muss so zusammengestellt werden, dass sie die gewünschte Gesamtdauer möglichst genau trifft, dabei aber keinesfalls mehr als eine Minute überzieht. Idealerweise soll die geplante reine Songspielzeit etwa ein bis zwei Minuten unter der Vorgabe bleiben, damit Ansagen und kurze Pausen zwischen den Songs berücksichtigt werden können.

Aktuell erfolgt die Setlist-Planung manuell. Ziel der Anwendung ist es, Songs strukturiert zu erfassen und daraus auf Basis definierter Kriterien passende Setlists zu erstellen oder die manuelle Zusammenstellung deutlich zu erleichtern.

## aktuelle Planung

![](images/scribble.png)

Die Längen der Songs werden mit einem Taschenrechner zusammengerechnet. Die Dramaturgie der Show wird mit einem Papier und Stift erfasst. Die Planung erfolgt auf einem großen Tisch, auf dem alle Bandmitglieder Platz haben. Bier ist in ausreichenden Mengen vorhanden, um die Konzentration der Bandmitglieder zu erhöhen.

Das führt dann zu folgendem Ergebnis, welches ausgedruckt als Handout zur Verfügung gestellt wird.

![](images/setlist.png)

## Songverwaltung

Die Anwendung soll es ermöglichen, Songs mit ihren relevanten Eigenschaften zu erfassen und zu verwalten. Zu jedem Song sollen mindestens folgende Informationen hinterlegt werden können:

* Songtitel
* Spieldauer
* Album oder Veröffentlichung
* Instrumentale Anforderung, zum Beispiel Drop C, Drop A oder Drop F
* Songtyp beziehungsweise Tempo-Kategorie, zum Beispiel Doom, Mid-Tempo oder Up-Tempo = Charakter des Songs, zum Beispiel treibend, ruhig, schwer, kopfnickend oder pogotauglich
* Frei definierbare Tags

Die instrumentale Anforderung beschreibt, welcher Instrumentensatz für ein Set infrage kommt. Die Tags sollen flexibel nutzbar sein, um Songs später nach bestimmten Merkmalen filtern zu können. So soll beispielsweise erkennbar sein, ob für bestimmte Songs zusätzliche Instrumente, spezielle Spielweisen, bestimmte Backline-Voraussetzungen oder sonstige organisatorische Anforderungen bestehen.

## Setlist-Planung

Die Anwendung soll die Erstellung von Setlists für konkrete Konzerte unterstützen. Dabei soll pro Konzert eine Zielspieldauer angegeben werden können. Die Anwendung soll bei der Zusammenstellung der Setlist jederzeit anzeigen, wie lang die aktuelle Setlist ist und wie stark sie von der vorgegebenen Konzertdauer abweicht.

Es soll möglich sein, Songs nach bestimmten Kriterien ein- oder auszuschließen, zum Beispiel nach:

* instrumentaler Anforderung, zum Beispiel Drop C, Drop A oder Drop F
* Songtyp beziehungsweise Tempo-Kategorie
* Tags
* Album
* Charakter des Songs
* Backline- oder Equipment-Anforderungen

Die Anwendung soll insbesondere unterstützen, dass nur Songs berücksichtigt werden, die zur jeweiligen Auftrittssituation passen. Wenn beispielsweise bestimmte Instrumente, Tunings oder Backline-Komponenten für ein Konzert nicht verfügbar sind oder nicht mitgenommen werden sollen, sollen entsprechende Songs aus der Auswahl ausgeschlossen werden können.

## Musikalische Dramaturgie

Bei der Setlist-Erstellung soll berücksichtigt werden können, dass unterschiedliche Songtypen unterschiedliche Funktionen im Konzert erfüllen. Doom-Songs sind langsam und schwer, Mid-Tempo-Songs wirken eher groovend oder kopfnickend, Up-Tempo-Songs sind energiegeladen und eignen sich für intensive Publikumsreaktionen. Die Anwendung soll helfen, eine ausgewogene Setlist zu erstellen, die diese Unterschiede sichtbar macht und die dramaturgische Planung erleichtert.

Hierbei ist zu beachten, dass maximal zwei Instrumentenwechsel zulässig sind. 

# Ziel der Anwendung

Ziel ist eine Anwendung, mit der die Band ihren Songkatalog strukturiert pflegen und daraus schnell passende Setlists für unterschiedliche Konzerte ableiten kann. Die Planung soll weniger fehleranfällig sein als die bisherige manuelle Vorgehensweise und insbesondere die Einhaltung der vorgegebenen Konzertdauer, die Auswahl passender Songs sowie die Berücksichtigung von instrumentalen Anforderungen, Equipment und Auftrittsbedingungen erleichtern.

Das Ergebnis dieser Planung ist eine ausdruckbare Setlist, da jeder Musiker diese während des Konzerts einsehen können muss, da viele Übergänge fließend sind und keinerlei mündliche Abstimmung auf der Bühne stattfinden kann. Szenarien wie das dargestellte sind unbedingt zu vermeiden.

![](images/confusion.png)


## Domain Story Telling

> **Story:** „Doomsday Inc. plant die Setlist für das Wacken Sideshow Konzert"
> **Zeitpunkt:** 4 Wochen vor dem Konzert
> **Granularität:** grobgranular (eine Storyline, kein Sonderfall)
> **Reine / digitalisierte Variante:** Soll-Zustand mit Setlist-Anwendung

```mermaid
flowchart LR
%% Domain Storytelling — Notation:
%%   Akteure:           ([Name])           runde Form
%%   Arbeitsgegenstände: [Name]            Rechteck (Dokument/Objekt)
%%   Tätigkeiten:        --|n. verb|-->    nummerierter Pfeil
%%   Annotationen:       gestrichelt, eckig

%% --- Akteure ---
    Veranstalter([Veranstalter])
    Sänger([Sänger Tom])
    Gitarrist([Gitarrist Jan])
    Band([Band gemeinsam])
    App([Setlist-Anwendung])

%% --- Arbeitsgegenstände ---
    Konzert["Konzert<br/>Wacken Sideshow"]
    Zeitvorgabe["Zeitvorgabe<br/>45 Min"]
    Songkatalog["Songkatalog"]
    Song["Song<br/>z.B. Iron Throne — 5:42 — Drop C"]
    Kriterien["Auswahlkriterien<br/>Drop C+A, max 2 Wechsel"]
    Vorschlag["Songvorschlag"]
    Setlist["Setlist-Entwurf"]
    Restzeit["Restzeit-Anzeige"]
    Warnung>"Warnung: mehr als 1 Min Überziehung"]
    SetlistPDF["Druckbare Setlist"]

%% --- Story-Schritte ---
    Veranstalter ==>|"1. teilt mit"| Zeitvorgabe
    Sänger     ==>|"2. legt an"| Konzert
    Sänger     ==>|"3. trägt ein in"| Zeitvorgabe
    Zeitvorgabe -.->|"gehört zu"| Konzert

    Gitarrist  ==>|"4. erfasst"| Song
    Song       -.->|"liegt im"| Songkatalog
    Gitarrist  ==>|"5. taggt mit Tuning, Tempo, Charakter"| Song

    Band       ==>|"6. definiert"| Kriterien
    Kriterien  -.->|"gelten für"| Konzert

    App        ==>|"7. filtert"| Songkatalog
    App        ==>|"8. erzeugt"| Vorschlag
    Vorschlag  -.->|"basiert auf"| Kriterien

    Band       ==>|"9. ordnet zu Reihenfolge an"| Setlist
    Setlist    -.->|"enthält"| Song

    App        ==>|"10. berechnet live"| Restzeit
    Restzeit   -.->|"vergleicht mit"| Zeitvorgabe
    App        ==>|"11. erzeugt bei Überzug"| Warnung
    Warnung    -.->|"alarmiert"| Band

    Band       ==>|"12. prüft Dramaturgie und korrigiert"| Setlist
    Sänger     ==>|"13. finalisiert"| Setlist
    App        ==>|"14. erzeugt"| SetlistPDF
    Band       ==>|"15. nutzt auf der Bühne"| SetlistPDF

%% --- Styling ---
    classDef actor fill:#FFE8B5,stroke:#B8860B,stroke-width:2px,color:#000
    classDef work  fill:#E8F1FF,stroke:#1E5DAB,stroke-width:1px,color:#000
    classDef warn  fill:#FFD6D6,stroke:#B22222,stroke-width:1.5px,color:#000

    class Veranstalter,Sänger,Gitarrist,Band,App actor
    class Konzert,Zeitvorgabe,Songkatalog,Song,Kriterien,Vorschlag,Setlist,Restzeit,SetlistPDF work
    class Warnung warn
```

### Lesehilfe

- **Durchgezogene, dicke Pfeile** = Tätigkeiten in zeitlicher Reihenfolge (1 → 15).
- **Gestrichelte Pfeile** = strukturelle Beziehungen (gehört zu, basiert auf, enthält) — kein Story-Schritt.
- **Akteure** sind benannt (Tom, Jan), nicht generisch („Band") — typisch für Domain Storytelling, weil es die Geschichte greifbar macht.
- **Geschäftsverben** statt CRUD: *„ordnet an"*, *„finalisiert"*, *„taggt"* — nicht *„speichert"*, *„verwaltet"*.

### Was diese Story bewusst weglässt

Domain Storytelling zeigt **einen** Pfad. Folgende Varianten gehören in eigene Stories:

- **Story 2:** „Ad-hoc-Auftritt mit reduziertem Backline" (Sonderfall: harte Tuning-Restriktionen)
- **Story 3:** „Setlist-Anpassung in der Probe" (mehrere Iterationen, Versionen)
- **Story 4:** „Songkatalog-Pflege nach Albumrelease" (Massenimport, keine Konzertbezug)

## Ergänzungen aus Voranalyse

* Da Setlists nur im Rahmen eines Konzerts anfallen und Konzerte nicht wiederverwendbar sind, werden Konzerte direkt an der Setlist gepflegt
* Charakter und Songtyp sind analog dasselbe
* Backline und Equipment brauchen nicht gepflegt werden, da sie aus dem Instrumentensatz angeleitet werden (z.B. DROPPED-A)
* Konzerte werden an anderer Stelle erfasst, der Veranstalter ist nicht Teil der Software


