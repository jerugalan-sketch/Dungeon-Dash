"""Enemy templates and the Enemy class."""

from items import Move

ENEMIES = [
    {"name": "Slime", "hp": 18, "atk": 6, "def": 4, "spd": 4, "xp": 10, "gold": (2, 6),
     "tiles": "PFS", "weak": "fire", "resist": "physical", "weight": 10,
     "moves": [Move("Tackle", 35, 95), Move("Splash", 25, 100)]},
    {"name": "Wolf", "hp": 22, "atk": 8, "def": 4, "spd": 12, "xp": 14, "gold": (3, 8),
     "tiles": "PF", "weight": 10,
     "moves": [Move("Bite", 45, 90), Move("Scratch", 35, 100)]},
    {"name": "Goblin", "hp": 24, "atk": 8, "def": 5, "spd": 8, "xp": 16, "gold": (5, 12),
     "tiles": "FC", "weight": 10,
     "moves": [Move("Stab", 40, 95), Move("Club Smash", 60, 75)]},
    {"name": "Cave Bat", "hp": 14, "atk": 6, "def": 3, "spd": 14, "xp": 12, "gold": (1, 5),
     "tiles": "C", "weak": "fire", "weight": 10,
     "moves": [Move("Wing Slap", 30, 100), Move("Screech Bite", 40, 90)]},
    {"name": "Skeleton", "hp": 28, "atk": 9, "def": 7, "spd": 6, "xp": 20, "gold": (6, 14),
     "tiles": "CS", "weak": "physical", "resist": "fire", "weight": 8,
     "moves": [Move("Bone Strike", 45, 90), Move("Rattle Slam", 55, 80)]},
    {"name": "Bog Lizard", "hp": 26, "atk": 8, "def": 6, "spd": 7, "xp": 18, "gold": (4, 10),
     "tiles": "S", "weak": "fire", "weight": 10,
     "moves": [Move("Tail Whip", 40, 95), Move("Venom Bite", 50, 85)]},
    {"name": "Cave Troll", "hp": 50, "atk": 12, "def": 8, "spd": 4, "xp": 40, "gold": (15, 30),
     "tiles": "C", "weak": "fire", "weight": 3,
     "moves": [Move("Smash", 65, 80), Move("Stomp", 50, 90)]},
]


class Enemy:
    def __init__(self, template, level):
        scale = level - 1
        self.name = template["name"]
        self.level = level
        self.max_hp = self.hp = template["hp"] + 4 * scale
        self.attack = template["atk"] + scale
        self.defense = template["def"] + scale // 2
        self.speed = template["spd"] + scale // 2
        self.xp = template["xp"] + 3 * scale
        self.gold = template["gold"]
        self.weak = template.get("weak")
        self.resist = template.get("resist")
        self.moves = template["moves"]
        