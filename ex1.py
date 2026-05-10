from collections import defaultdict

class LNFA:
    def __init__(self, stari, alfabet, tranzitii, start, final):
        self.stari = set(stari)
        self.alfabet = set(alfabet)
        self.tranzitii = tranzitii
        self.start = start
        self.final = set(final)

class DFA:
    def __init__(self, stari, alfabet, tranzitii, start, final):
        self.stari = list(stari)
        self.alfabet = set(alfabet)
        self.tranzitii = tranzitii
        self.start = start
        self.final = final

def inchidere(nfa, stari):
    closure = set(stari)
    stack = list(stari)

    while stack:
        state = stack.pop()
        for next_state in nfa.tranzitii.get((state, None), set()):
            if next_state not in closure:
                closure.add(next_state)
                stack.append(next_state)

    return closure

def constructie(nfa):
    start = frozenset(inchidere(nfa, [nfa.start]))

    dfa_states = {start}
    transitions = {}
    worklist = [start]

    while worklist:
        current = worklist.pop()

        for symbol in nfa.alfabet:
            next_states = set()

            for s in current:
                next_states |= nfa.tranzitii.get((s, symbol), set())

            next_states = frozenset(inchidere(nfa, next_states))

            transitions[(current, symbol)] = next_states

            if next_states not in dfa_states:
                dfa_states.add(next_states)
                worklist.append(next_states)

    final_states = {s for s in dfa_states if s & nfa.final}

    return DFA(dfa_states, nfa.alfabet, transitions, start, final_states)

def minimizare(dfa):
    set_final = set(dfa.final)
    set_nefinal = set(dfa.stari) - set_final

    partitii = [set_final, set_nefinal]

    def get_block_index(stare, parti):
        for i, block in enumerate(parti):
            if stare in block:
                return i
        return -1

    def refine(parti):
        parti_noi = []

        for block in partitii:
            grupuri = defaultdict(set)

            for stare in block:
                signature = tuple(
                    get_block_index(dfa.tranzitii.get((stare, sym), None), parti)
                    for sym in dfa.alfabet
                )
                grupuri[signature].add(stare)

            parti_noi.extend(grupuri.values())

        return parti_noi

    while True:
        parti_noi = refine(partitii)
        if set(map(frozenset, parti_noi)) == set(map(frozenset, partitii)):
            break
        partitii = parti_noi

    # build new transitions
    new_transitions = {}

    for block in partitii:
        repr_state = next(iter(block))

        for sym in dfa.alfabet:
            dest = dfa.tranzitii.get((repr_state, sym), None)
            if dest is None:
                continue
            dest_block = next(b for b in partitii if dest in b)
            new_transitions[(frozenset(block), sym)] = frozenset(dest_block)

    start_block = next(b for b in partitii if dfa.start in b)
    final_blocks = [b for b in partitii if b & dfa.final]

    return DFA(partitii, dfa.alfabet, new_transitions, start_block, final_blocks)

def format_state(state):
    return "{" + ",".join(sorted(state)) + "}"

def format_block(block):
    return "{" + ", ".join(format_state(s) for s in block) + "}"

def string_dfa(dfa):
    rez = "States:\n"

    for i, s in enumerate(dfa.stari):
        rez += f"D{i}: {format_block(s)}\n"

    rez += "\nStart:\n"
    rez += format_block(dfa.start) + "\n"

    rez += "\nFinals:\n"
    for f in dfa.final:
        rez += format_block(f) + "\n"

    rez += "\nTransitions:\n"
    for (state, sym), dest in sorted(
        dfa.tranzitii.items(),
        key=lambda x: (sorted(next(iter(x[0][0]))), x[0][1])
    ):
        rez += (
            f"{format_block(state)} "
            f"--{sym}--> "
            f"{format_block(dest)}\n"
        )

    return rez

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

states, alphabet, transitions, start, final = citire()

nfa = LNFA(states, alphabet, transitions, start, final)
dfa = constructie(nfa)
min_dfa = minimizare(dfa)

g = open("ex1.out", "w")
g.write(string_dfa(min_dfa))
g.close()