"""World map and tile settings."""

# Map legend: T town, P plains, F forest, C cave, S swamp, W water, M mountain
MAP = [
    "MMFFFCC",
    "MFFPPCC",
    "FFPPSSC",
    "WPPTPSS",
    "WWPPPSS",
    "WWWPFFS",
    "WWWWFFF",
]
ROWS, COLS = len(MAP), len(MAP[0])
START_POS = (3, 3)          # (row, column)
BLOCKED = {"W", "M"}

TILE_NAMES = {"T": "Town", "P": "Plains", "F": "Forest", "C": "Cave",
              "S": "Swamp", "W": "Lake", "M": "Mountains"}
TILE_COLORS = {"T": "#f5c542", "P": "#9bd16b", "F": "#2e7d32", "C": "#6d6d6d",
               "S": "#6b7f3a", "W": "#3b82c4", "M": "#a1887f"}
ENCOUNTER_RATE = {"P": 0.20, "F": 0.30, "C": 0.40, "S": 0.35}
CELL = 32                   # mini map cell size in pixels