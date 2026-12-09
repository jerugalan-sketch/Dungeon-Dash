"""The player character."""

from items import EQUIPMENT, STARTER_GEAR, Move


class Player:
    def __init__(self):
        self.name = "Hero"
        self.level = 1
        self.xp = 0
        self.max_hp = self.hp = 40
        self.max_mp = self.mp = 15
        self.base_atk, self.base_def, self.base_spd = 8, 5, 8
        self.gold = 20
        self.owned = [EQUIPMENT[n] for n in STARTER_GEAR]
        self.equipped = {"weapon": EQUIPMENT["Rusty Sword"], "shield": EQUIPMENT["Wooden Shield"]}
        self.consumables = {"HP Potion": 3, "MP Potion": 1}
        self.moves = [
            Move("Slash", 40, 95),
            Move("Power Strike", 70, 80, mp_cost=5),
            Move("Fire Bolt", 55, 100, mp_cost=6, element="fire"),
        ]

    def _bonus(self, stat):
        return sum(getattr(item, stat) for item in self.equipped.values() if item)

    @property
    def attack(self):
        return self.base_atk + self._bonus("attack")

    @property
    def defense(self):
        return self.base_def + self._bonus("defense")

    @property
    def speed(self):
        return self.base_spd + self._bonus("speed")

    @property
    def xp_next(self):
        return 20 + 5 * (self.level - 1)

    def gain_xp(self, amount):
        messages = []
        self.xp += amount
        while self.xp >= self.xp_next:
            self.xp -= self.xp_next
            self.level += 1
            self.max_hp += 8
            self.hp += 8
            self.max_mp += 3
            self.mp += 3
            self.base_atk += 2
            self.base_def += 1
            self.base_spd += 1
            messages.append(f"Level up! You are now level {self.level}.")
        return messages