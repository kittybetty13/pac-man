

class HighscoresManager:
    def __init__(self):
        self.player_name = None


    def load(self):
        pass

    def is_valid(self, text: str) -> None:
        """ Validate player name to contain:
            alphanumeric and space only"""
        