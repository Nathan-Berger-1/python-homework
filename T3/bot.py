"""T3 – bot.py : corrigé commenté (étapes 4 à 7). C'est le bot `référence` du tournoi.

Lis-le de haut en bas, l'énoncé à côté. Deux idées :

1. ESSAYER au lieu de recalculer les règles : safe_moves et sure_moves ne savent
   rien des murs ni des corps, elles appellent `step` et regardent si ton serpent
   est vivant après. Ça n'est possible que parce que `step` est pure ;
2. le PARCOURS EN LARGEUR : une file (deque), qui sort les cases dans l'ordre de
   leur distance ; une case reçoit sa distance la première fois qu'on la voit.

L'arène appelle move(state, me) à chaque tour ; `me` est l'indice de ton serpent
dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
    snake = state.snakes[me]
    safe = []
    for d in DIRECTIONS:
        if is_reverse(d, snake.direction):
            continue  # step le refuserait : ce coup reviendrait à aller tout droit
        # Tout le monde va tout droit, sauf moi qui essaie d. On construit une liste
        # (modifiable), et step reçoit un tuple : un tuple se compare, se hashe…
        # (on y revient en S4, avec @cache).
        moves = [s.direction for s in state.snakes]
        moves[me] = d
        if step(state, tuple(moves)).snakes[me].alive:
            safe.append(d)
    return safe


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre."""
    if len(state.snakes) == 1:
        return safe_moves(state, me)
    other = 1 - me  # 0 → 1, 1 → 0
    sure = []
    for d in safe_moves(state, me):
        survives = True
        # Supposer le pire : l'autre essaie ses 4 directions (un demi-tour est refusé
        # par step, il revient à aller tout droit). d est sûre s'il n'y a AUCUNE réponse
        # qui me tue.
        for e in DIRECTIONS:
            moves = [d, d]
            moves[other] = e
            if not step(state, tuple(moves)).snakes[me].alive:
                survives = False
        if survives:
            sure.append(d)
    return sure


def neighbours(state: State, tile: Tile) -> list[tuple[Direction, Tile]]:
    """Les cases libres voisines de `tile`, avec la direction pour y aller."""
    # Un ensemble : `nxt not in obstacles` est immédiat, alors que dans une liste,
    # Python compare case par case. ⚠️ Recalculé à chaque appel, donc pour chaque
    # case visitée par le parcours : c'est lent (l'indice du bonus 5).
    obstacles = {t for snake in state.snakes for t in snake.body}
    result = []
    for d in DIRECTIONS:
        nxt = (tile[0] + d[0], tile[1] + d[1])
        if in_scope(nxt) and nxt not in obstacles:
            result.append((d, nxt))
    return result


def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur)."""
    dist = {start: 0}  # vu = a une distance : pas besoin d'un ensemble `visited` à part
    queue = deque([start])
    while queue:
        tile = queue.popleft()  # la plus ancienne : popleft est immédiat, list.pop(0) ne l'est pas
        for _, nxt in neighbours(state, tile):
            # Le test AVANT d'ajouter à la file : sinon une case entre plusieurs fois
            # dans la file, et le parcours devient très lent.
            if nxt not in dist:
                dist[nxt] = dist[tile] + 1
                queue.append(nxt)
    return dist


def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de `start` à `goal`, ou None."""
    first = {start: None}
    queue = deque([start])
    while queue:
        tile = queue.popleft()
        if tile == goal:
            return first[tile]
        for d, nxt in neighbours(state, tile):
            if nxt not in first:
                # Les voisines du départ retiennent la direction qui y va ; les autres
                # héritent de la case d'où on les a vues : c'est le PREMIER pas du chemin.
                first[nxt] = d if tile == start else first[tile]
                queue.append(nxt)
    return None


def move(state: State, me: int) -> Direction:
    snake = state.snakes[me]
    safe = sure_moves(state, me)
    # `if not safe` : une liste vide est fausse. Pas besoin de `len(safe) == 0`,
    # ni de `safe != []`. On en reparle en S4, avec `or`.
    if not safe:
        safe = safe_moves(state, me)  # rien de sûr : on parie que l'autre va tout droit
    d = first_step(state, snake.head(), state.fruit)
    if d in safe:
        return d
    if safe:
        return safe[0]
    return snake.direction  # perdu d'avance
