
import json
from pathlib import Path

from pydantic import (
    BaseModel, Field, ValidationError,
    ValidationInfo, field_validator
    )

DEFAULT_MAZE_SIZE = 25

DEFAULT_CONFIG: dict[str, object] = {
        "highscore_filename": "highscores.json",

        "points_per_pacgum": 10,
        "points_per_super_pacgum": 50,
        "points_per_ghost": 200,
        "seed": 42,
        "level_max_time": 90,
        "lives": 3,
        "pacgum": 42,
        "level": [
            {
                "width": size,
                "height": size
            }
            for size in range(14, 29, 1)
        ]
    }


class LevelConfig(BaseModel):
    """ Level Config class """
    width: int = Field(default=DEFAULT_MAZE_SIZE, ge=14, le=30, strict=True)
    height: int = Field(default=DEFAULT_MAZE_SIZE, ge=14, le=30, strict=True)


class GameConfig(BaseModel):
    """ GameConfig Class """
    highscore_filename: str = Field(
        default="highscores.json", pattern=r"\.json$")
    points_per_pacgum: int = Field(default=10, gt=0, strict=True)
    points_per_super_pacgum: int = Field(default=50, gt=0, strict=True)
    points_per_ghost: int = Field(default=200, gt=0, strict=True)
    seed: int = Field(default=42, gt=0, strict=True)
    level_max_time: int = Field(default=90, gt=0, strict=True)
    lives: int = Field(default=3, ge=3, strict=True)
    pacgum: int = Field(default=42, gt=0, strict=True)
    level: list[LevelConfig] = Field(min_length=10)

    @field_validator('highscore_filename')
    @classmethod
    def highscore_filename_validator(
        cls, filename: str, info: ValidationInfo
    ) -> str:
        """ Validate the highscore filename to not be the config file name"""
        if info.context is not None:
            config_filename = info.context.get("config_filename")
        if filename == config_filename.name:
            if filename == DEFAULT_CONFIG["highscore_filename"]:
                return "pac_man_highscore.json"
            raise ValueError("The highscore_filename matches the config file")
        return filename


class Parser:
    """ Parsing class that parses config file and deliver infos to Engine"""
    def __init__(self, config_file: Path) -> None:
        """ Constructor """
        self.config_filename: Path = config_file

    def remove_full_line_comments(self, content: str) -> str:
        """ Removes line starting with #
        """
        lines = content.split("\n")
        result = []
        for line in lines:
            if not line.strip().startswith("#"):
                result.append(line)
        return "".join(result)

    def validate_levels(self, level: dict) -> dict:
        """ Validate the level list"""
        try:
            if isinstance(level, dict):
                return LevelConfig(**level).model_dump()
            else:
                print("Error: Level key has not a dictionnary as a value, default level list will be used")
                return None
        except ValidationError as e:
            for err in e.errors():
                field = err['loc'][0]
                field_value = level.get(field)
                level[field] = DEFAULT_MAZE_SIZE
                print(
                    f"{field} was set to invalid value: {field_value} -> "
                    f"{DEFAULT_MAZE_SIZE}")
            return LevelConfig(**level).model_dump()

    def validate_game_config(self, user_config: dict) -> dict:
        """ Validates config by handling missing or invalid keys and values"""
        try:
            if isinstance(user_config, dict):
                all_levels = [self.validate_levels(level) for
                                level in user_config.get("level", DEFAULT_CONFIG["level"])]
                user_config["level"] = all_levels
                return GameConfig.model_validate(
                    user_config,
                    context={"config_filename": self.config_filename}
                ).model_dump()
            else:
                print("Error: Config file has not a dictionnary, Default config will be used instead")
                return GameConfig.model_validate(
                    DEFAULT_CONFIG,
                    context={"config_filename": self.config_filename}
                ).model_dump()


        except ValidationError as e:
            for err in e.errors():
                field = err["loc"][0]
                if isinstance(field, str):
                    default_value = DEFAULT_CONFIG[field]
                    user_config[field] = default_value
                    print(f"Invalid value for '{field}': received "
                          f"'{err['input']}'. Reason: {err['msg']}.\n"
                          f"Using default value: '{default_value}'.")
            return GameConfig.model_validate(
                            user_config,
                            context={"config_filename": self.config_filename}
                        ).model_dump()

    def load_config(self, filepath: str) -> dict:
        """ Prases config.json file to get the game config"""
        user_config = {}
        try:
            with open(filepath, "r") as f:
                content = f.read()
                content_without_comments = self.remove_full_line_comments(
                    content
                    )
                user_config = json.loads(content_without_comments)
                return self.validate_game_config(user_config)
        except OSError as e:
            raise OSError(f"An I/O error: {e}\n")
            
        except json.JSONDecodeError as e:
            print(f"Warning: Invalid Json file format: {e}, \n the following \
default config will be used: {DEFAULT_CONFIG}")
            return DEFAULT_CONFIG
