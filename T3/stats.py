import sys
import arena
from game import DIRECTIONS, is_over, new_game, next_head, in_scope, step


def cause(before, after, i):
    """Renvoie pourquoi le serpent i est mort pendant le tour, ou None s'il est vivant."""
    s_avant = before.snakes[i]
    s_apres = after.snakes[i]

    if not s_avant.alive or s_apres.alive:
        return None

    cible = next_head(s_avant, s_apres.direction)

    if not in_scope(cible):
        return "mur"

    if cible in s_avant.body:
        return "lui-même"

    for j in range(len(before.snakes)):
        if j != i and cible in before.snakes[j].body:
            return "l'autre"

    for j in range(len(before.snakes)):
        if j != i:
            cible_autre = next_head(before.snakes[j], after.snakes[j].direction)
            if cible == cible_autre:
                return "tête-contre-tête"

    return None


def simuler_partie(bots, seed):
    etat = new_game(seed, players=len(bots))
    fin_partie = [None] * len(bots)

    while not is_over(etat):
        coups = []
        for idx, b in enumerate(bots):
            coup = b.move(etat, idx)
            if coup not in DIRECTIONS:
                coup = etat.snakes[idx].direction
            coups.append(coup)

        etat_suivant = step(etat, tuple(coups))

        for idx in range(len(bots)):
            if fin_partie[idx] is None:
                res = cause(etat, etat_suivant, idx)
                if res is not None:
                    fin_partie[idx] = res

        etat = etat_suivant

    return fin_partie


def main():
    args = sys.argv[1:]
    n_parties = 40
    liste_bots = [arena.load(nom) for nom in args]

    bilans = []
    for _ in args:
        bilans.append({"mur": 0, "lui-même": 0, "l'autre": 0, "tête-contre-tête": 0})

    for seed in range(n_parties):
        morts = simuler_partie(liste_bots,seed)
        for idx, c in enumerate(morts):
            if c is not None:
                bilans[idx][c] += 1

    for idx, nom in enumerate(args):
        b = bilans[idx]
        fin = f" (sur {n_parties} parties)" if idx == 0 else ""
        print(
            f"{nom} : {b['mur']} mur, {b['lui-même']} lui-même, "
            f"{b['l\'autre']} l'autre, {b['tête-contre-tête']} tête-contre-tête{fin}"
        )


if __name__ == "__main__":
    main()