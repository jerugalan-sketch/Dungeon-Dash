"""Battle math."""

import random


def calc_damage(level, power, attack, defense, multiplier=1.0):
    """Pokemon-style damage formula. Returns (damage, was_critical)."""
    base = ((2 * level / 5 + 2) * power * attack / max(1, defense)) / 50 + 2
    crit = random.randint(1, 16) == 1
    if crit:
        multiplier *= 1.5
    damage = int(base * random.uniform(0.85, 1.0) * multiplier)
    return max(1, damage), crit