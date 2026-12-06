"""T3 – votre bot : il reçoit l'état de la partie, et répond une direction.

Binôme : VOSKANIAN Séda, BERGER Nathan
Bonus faits : 1, 2

L'arène appelle move(state, me) à chaque tour ; `me` est l'indice de votre
serpent dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
    safe_moves= []
    snake= state.snakes[me] #on récupère notre serpent
    # On teste les différentes directions possibles
    for direction in DIRECTIONS:
        #vérifie qu'on fait pas de demi-tour
        if not is_reverse(direction, snake.direction):
            moves = []
            #directions des serpents
            for i in range(len(state.snakes)):
                if i == me:
                    moves.append(direction)
                else:
                    moves.append(state.snakes[i].direction)

            #on simule le prochain tour
            new_state = step(state, tuple(moves))

            #on vérifie si notre serpent survit
            if new_state.snakes[me].alive:
                safe_moves.append(direction)

    return safe_moves



def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre.

    En solo, ce sont les mêmes que safe_moves.
    """
    safe= safe_moves(state, me)
    #en solo
    if len(state.snakes)==1:
        return safe
    
    sure= []
    #on teste chaque direction de notre serpent
    for direction in safe:
        survival= True
        #on teste chaque direction de l'adversaire
        for other_direction in DIRECTIONS: #on ne vérifie pas si l'adversaire effectue un demi-tour, car notre fonction step() interdit déjà les demi-tours
            moves=[]
            for i in range(len(state.snakes)):
                if i== me:
                    moves.append(direction)
                else:
                    moves.append(other_direction)
            new_state = step(state, tuple(moves)) #on simule un tour
            if not new_state.snakes[me].alive:
                survival = False
        if survival: #si notre serpent survit dans tous les cas
            sure.append(direction)
    return sure


def neighbours(state: State, tile: Tile) -> list[tuple[Direction, Tile]]:
    """Les cases libres voisines de `tile`, avec la direction pour y aller."""
    obstacles = {t for snake in state.snakes for t in snake.body}
    result = []
    for d in DIRECTIONS:
        nxt = (tile[0] + d[0], tile[1] + d[1])
        if in_scope(nxt) and nxt not in obstacles:
            result.append((d, nxt))
    return result


def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur)."""
    dist= {start: 0} #on cré le dictionnaire des distances qui contient initialement que la case de départ
    #Initialisation de la file des cases à visiter
    queue= deque([start]) #création d'une file. FIFO (first in, first out)
    while len(queue) > 0: #tant qu'il reste des cases à visiter
        # On récupère et retire la plus ancienne case
        tile= queue.popleft()
        # On récupère les cases voisines libres
        voisins =neighbours(state, tile)
        for voisin in voisins:
            other= voisin[1]
            if other not in dist: #si la case n'a pas encore été visitée
                dist[other] =dist[tile] + 1 #calcul de sa distance, on l'ajoute au dictionnaire
                queue.append(other) # on ajoute la case à la file
    return dist



def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de `start` à `goal`, ou None."""
    first= {start: None} #création du dictionnaire
    queue = deque([start]) #création de la file
    while len(queue)>0:
        tile= queue.popleft()
        if tile== goal: #si on a atteint le goal
            return first[tile]
        # Recherche des cases voisines libres
        for voisin in neighbours(state, tile):
            direction= voisin[0]
            other= voisin[1]
            #si la case n'a pas encore été explorée
            if other not in first:
                if tile== start:
                    first[other] = direction
                else:
                    first[other]= first[tile]
                queue.append(other)
    #si goal est inaccessible
    return None


def room(state: State, me: int, d: Direction) -> int:
    """Nombre cases accessibles après coup d."""
    moves = []
    # On prépare les directions de tous les serpents
    for i in range(len(state.snakes)):
        if i == me:
            moves.append(d)
        else:
            moves.append(state.snakes[i].direction)
    # On simule le prochain tour
    new_state = step(state, tuple(moves))
    # Si serpent meurt, la place disponible est de 0
    if not new_state.snakes[me].alive:
        return 0
    #Nouvelle position tête
    head = new_state.snakes[me].head()
    # On calcule le nombre de cases accessibles
    return len(distances(new_state, head))


def move(state: State, me: int) -> Direction:
    # Pour l'instant : tout droit. Étape 4 : une direction de safe_moves.
    # Étape 6 : vers le fruit, par le plus court chemin.
    # Étape 7 : les directions de sure_moves d'abord, celles de safe_moves à défaut.
    snake = state.snakes[me]
    safe_m= sure_moves(state, me) #les directions sûres
    #si aucune direction ne garantit la survie
    if len(safe_m)== 0:
        safe_m= safe_moves(state, me)

    direction= first_step(state, snake.head(), state.fruit) #première direction vers le fruit

    #si cette direction est sûre et laisse assez de place
    if direction in safe_m and room(state, me, direction) >= len(snake.body) :
        return direction

 # sinon,on cherche le coup sûr qui laisse le plus de place
    best_move = None
    best_room = 0

    for d in safe_m:
        r = room(state, me, d)
        if r > best_room:
            best_room = r
            best_move= d

    # si on a trouvé un coup, on le joue
    if best_move is not None:
        return best_move


    #sinon on continue tout droit
    else:
        return snake.direction