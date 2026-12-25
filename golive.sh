#!/bin/bash
# Aufruf: golive.sh <app> [zurueck]   – bringt eine vorbereitete VR-App live bzw. nimmt sie zurück.
# Braucht Klone: $MW (libertasperveritas/milkyway) und $SITE (libertasperveritas.github.io), beide mit Push-Recht.
# Gesperrte Apps (Rechte offen) nur mit FREIGABE=1, nachdem Uwe das ausdrücklich entschieden hat.
set -euo pipefail
APP=$1; MODE=${2:-live}; MW=${MW:-/home/user/milkyway}; SITE=${SITE:-/home/user/site}
L=$(cd "$(dirname "$0")" && pwd); DIR=$APP; PKG=$APP; HELD=0
case $APP in
  drehstrommotor-werkstatt) PKG=motorwerkstatt;;
  fraesmaschine|schweissen|radwechsel) ;;
  motor-explosion) DIR=drehstrommotor-explosion; PKG=;;
  getriebe-mt123) PKG=getriebemt123; HELD=1;;
  schneckengetriebe) HELD=1; FREIGABE=1;;   # liegt nur hier im Ordner; Rechte geklärt (eigene Modelle, v0.7)
  *) echo "Unbekannte App: $APP"; exit 1;;
esac
cd "$MW"
git fetch -q --depth=1 origin +refs/heads/gh-pages:refs/remotes/origin/gh-pages
W=$(mktemp -d); git worktree add -q --detach "$W" origin/gh-pages
trap 'cd "$MW"; git worktree remove --force "$W"' EXIT
if [ "$MODE" = zurueck ]; then
  git fetch -q --depth=1 origin +refs/heads/sicherung/vor-$APP:refs/remotes/origin/sicherung/vor-$APP
  cd "$W"; git rm -rq --ignore-unmatch "$DIR"; rm -rf "$DIR"
  if git cat-file -e origin/sicherung/vor-$APP:$DIR 2>/dev/null; then git checkout -q origin/sicherung/vor-$APP -- "$DIR"; fi
  git commit -qm "$APP zurückgenommen"; git push -q origin HEAD:gh-pages; echo "Zurückgenommen: $DIR"; exit 0
fi
[ $HELD = 0 ] || [ "${FREIGABE:-0}" = 1 ] || { echo "$APP ist gesperrt (Rechte offen). Erst Uwes ausdrückliche Entscheidung, dann FREIGABE=1."; exit 2; }
if [ $HELD = 0 ]; then
  git fetch -q --depth=2 origin +refs/heads/bereit/$APP:refs/remotes/origin/bereit/$APP
  # Abbruch, falls sich der Zielordner seit der Vorbereitung live geändert hat
  A=$(git rev-parse -q --verify origin/bereit/$APP~1:$DIR || echo neu); B=$(git rev-parse -q --verify origin/gh-pages:$DIR || echo neu)
  [ "$A" = "$B" ] || { echo "Stopp: $DIR wurde live inzwischen geändert. Bitte erst abgleichen."; exit 3; }
fi
git push -q -f origin origin/gh-pages:refs/heads/sicherung/vor-$APP
cd "$W"
if [ $HELD = 0 ]; then git checkout -q origin/bereit/$APP -- "$DIR"; else mkdir -p "$DIR"; cp -r "$L/$APP/." "$DIR/"; fi
git add "$DIR"; git commit -qm "$APP live"; git push -q origin HEAD:gh-pages
echo "Live in 1-2 Min: https://libertasperveritas.github.io/milkyway/$DIR/"
# APK-Verknüpfung (Digital Asset Links), damit die APK ohne Adressleiste startet
if [ -n "$PKG" ]; then
  cd "$SITE"; git pull -q
  python3 - "io.github.libertasperveritas.$PKG" <<'P'
import json,sys
FP="F1:FC:7D:B5:DF:45:75:44:B9:80:1D:23:89:D8:FE:95:2F:04:7A:0B:8B:32:FD:30:BF:EB:56:80:EE:6B:FE:83"
for f in ['.well-known/assetlinks.json','assetlinks.json']:
    d=json.load(open(f))
    if not any(x['target']['package_name']==sys.argv[1] for x in d):
        d.append({"relation":["delegate_permission/common.handle_all_urls"],"target":{"namespace":"android_app","package_name":sys.argv[1],"sha256_cert_fingerprints":[FP]}})
        json.dump(d,open(f,'w'),indent=2)
P
  git diff --quiet || { git commit -qam "assetlinks: $APP"; git push -q; }
fi
