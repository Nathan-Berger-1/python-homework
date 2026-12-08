"""T3 – game.py : corrigé commenté (étapes 1 à 3).

Lis-le de haut en bas, l'énoncé à côté. Tout le fichier sert une seule idée de
la séance 3 : l'état de la partie est une VALEUR. `step` ne modifie rien ; elle
reçoit l'état et les coups du tour, et renvoie l'état suivant. C'est ce qui permet
à ton bot d'essayer un coup (safe_moves, sure_moves) sans toucher à la vraie partie.

Ce fichier n'importe pas pygame : les tests, ton bot et l'arène du tournoi
l'importent sans ouvrir de fenêtre. L'affichage vit dans render.py.
"""

import random
from dataclasses import dataclass

# Le plateau : X × Y cases.
X, Y = 20, 20
MAX_TURNS = 500  # au-delà, la partie s'arrête : le plus long gagne

Tile = tuple[int, int]
Direction = tuple[int, int]

UP, DOWN, LEFT, RIGHT = (0, -1), (0, +1), (-1, 0), (+1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)


@dataclass(frozen=True)
class Snake:
    body: tuple[Tile, ...]  # la tête en dernier, comme en T1
    direction: Direction
    alive: bool = True

    def head(self) -> Tile:
        return self.body[-1]


@dataclass(frozen=True)
class State:
    snakes: tuple[Snake, ...]  # un serpent (solo) ou deux (duel)
    fruit: Tile
    seed: int = 0  # la graine de la partie : elle fixe où tombent les fruits
    turn: int = 0  # le nombre de tours déjà joués


# --- les briques, déjà écrites ------------------------------------------------


def in_scope(tile: Tile) -> bool:
    """Vrai si la case est sur le plateau."""
    x, y = tile
    return 0 <= x < X and 0 <= y < Y


def next_head(snake: Snake, direction: Direction) -> Tile:
    """La case où arrive la tête si le serpent va dans `direction`."""
    x, y = snake.head()
    dx, dy = direction
    return (x + dx, y + dy)


def is_reverse(a: Direction, b: Direction) -> bool:
    """Vrai si `a` et `b` sont opposées (un demi-tour)."""
    return (a[0] + b[0], a[1] + b[1]) == (0, 0)


def place_fruit(seed: int, turn: int, occupied) -> Tile:
    """Une case libre, tirée au hasard ; toujours la même pour la même graine et le même tour.

    Le hasard est fixé par (seed, turn) : rejouer une partie redonne les mêmes fruits.
    """
    rng = random.Random(seed * 100_003 + turn)
    free = [(x, y) for x in range(X) for y in range(Y) if (x, y) not in occupied]
    return rng.choice(free)


def new_game(seed: int = 0, players: int = 2) -> State:
    """Le plateau de départ : deux serpents face à face (ou un seul, en solo)."""
    snakes = (Snake(((2, 10), (3, 10), (4, 10)), RIGHT),)
    if players == 2:
        snakes += (Snake(((17, 9), (16, 9), (15, 9)), LEFT),)
    occupied = {tile for snake in snakes for tile in snake.body}
    return State(snakes, place_fruit(seed, 0, occupied), seed)


def is_over(state: State) -> bool:
    """La partie s'arrête au premier serpent mort, ou au bout de MAX_TURNS tours."""
    return state.turn >= MAX_TURNS or not all(snake.alive for snake in state.snakes)


def winner(state: State) -> int | None:
    """Duel terminé : l'indice du gagnant (0 ou 1), ou None pour un match nul."""
    alive = [i for i, snake in enumerate(state.snakes) if snake.alive]
    if len(alive) == 1:
        return alive[0]
    if not alive:
        return None  # morts au même tour
    # fin du temps : le plus long gagne
    n0, n1 = (len(snake.body) for snake in state.snakes)
    return None if n0 == n1 else (0 if n0 > n1 else 1)


# --- à vous ----------------------------------------------------------------------


def step(state: State, moves: tuple[Direction, ...]) -> State:
    """Joue un tour : `moves[i]` est la direction choisie pour le serpent i.

    Renvoie le nouvel état, sans rien modifier. Tous les serpents avancent en
    même temps, à partir du même état de départ.
    """
    # Une seule fonction pour le solo et le duel : `moves` a autant de directions
    # que de serpents, et tout se fait « pour chaque serpent ». Plusieurs rendus
    # avaient un `if len(state.snakes) == 1:` avec deux copies des règles : la
    # moindre correction est alors à faire deux fois, et on en oublie une.

    # 1. le demi-tour est refusé : le serpent garde sa direction (étape 2).
    #    C'est ici, une fois par tour, que la règle est appliquée : deux touches
    #    tapées dans le même tour ne peuvent plus faire faire demi-tour (le bug du T1).
    directions = [
        snake.direction if is_reverse(move, snake.direction) else move
        for snake, move in zip(state.snakes, moves)
    ]
    # 2. toutes les têtes, calculées sur l'état de DÉPART (étape 3) : les coups sont
    #    simultanés. Construire le serpent 0 avant de regarder où va le serpent 1,
    #    c'est rendre le résultat dépendant de l'ordre (cf. « Qui joue en premier ? »).
    heads = [next_head(snake, d) for snake, d in zip(state.snakes, directions)]
    occupied = {tile for snake in state.snakes for tile in snake.body}

    # `occupied` contient la queue : on meurt en entrant sur la case que la queue
    # quitte, comme en T1. C'est la règle choisie, et le test se_mordre_tue la fixe.

    snakes = []
    ate = False
    for snake, direction, head in zip(state.snakes, directions, heads):
        # heads.count(head) > 1 : une autre tête arrive sur la même case, tête contre tête.
        if not in_scope(head) or head in occupied or heads.count(head) > 1:
            snakes.append(Snake(snake.body, direction, alive=False))  # mort, il garde son corps
        elif head == state.fruit:
            # Le corps est un tuple : on en construit un nouveau. `(head,)`, avec la
            # virgule, est un tuple d'un élément ; `(head)` n'est que `head`.
            snakes.append(Snake(snake.body + (head,), direction))
            ate = True
        else:
            snakes.append(Snake(snake.body[1:] + (head,), direction))

    # Le nouveau fruit tombe sur une case libre du NOUVEL état ; le hasard dépend de
    # (graine, tour) : une partie rejouée retombe sur les mêmes fruits.
    fruit = state.fruit
    if ate:
        fruit = place_fruit(state.seed, state.turn + 1, {t for s in snakes for t in s.body})
    # Un nouvel état, turn + 1. Rien n'a été modifié : l'appelant écrit
    # `state = step(state, moves)`, et l'ancien état existe toujours.
    return State(tuple(snakes), fruit, state.seed, state.turn + 1)
