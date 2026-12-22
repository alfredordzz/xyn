#!/bin/sh
# Arma «La lengua común» en PDF. La primera vuelta da las páginas de cada título; la segunda escribe el contenido con ellas.
# Pide node con docx, LibreOffice y pypdf. SOFFICE puede apuntar a otro lanzador.
set -e
cd "$(dirname "$0")"
V=v20
DOCX="La lengua comun - lenguajes de programacion ($V).docx"
: "${NODE_PATH:=$(npm root -g)}"; export NODE_PATH
rm -f paginas.json
for vuelta in 1 2 3; do
  node build.js
  ${SOFFICE:-soffice} --headless --convert-to pdf "$DOCX" >/dev/null 2>&1
  python3 paginas.py "${DOCX%.docx}.pdf" && break
done
mv "${DOCX%.docx}.pdf" "../La lengua común - lenguajes de programación ($V).pdf"
rm -f "$DOCX" paginas.json
