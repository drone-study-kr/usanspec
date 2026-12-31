set -e
cd "$(dirname "$0")"
python3 patch.py ../../a.fmt.js ../../dem.b64 engine.js
npx esbuild engine.js --minify --charset=utf8 --target=es2021 --outfile=engine.min.js --log-level=error
python3 inject.py
