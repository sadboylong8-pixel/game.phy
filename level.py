class BaseLevelConfig:
    MAX_LEVEL = 10

    LEVEL_SETTINGS = {
    1: {
        "enemy_speed": 1,
        "spawn_interval": 35,
        "description": "Level 1: ready for battle",
    },
    2: {
        "enemy_speed": 1.3,
        "spawn_interval": 31,
        "description": "Level 2: faster enemies",
    },
    3: {
        "enemy_speed": 1.6,
        "spawn_interval": 28,
        "description": "Level 3: keep shooting",
    },
    4: {
        "enemy_speed": 2,
        "spawn_interval": 25,
        "description": "Level 4: the challenge grows",
    },
    5: {
        "enemy_speed": 2.4,
        "spawn_interval": 22,
        "description": "Level 5: halfway there",
    },
    6: {
        "enemy_speed": 2.9,
        "spawn_interval": 19,
        "description": "Level 6: stay sharp",
    },
    7: {
        "enemy_speed": 3.4,
        "spawn_interval": 16,
        "description": "Level 7: fast enemy waves",
    },
    8: {
        "enemy_speed": 4,
        "spawn_interval": 14,
        "description": "Level 8: intense action",
    },
    9: {
        "enemy_speed": 4.6,
        "spawn_interval": 12,
        "description": "Level 9: almost max",
    },
    10: {
        "enemy_speed": 5.2,
        "spawn_interval": 10,
        "description": "Level 10: final boss feel",
    },
    }

    SCORE_TARGETS = {
    1: 15,
    2: 35,
    3: 60,
    4: 90,
    5: 125,
    6: 165,
    7: 210,
    8: 260,
    9: 315,
    10: 375,
}
    @classmethod
    def get_level_settings(cls, level_num):
        level_num = max(1, min(level_num, cls.MAX_LEVEL))
        return cls.LEVEL_SETTINGS[level_num]

    @classmethod
    def score_to_next(cls, level_num):
        if level_num > cls.MAX_LEVEL:
            return float("inf")
        return cls.SCORE_TARGETS[level_num]


class LevelConfig(BaseLevelConfig):
    """Concrete level configuration - currently identical to BaseLevelConfig but provided
    so projects can subclass/extend behavior later via inheritance.
    """
    pass


# Preserve module-level API expected by the rest of the codebase
MAX_LEVEL = LevelConfig.MAX_LEVEL


def get_level_settings(level_num):
    return LevelConfig.get_level_settings(level_num)


def score_to_next(level_num):
    return LevelConfig.score_to_next(level_num)
