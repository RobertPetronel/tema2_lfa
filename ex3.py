from collections import defaultdict
from itertools import product

class GRAMATICA:
    def __init__(self, neterminalele, terminale, productii, start):
        self.neterminalele = set(neterminalele)
        self.terminale = set(terminale)
        self.productii = productii
        self.start = start

def citire_gramatica():
    with open("ex3.in") as f:
        lines = f.read().strip().splitlines()
    
    neterminalele = lines[1].split()
    terminale = list(lines[2].strip())
    productii = defaultdict(list)

    for line in lines[4:-2]:
        src, dst = line.split("->")
        src = src.strip()
        dst = dst.strip()
        productii[src].append(dst)

    start = lines[-2].strip()
    lungime = int(lines[-1].strip())

    return neterminalele, terminale, productii, start, lungime

def genereaza_cuvinte(gramatica, lungime):
    rezultate = set()
    def recursiv(sentential):
        terminale_count = sum(
            1 for c in sentential
            if c in gramatica.terminale
        )
        if terminale_count > lungime:
            return
        if all(c in gramatica.terminale for c in sentential):
            rezultate.add(sentential)

        for i, c in enumerate(sentential):
            if c in gramatica.neterminalele:
                for prod in gramatica.productii[c]:
                    nou = (
                        sentential[:i] +
                        prod +
                        sentential[i+1:]
                    )
                    recursiv(nou)
                return
    recursiv(gramatica.start)
    return rezultate

neterminale, terminale, productii, start, lungime = citire_gramatica()
gramatica = GRAMATICA(neterminale, terminale, productii, start)
cuvinte = genereaza_cuvinte(gramatica, lungime)

g = open("ex3.out", "w")
for cuvant in sorted(cuvinte):
    g.write(cuvant + "\n")
g.close()