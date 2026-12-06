"""Les tests du bot. À l'étape 8, ajoutez-y les vôtres."""

import arena
import bot
from game import DOWN, LEFT, RIGHT, UP, Snake, State, X, winner

# --- étape 4 : ne pas mourir tout de suite --------------------------------------


def test_safe_moves_evite_le_mur():
    state = State((Snake(((X - 3, 0), (X - 2, 0), (X - 1, 0)), RIGHT),), (5, 5))
    assert sorted(bot.safe_moves(state, 0)) == [DOWN]


def test_safe_moves_jamais_de_demi_tour():
    state = State((Snake(((4, 5), (5, 5)), RIGHT),), (0, 0))
    assert LEFT not in bot.safe_moves(state, 0)


def test_safe_moves_evite_l_autre():
    me = Snake(((1, 5), (2, 5)), RIGHT)
    other = Snake(((3, 4), (3, 5), (3, 6)), DOWN)
    assert RIGHT not in bot.safe_moves(State((me, other), (9, 9)), 0)


# --- étape 5 : les distances (parcours en largeur) ------------------------------


def test_distances_plateau_vide():
    state = State((Snake(((0, 0),), RIGHT),), (9, 9))
    dist = bot.distances(state, (0, 0))
    assert dist[(0, 0)] == 0
    assert dist[(3, 0)] == 3
    assert dist[(4, 7)] == 11
    assert len(dist) == X * X


def test_distances_contourne_un_obstacle():
    #   start (0,0), mur vertical en x = 1 de y = 0 à y = 3
    wall = Snake(((1, 0), (1, 1), (1, 2), (1, 3)), DOWN)
    state = State((Snake(((0, 0),), UP), wall), (9, 9))
    dist = bot.distances(state, (0, 0))
    assert dist[(2, 0)] == 10  # 4 en bas, 2 à droite, 4 en haut
    assert (1, 2) not in dist  # une case occupée n'a pas de distance


# --- étape 6 : vers le fruit ----------------------------------------------------


def test_first_step_tout_droit():
    state = State((Snake(((2, 5), (3, 5)), RIGHT),), (9, 5))
    assert bot.first_step(state, (3, 5), (9, 5)) == RIGHT


def test_first_step_inatteignable():
    #   le fruit en (0, 0), enfermé par le corps
    snake = Snake(((1, 1), (1, 0), (0, 1)), UP)
    state = State((snake,), (0, 0))
    assert bot.first_step(state, (5, 5), (0, 0)) is None


def test_move_rejoint_le_fruit():
    state = State((Snake(((2, 5), (3, 5)), RIGHT),), (3, 2))
    assert bot.move(state, 0) == UP


def test_le_bot_mange_en_solo():
    end = arena.play([bot], seed=0)
    assert len(end.snakes[0].body) - 3 >= 10


def test_le_bot_bat_tout_droit():
    end = arena.play([bot, arena.load("tout_droit")], seed=0)
    assert winner(end) == 0


# --- étape 7 : supposer le pire -------------------------------------------------


def test_sure_moves_en_solo():
    state = State((Snake(((X - 3, 0), (X - 2, 0), (X - 1, 0)), RIGHT),), (5, 5))
    assert bot.sure_moves(state, 0) == bot.safe_moves(state, 0)


def test_sure_moves_evite_une_case_que_l_autre_peut_prendre():
    #   l'autre va à gauche, mais peut descendre en (6, 5), où j'arrive si je vais à droite
    me = Snake(((3, 5), (4, 5), (5, 5)), RIGHT)
    other = Snake(((8, 4), (7, 4), (6, 4)), LEFT)
    state = State((me, other), (15, 15))
    assert sorted(bot.safe_moves(state, 0)) == [DOWN, RIGHT]
    assert bot.sure_moves(state, 0) == [DOWN]


def test_sure_moves_marche_des_deux_cotes():
    me = Snake(((3, 5), (4, 5), (5, 5)), RIGHT)
    other = Snake(((8, 4), (7, 4), (6, 4)), LEFT)
    state = State((other, me), (15, 15))
    assert bot.sure_moves(state, 1) == [DOWN]


def test_le_bot_bat_hasard():
    end = arena.play([bot, arena.load("hasard")], seed=1)
    assert winner(end) == 0

# --- étape 8 : vos test ------------------------------------------------
def test_safe_moves_evite_son_propre_corps():
    me = Snake(((6, 5), (5, 5), (5, 4), (4, 4), (4, 5), (4, 6), (5, 6)), RIGHT)
    state = State((me,), (5, 3))
    safe = bot.safe_moves(state, 0)
    assert UP not in safe
    assert LEFT not in safe
    assert RIGHT in safe
    assert DOWN in safe

def test_move_privilegie_survie_au_fruit():
    me = Snake(((3, 5), (4, 5), (5, 5)), RIGHT)
    other = Snake(((4, 4), (5, 4), (6, 4)), RIGHT)
    state = State((me, other), (6, 5))
    assert bot.first_step(state, (5, 5), (6, 5)) == RIGHT
    assert RIGHT in bot.safe_moves(state, 0)
    assert RIGHT not in bot.sure_moves(state, 0)
    assert bot.move(state, 0) == DOWN #la direction right ne garantie pas la survie de notre serpent donc on vérifie qu'il choisit au final de descendre plutôt que d'aller chercher le fruit

def test_move_aucune_direction_totalement_sure():
    me = Snake(((17, 0), (18, 0), (19, 0)), RIGHT)
    other = Snake(((18, 1),), DOWN)
    state = State((me, other), (19, 3))
    assert bot.sure_moves(state, 0) == []
    assert bot.safe_moves(state, 0) == [DOWN] #le serpent est concé : soit il va ds le mur, soi il descend (peut pas faire marche arrière)
    assert bot.move(state, 0) == DOWN

#test bonus 1 

def test_move_refuse_couloir_ferme():
    # Le serpent entoure le fruit avec son corps dans cet exemple.
    me = Snake(((2, 2), (2, 1), (3, 1), (4, 1), (4, 2), (4, 3), (3, 3)), LEFT)
    state = State((me,), (3, 2))

    # Le fruit est accessible en allant à droite
    assert bot.first_step(state, me.head(), state.fruit) == UP

    # Mais cette direction ne laisse pas assez de place
    assert bot.room(state, 0, UP) < len(me.body)

    # Le bot doit donc refuser d'aller vers le fruit
    assert bot.move(state, 0) != UP