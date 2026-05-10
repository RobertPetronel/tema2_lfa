from collections import defaultdict
from itertools import product

def uniune_regex(a, b):
    if not a:
        return b
    if not b:
        return a
    if a == b:
        return a
    return f"({a}|{b})"

def concat_regex(a, b):
    if not a or not b:
        return None
    if a == "_":
        return b
    if b == "_":
        return a
    return f"{a}{b}"

def stelare_regex(a):
    if not a or a == "_":
        return "_"
    return f"({a})*"

class LNFA:
    def __init__(self, stari, alfabet, tranzitii, start, final):
        self.stari = set(stari)
        self.alfabet = set(alfabet)
        self.tranzitii = tranzitii
        self.start = start
        self.final = set(final)

def citire():
    with open("ex1.in") as f:
        lines = f.read().strip().splitlines()
    
    states = lines[1].split()
    alphabet = list(lines[2].strip())
    transitions = {}

    for line in lines[4:-3]:
        parts = line.split()
        if len(parts) < 3:
            src, dst, sym = parts[0], parts[1], None
        else:
            src, dst, sym = parts[0], parts[1], parts[2]
        if (src, sym) not in transitions:
            transitions[(src, sym)] = set()
        transitions[(src, sym)].add(dst)

    start = lines[-3].strip()
    final = lines[-1].split()

    return states, alphabet, transitions, start, final

def nfa_to_regex(nfa):

    new_start = "NEW_START"
    new_final = "NEW_FINAL"

    stari = set(nfa.stari)
    stari.add(new_start)
    stari.add(new_final)

    # regex transitions
    trans = {}

    # copy original transitions
    for (src, sym), dsts in nfa.tranzitii.items():
        label = sym if sym is not None else "_"

        for dst in dsts:
            trans[(src, dst)] = uniune_regex(
                trans.get((src, dst)),
                label
            )

    # new start ε-> old start
    trans[(new_start, nfa.start)] = "_"

    # old finals ε-> new final
    for f in nfa.final:
        trans[(f, new_final)] = uniune_regex(
            trans.get((f, new_final)),
            "_"
        )

    # eliminate states
    eliminare_stari = [
        s for s in stari
        if s not in (new_start, new_final)
    ]

    for k in eliminare_stari:

        loop = trans.get((k, k))
        loop_star = stelare_regex(loop) if loop else "_"

        iesind = [
            i for i in stari
            if (i, k) in trans and i != k
        ]

        intrand = [
            j for j in stari
            if (k, j) in trans and j != k
        ]

        for i, j in product(iesind, intrand):

            rik = trans.get((i, k))
            rkj = trans.get((k, j))

            new_expr = concat_regex(
                concat_regex(rik, loop_star),
                rkj
            )

            trans[(i, j)] = uniune_regex(
                trans.get((i, j)),
                new_expr
            )

        # remove transitions involving k
        for key in list(trans.keys()):
            if k in key:
                del trans[key]

        stari.remove(k)

    return trans.get((new_start, new_final), "_")

states, alphabet, transitions, start, final = citire()

nfa = LNFA(states, alphabet, transitions, start, final)

g = open("ex2.out", "w")
g.write(nfa_to_regex(nfa))
g.close()
#print(nfa_to_regex(nfa))