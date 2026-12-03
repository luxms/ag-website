#!/usr/bin/env bash
# Build standalone Russian documentation for static hosting and gateway /ui/docs/.
set -euo pipefail
cd "$(dirname "$0")/.."

bundle_dir="${BUNDLE_DIR:-out/bundles}"
bundle_base="${BUNDLE_BASE_PATH:-/ui/docs/}"
version="$(python3 -c 'import json; print(json.load(open("translation/source.json"))["product_release"].removeprefix("v"))')"
name="agentgateway-${version}-ru"
site_dir="out/bundle-site-${version}"
mkdir -p "$bundle_dir"

python3 scripts/update-russian-progress.py
make build
python3 scripts/check-russian-scope.py public
python3 scripts/check-russian-translation.py public --strict
hugo --gc --minify --enableGitInfo=false --baseURL "$bundle_base" \
  --destination "$site_dir" --cleanDestinationDir
python3 scripts/check-mounted-site.py "$site_dir" --base-path "$bundle_base"

python3 - "$site_dir" "$bundle_base" <<'PY'
import json
from pathlib import Path
import sys
source = json.loads(Path('translation/source.json').read_text())
source.update(base_path=sys.argv[2], entrypoint='docs/standalone/latest/',
              distribution='Dranik', publication='Russian standalone online documentation')
Path(sys.argv[1], 'documentation-version.json').write_text(
    json.dumps(source, ensure_ascii=False, indent=2) + '\n')
PY

# AGWDOCS1 pack builder is copied from luxms/agentgateway, commit 903b12bdd.
# This Python code packages the online site; it is not part of PDF generation.
python3 scripts/build-docs-bundle.py "$site_dir" "$bundle_dir/$name.pack" \
  --version "dranik-$version-ru" --entrypoint docs/standalone/latest/
COPYFILE_DISABLE=1 tar -C "$site_dir" -cf - . | gzip -9n > "$bundle_dir/$name.tgz"
python3 scripts/check-online-bundle.py "$site_dir" "$bundle_dir/$name.pack" "$bundle_dir/$name.tgz"
python3 - "$bundle_dir" "$site_dir" "$name" "$bundle_base" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
directory, site = Path(sys.argv[1]), Path(sys.argv[2])
name, mount = sys.argv[3:]
source = json.loads(Path('translation/source.json').read_text())
files = [p for p in site.rglob('*') if p.is_file()]
manifest = dict(source=source, base_path=mount, entrypoint='docs/standalone/latest/',
                files=len(files), uncompressed_bytes=sum(p.stat().st_size for p in files), artifacts=[])
for extension in ('pack', 'tgz'):
    path = directory / f'{name}.{extension}'
    manifest['artifacts'].append(dict(file=path.name, bytes=path.stat().st_size,
                                      sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
output = directory / f'{name}.json'
output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(manifest, ensure_ascii=False, indent=2))
PY
