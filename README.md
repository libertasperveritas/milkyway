# Livegang VR-Apps (vorbereitet am 25.12.2026)

Auf Zuruf „<Projekt> live“: `bash golive.sh <app>` (braucht Klone von milkyway und libertasperveritas.github.io, siehe Kopf im Skript).
Zurück: `bash golive.sh <app> zurueck`. Vor jedem Livegang legt das Skript `sicherung/vor-<app>` an.

| Zuruf | app | Stand | Adresse (milkyway/…) | GitHub |
|---|---|---|---|---|
| Drehstrommotor-Werkstatt | drehstrommotor-werkstatt | v2.1 | drehstrommotor-werkstatt/ | bereit/drehstrommotor-werkstatt |
| Motor-Explosion (gebackene Halle) | motor-explosion | v1.4 | drehstrommotor-explosion/ (ersetzt Live v0.9) | bereit/motor-explosion |
| Fräsmaschine | fraesmaschine | v0.3 | fraesmaschine/ | bereit/fraesmaschine |
| Schweißübung | schweissen | v0.9 | schweissen/ | bereit/schweissen |
| Radwechsel | radwechsel | v0.2 | radwechsel/ | bereit/radwechsel |
| Getriebe MT 123 | getriebe-mt123 | v0.11 | getriebe-mt123/ | GESPERRT, nur hier im Ordner (GUNT-Rechte) |
| Schneckengetriebe | schneckengetriebe | v0.7 | schneckengetriebe/ | liegt nur hier im Ordner, alle Teile eigene Modelle; bereit |

APKs (Version 1.0, versionCode 1): apk/ ; TWA-Projekte: milkyway-Branches apk-<app>. Seiten-Updates brauchen keine neue APK.
Signierschlüssel: schluessel/ (NIE nach GitHub). SHA-256 F1:FC:7D:B5:…:FE:83. Signieren: zipalign -p 4, apksigner sign --ks ... --ks-pass file:passwort.txt.
APK ist auch in <app>/ auf der Live-Seite (außer Motor-Explosion: vorhandene APK bleibt).
