#!/usr/bin/env bash
set -euo pipefail

GH_BIN="${GH_BIN:-gh}"
REPO="${REPO:-Totalstoned/Fabelbattler-android}"
WORKFLOW="${WORKFLOW:-build-apk.yml}"
OUT_DIR="${PROJECT_APK_DIR:-/root/projects/FABELBATTLER}"

# Standard: nur den GitHub-Lauf und den Artifact-Namen ausgeben. Die APK liegt
# auf GitHub; ein lokaler Download passiert nur auf ausdruecklichen Wunsch
# (`--download` oder DOWNLOAD_APK=1).
RUN_ID=""
DOWNLOAD="${DOWNLOAD_APK:-0}"
for arg in "$@"; do
  case "$arg" in
    --download) DOWNLOAD=1 ;;
    *) RUN_ID="$arg" ;;
  esac
done
case "$DOWNLOAD" in
  1|true|yes) DOWNLOAD=1 ;;
  *) DOWNLOAD=0 ;;
esac

if [ -z "$RUN_ID" ]; then
  RUN_ID="$($GH_BIN run list --repo "$REPO" --workflow "$WORKFLOW" --status success --limit 1 --json databaseId --jq '.[0].databaseId')"
fi

if [ -z "$RUN_ID" ]; then
  echo "Kein erfolgreicher APK-Build gefunden" >&2
  exit 1
fi

ARTIFACT="$($GH_BIN api "repos/$REPO/actions/runs/$RUN_ID/artifacts" --jq '[.artifacts[] | select(.name | test("^[0-9]+[.][0-9]+[.][0-9]+[.]apk$"))][0].name // empty' | python3 -c 'import sys; print(sys.stdin.readline().strip())')"

if [ -z "$ARTIFACT" ]; then
  echo "Kein versionsbenannter APK-Artifact (1.00.1.apk) gefunden" >&2
  exit 1
fi

RUN_URL="https://github.com/$REPO/actions/runs/$RUN_ID"
if [ "$DOWNLOAD" -eq 0 ]; then
  echo "APK auf GitHub: $RUN_URL ($ARTIFACT)"
  exit 0
fi

# Optionaler lokaler Download: nur die aktuelle Version behalten, keine
# Versionssammlung. Referenz-APKs (andere Namen) bleiben unberuehrt.
prune_old() {
  python3 - "$OUT_DIR" "$1" <<'PY'
import pathlib, re, sys
out = pathlib.Path(sys.argv[1])
keep = sys.argv[2]
pattern = re.compile(r'^\d+\.\d+\.\d+\.apk$')
for p in sorted(out.glob('*.apk')):
    if pattern.fullmatch(p.name) and p.name != keep:
        p.unlink()
        print('entfernt alte APK: ' + p.name)
PY
}

TARGET="$OUT_DIR/$ARTIFACT"
if [ -e "$TARGET" ]; then
  prune_old "$ARTIFACT"
  echo "$TARGET"
  exit 0
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

if ! $GH_BIN run download "$RUN_ID" --repo "$REPO" -n "$ARTIFACT" -D "$TMP_DIR"; then
  echo "Download von Lauf $RUN_ID fehlgeschlagen" >&2
  exit 1
fi

FILE="$(python3 - "$TMP_DIR" <<'PY'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
matches = [p for p in root.rglob('*.apk') if p.is_file()]
print(matches[0] if matches else '')
PY
)"

if [ -z "$FILE" ]; then
  echo "APK-Datei nicht im Artifact gefunden" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
cp "$FILE" "$TARGET"
prune_old "$ARTIFACT"
echo "$TARGET"
