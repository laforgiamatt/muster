#!/bin/sh
set -eu
cd "$(dirname "$0")"
test -f ../../dist/index.html || { echo 'Build the mobile client first with python3 mobile/build.py from the project root.'; exit 1; }
npm ci --no-audit --no-fund
node bundle-local.js
mkdir -p runtime
cp package.json package-lock.json runtime/
(cd runtime && npm ci --omit=dev --no-audit --no-fund)
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
files=['START-HERE.md','Dockerfile','.dockerignore','atlas.yaml','compose.yaml','package.json','local-bundle.js','local.js','server.js','local/schema.sql']
with ZipFile('Muster-Local.zip','w',ZIP_DEFLATED) as out:
 for f in files:out.write(f,'Muster-Local/'+f)
 for p in Path('runtime/node_modules').rglob('*'):
  if p.is_file():out.write(p,'Muster-Local/'+str(p))
 for p in Path('../../dist').iterdir():
  if p.is_file() and p.name!='Muster-Local.zip' and not p.name.startswith('.') and p.suffix in ('.js','.webmanifest','.zip','.png','.jpg','.webp','.ttf','.woff2','.txt','.html','.json','.pdf'):
   if p.suffix=='.zip' and p.name not in ('engine.zip','print-fonts.zip','reportlab.zip'):continue
   out.write(p,'Muster-Local/public/'+p.name)
PY
