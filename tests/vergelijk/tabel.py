#!/usr/bin/python3
"""tabel.py LEOPARD.tsv ANODIZED.tsv: the two results side by side.
Middle value of the rounds. A winner only when the difference is larger than
5% and larger than the spread of the rounds; otherwise "gelijk"."""
import sys
from statistics import median

NAAM = {  # name -> what the owner reads
    'rust-processor': 'Processor in rust', 'rust-geheugen': 'Geheugen in rust (elk systeem telt anders)',
    'rekenen-geheel': 'Rekenen, hele getallen, 1 kern', 'rekenen-twee': 'Rekenen, hele getallen, 2 kernen',
    'rekenen-komma': 'Rekenen met komma', 'rekenen-altivec': 'Rekenen met AltiVec',
    'geheugen-kopie': 'Geheugen kopiëren', 'programma-start': 'Klein programma starten', 'bericht': 'Bericht tussen programma\'s',
    'inpakken-gzip': 'Inpakken (gzip)', 'uitpakken-gzip': 'Uitpakken (gzip)', 'inpakken-bzip2': 'Inpakken (bzip2)', 'uitpakken-bzip2': 'Uitpakken (bzip2)',
    'map-kopieren': 'Map kopiëren', 'tekst-sorteren': 'Tekst sorteren',
    'bestand-maken': 'Kleine bestanden maken', 'bestand-bekijken': 'Kleine bestanden opzoeken', 'bestand-lezen': 'Kleine bestanden lezen', 'bestand-wissen': 'Kleine bestanden wissen',
    'schijf-schrijven': 'Schijf schrijven (zegt iets over de ssd)', 'schijf-lezen': 'Schijf lezen (zegt iets over de ssd)',
    'web-rekenen': 'Browser: rekenen', 'web-komma': 'Browser: rekenen met komma', 'web-tekst': 'Browser: tekst', 'web-lijsten': 'Browser: lijsten',
    'web-pagina': 'Browser: grote pagina opbouwen', 'web-tekenen': 'Browser: tekenen', 'web-schuiven': 'Browser: door een pagina schuiven', 'web-schuiven-hapering': 'Browser: langste hapering bij schuiven',
    'geheugen-vrij': 'Geheugen over voor je programma\'s'}


def lees(f):
    w = {}
    for r in open(f, encoding='utf-8', errors='replace'):
        d = r.rstrip('\n').split('\t')
        if r.startswith('#') or len(d) != 5:
            continue
        w.setdefault(d[1], ([], d[3], d[4]))[0].append(float(d[2]))
    return w


def getal(v):
    return ('%.0f' if v >= 100 else '%.1f' if v >= 10 else '%.2f') % v


def main():
    a, b = lees(sys.argv[1]), lees(sys.argv[2])
    if not a or not b:
        sys.exit('no measurements in ' + (sys.argv[1] if not a else sys.argv[2]))
    print('| | Leopard | AnodizedOS | Sneller of zuiniger |\n|---|---|---|---|')
    telling = {'Leopard': 0, 'AnodizedOS': 0, 'gelijk': 0}
    for n, tekst in NAAM.items():
        if n not in a or n not in b:
            if n in a or n in b:
                print(f'| {tekst} | {"ja" if n in a else "niet gemeten"} | {"ja" if n in b else "niet gemeten"} | |')
            continue
        (x, e, beter), (y, _, _) = a[n], b[n]
        p, q = median(x), median(y)
        if beter == '-':
            wie = '–'
        else:
            spreiding = max((max(v) - min(v)) / median(v) if median(v) else 0 for v in (x, y))
            groot, klein = max(p, q), min(p, q)
            verschil = (groot / klein - 1) if klein > 0 else 9.99
            if verschil <= max(0.05, spreiding):
                wie = 'gelijk'
            else:
                wie = 'AnodizedOS' if (q > p) == (beter == 'hoog') else 'Leopard'
            telling[wie] += 1
            if wie != 'gelijk':
                wie += f' ({groot / klein:.1f}×)' if verschil >= 1 else f' ({verschil * 100:.0f}%)'
        print(f'| {tekst} | {getal(p)} {e} | {getal(q)} {e} | {wie} |')
    print('\n' + ', '.join(f'{k}: {v}' for k, v in telling.items()))


if __name__ == '__main__':
    main()
