"""Lee del PDF en qué página quedó cada título y lo guarda en paginas.json. Termina con 0 si ya no cambia nada."""
import json, os, sys
from pypdf import PdfReader
r = PdfReader(sys.argv[1]); paginas = []
def ver(nodos, nivel=1):
    for n in nodos:
        if isinstance(n, list):
            ver(n, nivel + 1)
        elif nivel <= 2:
            paginas.append(r.get_destination_page_number(n) + 1)
ver(r.outline)
antes = json.load(open('paginas.json')) if os.path.exists('paginas.json') else None
json.dump(paginas, open('paginas.json', 'w'))
print(len(paginas), 'títulos,', len(r.pages), 'páginas')
sys.exit(0 if paginas == antes else 1)
