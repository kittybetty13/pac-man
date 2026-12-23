

class HighscoresManager:
    def __init__(self):
        self.player_name = None


    def load(self):
        pass

    def is_valid(self, txt: str) -> None:
        """ Validate player name to contain:
            alphanumeric and space only"""
        return len(txt) <= 10 and (txt.isalnum() or txt == ' ')