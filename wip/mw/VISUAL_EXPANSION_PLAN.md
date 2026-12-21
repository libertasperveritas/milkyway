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

### Reproduzierbarer ID-Abgleich – vorbereitet

Das Skript `scripts/analyze_gaia_cluster_overlap.py` wurde ergänzt. Es:

- liest die Gaia-IDs aus den separaten Binärdateien `near.b64.txt`, `far.b64.txt` und `mc.b64.txt` anhand der Spaltendefinitionen in `meta.json`;
- dekodiert die IDs exakt als High-/Low-32-Bit-Paare;
- fragt über den asynchronen VizieR-TAP-Dienst nur die benötigten Mitgliedsspalten der hochqualitativen offenen Sternhaufen ab;
- zählt eindeutige Überschneidungen und neue IDs, Mehrfachmitgliedschaften sowie Mitgliedswahrscheinlichkeiten und Radius-Flags;
- schreibt eine Gesamtauswertung und eine CSV mit Ergebnissen pro Sternhaufen;
- verändert keine Anwendungsdaten.

Aufruf im Repository-Root:

```bash
python scripts/analyze_gaia_cluster_overlap.py --data-dir wip/mw
```

Der TAP-Weg wurde bewusst gewählt, damit nicht die vollständige, sehr große Fixed-Width-Mitgliedertabelle heruntergeladen werden muss. Die tatsächliche Abfrage wurde in dieser Entwicklungsumgebung noch nicht ausgeführt. Es liegen daher weiterhin **keine gemessenen Überschneidungszahlen und keine wissenschaftlichen Abweichungsbefunde** vor. Vor einer Interpretation müssen außerdem die erwarteten 3.530 Cluster mit der tatsächlich gelieferten Ergebnismenge abgeglichen werden.

**Entscheidung:** Der Katalog bleibt der bevorzugte Kandidat. Noch kein Einbau von Sternen oder Objekten, bis der reproduzierbare Abgleich ausgeführt, die Ergebnisse geprüft und die Nutzungsbedingungen der CDS-Datendateien abschließend dokumentiert sind.


## Gaia DR4 – neuer Datenkandidat und Pilotstrategie (Dezember 2026)

Gaia DR4 wurde am 2. Dezember 2026 veröffentlicht. Die Daten umfassen rund 2,8 Milliarden verarbeitete Quellen und etwa 400 TB einschließlich umfangreicher Epochendaten. Für die VR-Anwendung ist nicht der vollständige Download sinnvoll, sondern eine gezielte Auswahl aus den Katalogtabellen. Gaia@AIP stellt den vollständigen DR4-Katalog einschließlich Epochendaten bereit; ARI Heidelberg bietet ebenfalls einen DR4-TAP-Dienst und eine Tabelle für releaseübergreifende Quellenzuordnungen.

### Relevante Tabellen für einen ersten Pilot

| Datenprodukt | Möglicher Nutzen |
|---|---|
| `gaiadr4.gaia_source` | Positionen, Parallaxen, Eigenbewegungen, Photometrie und Katalogparameter als Stern-Grundlage; ca. 2,0 Mrd. Zeilen / 1,2 TB, daher nur gezielte Abfragen |
| `gaiadr4.dr3_neighbourhood` | Zuordnung von DR3- zu DR4-Quellen über `dr3_source_id`; enthält `source_id`, `probable_match`, Winkelabstand und Helligkeitsdifferenz; ca. 2,45 Mrd. Zeilen / 137,4 GB, daher unbedingt indexgestützt und in kleinen Batches abfragen |
| `gaiadr4.nss_*` | Nicht-einzelne Sterne, Doppel- und Mehrfachsysteme sowie Orbitalparameter |
| `gaiadr4.vari_*` | Veränderliche Sterne und Klassifikationen, z. B. Cepheiden, RR-Lyrae, Bedeckungsveränderliche |
| `gaiadr4.gaia_exoplanet_candidates` | Gaia-Exoplanetenkandidaten; ausdrücklich als Kandidaten und nicht als bestätigte Planeten kennzeichnen |
| `gaiadr4.interstellar_medium_params` | Zusätzliche Informationen zum interstellaren Medium und zur Staubverteilung |

Die Tabellenbezeichnungen und Spalten sind im Gaia@AIP-DR4-Inventar dokumentiert. Für `gaia_source` sind unter anderem `ra`, `dec`, `parallax`, `parallax_error`, `parallax_over_error`, `pmra`, `pmdec`, `radial_velocity`, `phot_g_mean_mag`, `bp_rp`, `teff`, `mh`, `ruwe` und Qualitätsflags vorhanden. Vor einer Abfrage müssen die Spalten, Einheiten, Qualitätsflags, Verknüpfungsschlüssel und Nutzungsbedingungen aus dem aktuellen Datenmodell ausgelesen werden.

### Vorgeschlagener Pilotumfang

1. **Crossmatch:** Die vorhandenen DR3-Source-IDs aus `near`, `far` und `mc` über `dr3_neighbourhood` auf DR4 abbilden. Nur eindeutige bzw. ausreichend sichere Zuordnungen übernehmen; Mehrfachtreffer und nicht zuordenbare Quellen separat zählen.
2. **Qualitätsprüfung:** DR4-Astrometrie nicht allein anhand einer Helligkeitsgrenze auswählen. Messunsicherheiten, Astrometrie-Qualität, Parallaxe-Signal-Rausch-Verhältnis, RUWE bzw. die DR4-spezifischen Qualitätsindikatoren berücksichtigen.
3. **Kleiner Testausschnitt:** Zunächst einen begrenzten, räumlich repräsentativen Ausschnitt nahe der Sonne und einen Ausschnitt in einer interessanten Sternentstehungsregion abrufen. Umfang zunächst höchstens 50.000–100.000 Quellen.
4. **Dynamik:** Wenn Radialgeschwindigkeit und Eigenbewegung ausreichend zuverlässig vorhanden sind, dreidimensionale Bewegungsvektoren ableiten. Fehlende Radialgeschwindigkeiten nicht künstlich ergänzen; diese Quellen bleiben als 2D-Bewegung gekennzeichnet.
5. **Spezialebenen:** Doppelsterne, Veränderliche und Exoplanetenkandidaten als separate Ebenen behandeln, nicht mit dem normalen Sternbestand vermischen.
6. **Vergleich:** DR3 und DR4 hinsichtlich Position, Parallaxe, Eigenbewegung und photometrischen Parametern vergleichen. Unterschiede sind zunächst Datenrelease-/Modellunterschiede und keine astronomischen Entdeckungen.
7. **VR-Abnahme:** Neue Daten in einem separaten, abschaltbaren Layer integrieren und auf der Quest 3 gegen Startzeit, FPS, Speicher und Stabilität testen.

### Datenzugriff und aktueller Teststatus

Der erste automatisierte Hunt-&-Reffert-Abgleich hat die lokalen Daten erfolgreich gelesen und 338.648 eindeutige Gaia-DR3-IDs im Bestand gefunden. Die anschließende Verbindung zum VizieR-TAP-Endpunkt ist im GitHub-Actions-Lauf nach 120 Sekunden in einen Netzwerk-Timeout gelaufen. Es wurden deshalb keine Katalogdaten geladen und keine Überschneidungszahlen erzeugt. Das ist ein Verfügbarkeitsproblem des Datenzugriffs, kein Ergebnis über die Sternhaufen.

Gaia@AIP weist nach der DR4-Veröffentlichung selbst auf hohe Zugriffslast und mögliche Timeouts hin. Als alternative DR4-Abfragequelle ist der ARI-TAP-Dienst in Heidelberg dokumentiert. Die AIP-Metadatenseiten weisen für die DR4-Katalogtabellen und `dr3_neighbourhood` eine Lizenz CC BY-NC 3.0 IGO aus. Das ist eine nicht-kommerzielle Lizenz: Eine spätere kommerzielle Nutzung der daraus abgeleiteten oder weitergegebenen Daten darf nicht einfach angenommen werden. Vor Veröffentlichung oder Produktivnutzung müssen die ESA-/DPAC-Lizenzbedingungen und die konkrete Nutzungsform rechtlich geprüft werden. Für den VizieR-Abgleich soll als nächster Schritt ein robuster Zugriff mit Wiederholungsversuchen und einem alternativen Katalog-Downloadweg umgesetzt werden; Ergebnisse müssen lokal zwischengespeichert werden.

### Quellen und technische Referenzen

- Gaia@AIP DR4-Katalogübersicht: https://gaia.aip.de/cms/data/gdr4/
- Gaia@AIP Tabelleninventar: https://gaia.aip.de/cms/data/catalogues/
- ARI Heidelberg – DR4 online, TAP und `all_dr_neighbourhood`: https://gaia.ari.uni-heidelberg.de/news.html
- ESA Gaia DR4: https://www.cosmos.esa.int/web/gaia/data-release-4
- Gaia DR4 Archivbeschreibung (arXiv): https://arxiv.org/abs/2612.02808

**Entscheidung:** DR4 wird als vorrangiger Kandidat für die nächste reale Stern-Datenebene aufgenommen. Noch keine DR4-Daten werden in die Anwendung übernommen. Erst werden Datenmodell, Crossmatch-Qualität und ein kleiner Pilotdatensatz geprüft.


**Lizenzhinweis präzisiert:** Gaia@AIP-Metadaten kennzeichnen sowohl `gaiadr4.gaia_source` als auch `gaiadr4.dr3_neighbourhood` mit CC BY-NC 3.0 IGO. Das ist für eine schulische, nicht-kommerzielle Nutzung möglicherweise passend, schließt eine pauschale Freigabe für kommerzielle Verwertung aber aus. Lizenz- und Attributionstext müssen vor einer Veröffentlichung geprüft werden.


### Umgesetzter technischer Schritt: DR3→DR4-Pilot

Das Skript `scripts/gaia_dr4_pilot.py` wurde ergänzt. Es liest die Gaia-IDs aus den vorhandenen Binärdatensätzen `near`, `far` und `mc`, zieht je Datensatz eine deterministische, gleichmäßig über die Datensatzreihenfolge verteilte Stichprobe und fragt die indexierte Spalte `dr3_source_id` in `gaiadr4.dr3_neighbourhood` ab. Über den DR4-`source_id` wird anschließend `gaiadr4.gaia_source` verbunden.

Der Pilot fragt zunächst maximal 300 IDs je Datensatz ab (bis zu 900 unterschiedliche DR3-IDs insgesamt) und exportiert:
- DR3-/DR4-Quellenzuordnung,
- Match-Wahrscheinlichkeit und Winkelabstand,
- DR4-Position, Parallaxe und Unsicherheit,
- Eigenbewegung und Radialgeschwindigkeit,
- G-Helligkeit, BP-RP-Farbe, RUWE,
- Temperatur, Metallizität und GSP-Photometric-Distanz, soweit vorhanden.

Das Skript verändert keine vorhandenen Anwendungsdaten. Die Ausgabe landet ausschließlich im GitHub-Actions-Artefakt `gaia-dr4-crossmatch-pilot`.

Der Workflow wurde um einen **eigenständigen Job `dr4-pilot`** ergänzt. Er läuft parallel zum bisherigen Hunt-&-Reffert-Audit, damit ein VizieR-Timeout den DR4-Pilot nicht blockiert. Die Syntaxprüfung wird vor der Abfrage ausgeführt. Die eigentliche TAP-Abfrage muss durch den Workflow-Lauf noch erfolgreich bestätigt werden.

**Korrektur zur Kataloggröße:** Die aktuelle Gaia@AIP-Metadatenseite weist für `gaiadr4.gaia_source` 2.000.033.276 Zeilen und rund 1,2 TB aus; `gaiadr4.dr3_neighbourhood` umfasst 2.448.832.159 Zeilen und 137,4 GB. Diese Größen sind ein weiterer Grund für den kleinen, indexgestützten Pilot statt eines Bulk-Downloads.

Quellen:
- Gaia@AIP `gaia_source`-Schema: https://gaia.aip.de/metadata/gaiadr4/gaia_source/
- Gaia@AIP `dr3_neighbourhood`-Schema: https://gaia.aip.de/metadata/gaiadr4/dr3_neighbourhood/
- Gaia@AIP TAP-Zugriff: https://gaia.aip.de/tap/
