#!/usr/bin/env bash
# Signed release AAB on the VPS, from a clean copy of a git ref.
#
#   tool/release/build_vps.sh [ref]        # default: HEAD of this checkout
#
# Inputs that never go in git, kept on the VPS:
#   ~/.config/word-wizard-release/key.properties + word-wizard-upload.jks (upload key, mode 0700 dir)
#   ~/sdk/assets/word-wizard/dictionary.db (the ~470 MB bundled dictionary)
# Output: ~/workspace/builds/word-wizard/word-wizard-<version>-<sha>.aab, after checking it is
# signed with the upload key Play expects (SHA-256 13:8D:…:F4:C1).
set -euo pipefail
ref=${1:-HEAD}
repo=$(cd "$(dirname "$0")/../.." && pwd)
secrets=$HOME/.config/word-wizard-release
dict=$HOME/sdk/assets/word-wizard/dictionary.db
out=$HOME/workspace/builds/word-wizard
expect=13:8D:6E:95:2B:5E:0C:0A:B6:32:0A:B9:DF:95:C0:BF:00:F3:89:CF:F9:48:C9:3A:00:5E:26:68:BC:CE:F4:C1
for f in "$secrets/key.properties" "$secrets/word-wizard-upload.jks" "$dict"; do
  [[ -f $f ]] || { echo "missing $f" >&2; exit 1; }
done
source "$HOME/sdk/env.sh" >/dev/null 2>&1

sha=$(git -C "$repo" rev-parse --short "$ref")
work=$HOME/sdk/builds/word-wizard-release
rm -rf "$work" && mkdir -p "$work"
git -C "$repo" archive "$ref" | tar -x -C "$work"
mkdir -p "$work/assets/db" && cp "$dict" "$work/assets/db/dictionary.db"
# key.properties from the Mac names a Mac path; point it at the VPS copy.
sed "s#^storeFile=.*#storeFile=$secrets/word-wizard-upload.jks#" "$secrets/key.properties" > "$work/android/key.properties"
chmod 600 "$work/android/key.properties"
# The copy holds the keystore passwords: remove it however the build ends,
# and stop Gradle's daemon (it holds ~2 GB on this 8 GB machine).
cleanup() { rm -f "$work/android/key.properties"; (cd "$work/android" && ./gradlew --stop >/dev/null 2>&1) || true; }
trap cleanup EXIT

cd "$work"
flutter pub get >/dev/null
dart run build_runner build --delete-conflicting-outputs >/dev/null
# The first full compile can run out of memory here; one retry clears it.
flutter build appbundle --release || { echo "build failed; retrying once" >&2; flutter build appbundle --release; }
version=$(grep -m1 '^version:' pubspec.yaml | awk '{print $2}' | tr '+' '-')
aab=build/app/outputs/bundle/release/app-release.aab

# Refuse to hand over anything Play would reject.
got=$(python3 - "$aab" <<'PY'
import sys, zipfile, subprocess
z = zipfile.ZipFile(sys.argv[1])
cert = next(n for n in z.namelist() if n.startswith('META-INF/') and n.endswith(('.RSA', '.EC', '.DSA')))
out = subprocess.run(['keytool', '-printcert'], input=z.read(cert), capture_output=True).stdout.decode()
print(next(l.split(': ', 1)[1].strip() for l in out.splitlines() if 'SHA256:' in l))
PY
)
[[ $got == "$expect" ]] || { echo "signed with $got, expected the upload key $expect" >&2; exit 1; }

mkdir -p "$out"
dest=$out/word-wizard-$version-$sha.aab
cp "$aab" "$dest"
echo "ok: $dest ($(du -h "$dest" | cut -f1)), signed with the upload key"
