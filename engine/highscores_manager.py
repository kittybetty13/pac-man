
from pathlib import Path
import json


class HighscoresManager:

    def __init__(self, highscore_file: str):
        self.highscore_file: str = highscore_file
        try:
            self.scores = self.load()
        except json.decoder.JSONDecodeError:
            print("Highscore file format is invalid, no scores will loaded")
            self.scores = {}

    def load(self):
        try:
            with open(self.highscore_file, 'r') as file:
                data = json.load(file)
                if isinstance(data, dict):
                    for key, value in data.items():
                        if not (isinstance(key, str) and HighscoresManager.is_valid(key)
                                and isinstance(value, int)):
                            return {}
                    return data
                else:
                    return {}
        except OSError:
            return {}

    def is_valid(txt: str) -> None:
        """ Validate player name to contain:
            alphanumeric and space only"""
        if not 0 < len(txt) <= 10:
            return False
        for c in txt:
            if c == ' ':
                continue
            elif c.isalnum():
                continue
            else:
                return False
        return True

    def save(self, player: str, score: int):

        with open(self.highscore_file, "w") as file:
            self.scores[player] = score
            self.scores = dict(
                sorted(self.scores.items(), key=lambda item: item[1], reverse=True)
                [:10])
            json.dump(self.scores, file)
