"""Item, equipment and move definitions."""

from dataclasses import dataclass


@dataclass
class Equipment:
    name: str
    slot: str            # "weapon" or "shield"
    attack: int = 0
    defense: int = 0
    speed: int = 0

    def summary(self):
        parts = []
        for label, val in (("ATK", self.attack), ("DEF", self.defense), ("SPD", self.speed)):
            if val:
                parts.append(f"{label}{val:+d}")
        return " ".join(parts)


@dataclass
class Consumable:
    name: str
    hp: int = 0
    mp: int = 0


@dataclass
class Move:
    name: str
    power: int
    accuracy: int
    mp_cost: int = 0
    element: str = "physical"


EQUIPMENT = {
    "Rusty Sword":   Equipment("Rusty Sword", "weapon", attack=2),
    "Iron Sword":    Equipment("Iron Sword", "weapon", attack=5, speed=-1),
    "Steel Sword":   Equipment("Steel Sword", "weapon", attack=8, speed=-2),
    "Wooden Shield": Equipment("Wooden Shield", "shield", defense=2),
    "Buckler":       Equipment("Buckler", "shield", defense=3, speed=1),
    "Iron Shield":   Equipment("Iron Shield", "shield", defense=5, speed=-1),
    "Tower Shield":  Equipment("Tower Shield", "shield", defense=8, speed=-3),
}
STARTER_GEAR = {"Rusty Sword", "Wooden Shield"}

CONSUMABLES = {
    "HP Potion": Consumable("HP Potion", hp=30),
    "MP Potion": Consumable("MP Potion", mp=15),
}

LOOT_EQUIPMENT_CHANCE = 0.15
LOOT_POTION_CHANCE = 0.35