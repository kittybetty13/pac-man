from enum import Enum


class PACGUM_TYPE(Enum):
    PACGUM = "pacgum"
    SUPER_PACGUM = "super"


class PacGum():

    """ Pacgum and super_pacgums class """
    def __init__(
            self, type: PACGUM_TYPE, points: int,
            position: tuple[int, int]) -> None:
        """ constructor """
        self.type = type
        self.points = points
        self.position: tuple[int, int] = position
