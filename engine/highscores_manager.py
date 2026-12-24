

class HighscoresManager:
    def __init__(self):
        self.player_name = None


    def load(self):
        pass

    def is_valid(txt: str) -> None:
        """ Validate player name to contain:
            alphanumeric and space only"""
        if not 0 < len(txt) <= 10 :
            return False
        for c in txt:
            if c == ' ':
                continue
            elif c.isalnum():
                continue
            else:
                return False
        return True
