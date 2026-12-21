# Visual Expansion – Bestandsaufnahme und Umsetzungsplan

Branch: `feature/visual-expansion`  
Ausgangsbasis: `optimize/stability-memory-1-3`

## Ziel

Die Milchstraßenflug-Anwendung soll visuell dichter, räumlich überzeugender und astronomisch informativer werden. Wissenschaftliche Messdaten, modellierte Darstellungen und rein illustrative Effekte müssen klar voneinander unterscheidbar bleiben.

## Bestand im aktuellen Projekt

Die bestehende Anwendung enthält bereits deutlich mehr als ein einfaches Sternenfeld:

| Bereich | Vorhandener Bestand |
|---|---:|
| Gaia-nahe Sterne | 108.655 |
| Gaia-ferne Sterne | 150.000 |
| Magellansche Wolken (Gaia) | 80.000 |
| 2MASS-Infrarotsterne | 160.000 |
| Lokale-Gruppen-Datensätze | 769 Objekte |
| Galaxien-Datensatz | 43.445 Objekte |
| Staub-Datensatz | 77.016 Punkte |
| Cepheiden | 8.334 Punkte |
| Cosmic-Web-Datensätze | 1.999.570 Punkte |

Zusätzlich erzeugt `buildModel()` eine modellhafte Sternverteilung für Spiralarme, Scheibe und Balken der Milchstraße. Diese Punkte sind eine Visualisierung des galaktischen Modells und keine zusätzlichen Einzelmessungen.

Bereits vorhandene größere Objekte und Nebel:

- Orionnebel (M42)
- Säulen der Schöpfung (M16)
- Krebsnebel (M1)
- Carinanebel
- Tarantelnebel (30 Doradus)
- Antennengalaxien
- Andromedagalaxie (M31)
- Dreiecksnebel (M33)
- Staub- und Maser-Darstellungen

Ein Teil dieser Darstellungen ist ausdrücklich modellhaft oder aus Aufnahmen abgeleitet. Neue Inhalte dürfen diese Kennzeichnung nicht verlieren.

## Technische Leitplanken

1. Keine Änderungen an `quest-messdaten` oder `optimize/stability-memory-1-3`.
2. Keine vorhandenen wissenschaftlichen Messpunkte löschen, ersetzen oder stillschweigend verändern.
3. Neue Katalogdaten erhalten eine nachvollziehbare Quelle, Auswahlbeschreibung, Einheit und Lizenz-/Nutzungshinweise.
4. Modellierte oder illustrative Punkte werden in Code und UI ausdrücklich als solche gekennzeichnet.
5. Neue Geometrien und Texturen müssen auf der Quest 3 getestet werden; keine pauschale Erhöhung der Renderlast.
6. Startzeit und vollständiges Laden der vorhandenen Inhalte bleiben zunächst unverändert.
7. Jede Erweiterung wird in einem eigenen, rücknehmbaren Commit umgesetzt.

## Vorgeschlagene Umsetzung in Etappen

### Etappe 1 – Daten- und Szenen-Audit
- Vorhandene Datensätze, Objektgruppen, Sichtbarkeitsregeln und Detailstufen dokumentieren.
- Prüfen, welche Objekte bereits beim Start geladen und welche nur bei bestimmten Reisezielen sichtbar werden.
- Geeignete zusätzliche offene Kataloge und Datenabfragen auswählen.
- Ausgangswerte für Startzeit, Bildrate und Speicher auf der Quest 3 festhalten.

### Etappe 2 – Mehr reale Sterne
- Einen zusätzlichen, qualitätsgeprüften Gaia-DR3-Ausschnitt vorbereiten.
- Auswahl nach Messqualität, Helligkeit und räumlicher Abdeckung statt unkontrolliert möglichst viele Datensätze zu laden.
- Datenformat und Build-Prozess so gestalten, dass die Offline-/Standalone-Version erhalten bleibt.
- Neue Daten zunächst als separat schaltbare Ebene integrieren.

### Etappe 3 – Sternhaufen und Nebel
- Vorhandene Objekte auf Vollständigkeit und visuelle Lesbarkeit prüfen.
- Zusätzliche reale Sternhaufen und Nebel nur mit belastbarer Position, Entfernung und Quellenangabe ergänzen.
- Volumetrische Effekte nur dort erweitern, wo die Quest-3-Leistung ausreichend bleibt.

### Etappe 4 – Visuelle Überarbeitung
- Sternfarben, Größenabstufungen, Tiefenwirkung und Kontrast prüfen.
- Sichtbarkeit und Detailgrad abhängig von Entfernung und Reiseziel steuern.
- Optional eine klar als illustrativ gekennzeichnete Hintergrundebene ergänzen, getrennt von Katalogdaten.

### Etappe 5 – Quest-3-Abnahme
- Startzeit, Bildrate, Speicherentwicklung und Stabilität mit der unveränderten Basis vergleichen.
- Neue Ebene einzeln aktivieren/deaktivieren können.
- Keine Zusammenführung in andere Branches ohne gesonderte Prüfung.

## Erste technische Erkenntnis

Die Anwendung besitzt bereits eine umfangreiche Objektbasis. Der größte fachliche Mehrwert entsteht daher voraussichtlich nicht durch beliebige zusätzliche Punktmengen, sondern durch gezielt ausgewählte zusätzliche Gaia-Sterne, sauber dokumentierte Sternhaufen und eine bessere Darstellung vorhandener Nebel und Galaxien.

**Status:** Bestandsaufnahme und Plan. In diesem Commit werden noch keine visuellen Inhalte oder wissenschaftlichen Datensätze verändert.


## Konkreter Datenkandidat für die erste Erweiterung

Die Recherche hat einen besonders passenden Kandidaten ergeben:

**Hunt & Reffert – Gaia-DR3-Katalog offener Sternhaufen (2024)**

- Hauptkatalog: 7.167 Sternhaufen.
- Zugehörige Mitgliedertabelle: 1.291.929 Stern-Einträge.
- Die Mitgliedertabelle ermöglicht nicht nur zusätzliche Markierungen für Sternhaufen, sondern potenziell echte zusätzliche Einzelsterne mit Gaia-DR3-Identifikatoren.
- Die Arbeit unterscheidet Qualitätsstufen; für den ersten Einbau soll konservativ mit einer hochzuverlässigen Auswahl begonnen werden.
- Quelle: VizieR, Katalog J/A+A/686/A42, Tabellen `clusters` und `members`.
- Fachpublikation: Hunt & Reffert, A&A 686, A42 (2024), https://arxiv.org/abs/2303.13424
- Katalogzugang: https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A+A/686/A42

Gaia DR3 selbst umfasst rund 1,81 Milliarden Quellen und stellt einen offiziellen ESA-TAP-Zugang für gezielte ADQL-Abfragen bereit: https://gea.esac.esa.int/archive/documentation/GDR3/

### Vorgehen für diesen Kandidaten

1. Tabellenbeschreibung und Spalteneinheiten aus dem VizieR-ReadMe prüfen.
2. Prüfen, welche Gaia-Source-IDs bereits in den bestehenden Stern-Datensätzen enthalten sind.
3. Zunächst nur hochzuverlässige Cluster und deren Mitgliedssterne berücksichtigen.
4. Doppelte Sterne anhand der Gaia-Source-ID ausschließen.
5. Positionen und Entfernungen in das bestehende Szenenkoordinatensystem überführen.
6. Den neuen Layer separat schaltbar halten und in einem eigenen Commit integrieren.
7. Keine zusätzliche Datenmenge festlegen, bevor Dateigröße, Startzeit und Quest-3-Speicherbedarf abgeschätzt wurden.

**Entscheidung:** Dieser Katalog ist der erste bevorzugte Kandidat für echte zusätzliche Sternhaufen und deren Mitgliedssterne. Ein Einbau erfolgt erst nach Prüfung des Tabellenformats, der Qualitätsschwellen und der Lizenz-/Nutzungsbedingungen.
