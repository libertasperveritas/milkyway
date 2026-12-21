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

## Konkreter Datenkandidat: Hunt & Reffert (2024)

**Hunt & Reffert – Improving the open cluster census. III. (A&A 686, A42, 2024)**

- VizieR-Katalog: `J/A+A/686/A42`
- Haupttabelle `clusters`: 7.167 Einträge.
- Mitgliedertabelle `members`: 1.291.929 Stern-Einträge.
- Die Mitgliedertabelle enthält Gaia-DR3-Source-IDs (`GaiaDR3`), Clustername/-ID, Positionsdaten, Parallaxe, Eigenbewegung und Photometrie.
- Relevante Mitglieds-Felder sind unter anderem `inrj` (innerhalb des Jacobi-Radius), `inrt` (innerhalb des geschätzten King-Tidalradius) und `Prob` (Mitgliedswahrscheinlichkeit). Die Beispielwerte zeigen, dass `Prob` als kontinuierlicher Wert zwischen 0 und 1 behandelt werden muss; es ist kein bloßes Ja/Nein-Feld.
- Quellen: [VizieR-Katalog](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A+A/686/A42), [ReadMe](https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/J/A%2BA/686/A42?format=html&tex=true), [Fachpublikation](https://doi.org/10.1051/0004-6361/202348662).

### Wissenschaftliche Klassifikation – wichtige Präzisierung

Der Katalog ist nicht pauschal ein Katalog ausschließlich gebundener offener Sternhaufen. Die Autoren klassifizieren die Objekte anhand der Jacobi-Radius-Wahrscheinlichkeit und der Jacobi-Masse:

| Typ | Bedeutung | Anzahl |
|---|---|---:|
| `o` | Open Cluster: P(rJ) ≥ 0,5 und MJ ≥ 40 M☉ | 5.647 |
| `m` | Moving Group: P(rJ) < 0,5 oder MJ < 40 M☉ | 1.309 |
| `g` | Kugelsternhaufen | 132 |
| `d` | Zu weit entfernt (d ≥ 15 kpc) | 62 |
| `r` | Manuell verworfen, z. B. Galaxie/Fehler | 17 |

Die hochqualitative Teilmenge umfasst 3.530 offene Sternhaufen und 539 Bewegungsgruppen. Diese Qualitätsdefinition bezieht sich zusätzlich auf die frühere Klassifikation aus Paper II: mediane CMD-Klasse > 0,5 und astrometrisches Cluster-Signal-Rausch-Verhältnis CST > 5σ. Die 4.105 Objekte aus Paper II dürfen daher nicht als Zahl der hochqualitativen offenen Sternhaufen des bereinigten Paper-III-Katalogs übernommen werden.

### Vorgesehene Auswahl für die VR-Anwendung

1. Für die erste sichtbare Sternhaufen-Ebene ausschließlich Typ `o` verwenden; Typ `m` kann später als separat benannte Ebene „Bewegungsgruppen“ ergänzt werden.
2. Typen `g`, `d` und `r` nicht in die offene-Sternhaufen-Ebene übernehmen.
3. Für eine konservative erste Auswahl die hochqualitative Teilmenge der offenen Sternhaufen verwenden (3.530 Objekte).
4. Mitgliedssterne anhand der Cluster-ID zuordnen und für die Darstellung eine dokumentierte Mitgliedsregel festlegen. `Prob` ist eine kontinuierliche Mitgliedswahrscheinlichkeit zwischen 0 und 1 (die CDS-Spaltenbeschreibung zeigt dafür eine verkürzte [0/1]-Kennzeichnung); `inrj` und `inrt` sind dagegen binäre Radius-Flags. Diese Kriterien dürfen nicht verwechselt werden.
5. Doppelte Gaia-Sterne anhand der Gaia-DR3-Source-ID (`GaiaDR3`) exakt ausschließen: Der vorhandene Code behält `sid_hi` und `sid_lo` bereits in den Sternobjekten `near`, `far` und `mc` als getrennte 32-Bit-Werte (`sidHi`/`sidLo`). Die 64-Bit-ID muss beim Abgleich als Paar verglichen werden; sie darf nicht in eine normale JavaScript-Number umgewandelt werden. Damit ist ein exakter ID-Abgleich für diese drei Gaia-Datensätze möglich. Die 2MASS-Ebene `ir` führt keine Gaia-Source-IDs; sie ist separat zu behandeln und nicht Teil des exakten Gaia-ID-Abgleichs.
6. Vor dem Einbau untersuchen, ob die Mitgliedssterne bereits in den vorhandenen Gaia-Datensätzen enthalten sind. Erst danach die tatsächlich zusätzlichen Sterne zählen.
7. Positionen und Entfernungen in das bestehende Szenenkoordinatensystem überführen; Einheit, Bezugssystem und Parallaxenbehandlung explizit dokumentieren.
8. Neue Daten separat schaltbar halten und Dateigröße, Startzeit sowie Quest-3-Speicherbedarf vor dem Einbau abschätzen.

### Lizenz und Quellenhinweis

Die Fachpublikation ist Open Access unter CC BY 4.0 veröffentlicht. Für die konkrete Weiterverteilung der CDS/VizieR-Datendateien sind zusätzlich die im CDS-Katalog angegebenen Nutzungs- und Zitierbedingungen zu prüfen. Die Anwendung soll mindestens die Publikation, den Katalog-Identifier und den Datenabruf dokumentieren; keine pauschale Lizenzfreigabe für sämtliche Datendateien unterstellen.

**Technischer Zwischenstand zum Duplikatabgleich:** Die vorhandenen Gaia-DR3-IDs sind in `near`, `far` und `mc` bereits als High-/Low-32-Bit-Paare vorhanden. Ein exakter Abgleich ist daher für diese Datensätze vorgesehen. Die 2MASS-Ebene ist nicht ID-abgleichbar und wird nicht als Gaia-Quelle behandelt.

**Entscheidung:** Der Katalog bleibt der bevorzugte Kandidat. Noch kein Einbau von Sternen oder Objekten, bis die tatsächlichen Überschneidungszahlen, das Datenformat und die Nutzungsbedingungen anhand der heruntergeladenen Tabellen geprüft sind.
