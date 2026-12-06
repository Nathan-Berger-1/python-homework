from game import DOWN, LEFT, RIGHT, UP, Snake, State, X
from stats import cause


def test_mort_mur():
    corps = ((X - 3, 2), (X - 2, 2), (X - 1, 2))
    avant = State((Snake(corps, RIGHT),), (7, 4))
    apres = State((Snake(corps, RIGHT, False),), (7, 4))
    assert cause(avant, apres, 0) == "mur"


def test_mort_soi_meme():
    # Tête en (4, 6) -> va à LEFT vers (3, 6) qui est dans son corps
    corps = ((5, 5), (4, 5), (3, 5), (3, 6), (4, 6))
    avant = State((Snake(corps, LEFT),), (8, 2))
    apres = State((Snake(corps, LEFT, False),), (8, 2))
    assert cause(avant, apres, 0) == "lui-même"


def test_mort_contre_autre():
    # Serpent 0 : tête en (5, 3), va à RIGHT vers (6, 3) -> occupé par serpent 1
    s0_avant = Snake(((4, 3), (5, 3)), RIGHT)
    s1_avant = Snake(((8, 8), (8, 7), (7, 3), (6, 3)), DOWN)
    avant = State((s0_avant, s1_avant), (4, 4))

    s0_apres = Snake(((4, 3), (5, 3)), RIGHT, False)
    s1_apres = Snake(((8, 8), (8, 7), (7, 3), (6, 3)), DOWN, True)
    apres = State((s0_apres, s1_apres), (4, 4))

    assert cause(avant, apres, 0) == "l'autre"


def test_mort_face_a_face():
    # Serpent 0 en (3, 8) -> RIGHT vers (4, 8) ; serpent 1 en (5, 8) -> LEFT vers (4, 8)
    s0_avant = Snake(((2, 8), (3, 8)), RIGHT)
    s1_avant = Snake(((6, 8), (5, 8)), LEFT)
    avant = State((s0_avant, s1_avant), (1, 1))

    s0_apres = Snake(((2, 8), (3, 8)), RIGHT, False)
    s1_apres = Snake(((6, 8), (5, 8)), LEFT, False)
    apres = State((s0_apres, s1_apres), (1, 1))

    assert cause(avant, apres, 0) == "tête-contre-tête"
    assert cause(avant, apres, 1) == "tête-contre-tête"


def test_toujours_en_vie():
    avant = State((Snake(((1, 4), (2, 4)), RIGHT),), (6, 6))
    apres = State((Snake(((2, 4), (3, 4)), RIGHT),), (6, 6))
    assert cause(avant, apres, 0) is None