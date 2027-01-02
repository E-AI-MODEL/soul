# opzetten.sh WERKMAP   een losse checkout van main met de proef erin; raakt de site en deze branch niet
set -e
hier=$(cd "$(dirname "$0")" && pwd); cd "$hier"
git worktree add --detach "$1" origin/main
cd "$1/world3d"
npm ci --ignore-scripts --no-audit --no-fund
cat "$hier/materials-erbij.ts" >> src/materials.ts
cp "$hier/proef.ts" src/proef.ts
npx esbuild src/proef.ts --bundle --minify --format=iife --target=es2020 --outfile=../source/public/assets/wereld/proef.js
