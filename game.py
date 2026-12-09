"""The Game class: tkinter GUI, exploration, inventory and battles."""

import random
import tkinter as tk
from tkinter import ttk, scrolledtext

from combat import calc_damage
from enemies import ENEMIES, Enemy
from items import CONSUMABLES, EQUIPMENT, LOOT_EQUIPMENT_CHANCE, LOOT_POTION_CHANCE
from player import Player
from world import (BLOCKED, CELL, COLS, ENCOUNTER_RATE, MAP, ROWS, START_POS,
                   TILE_COLORS, TILE_NAMES)


class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Dungeon Dash")
        self.player = Player()
        self.pos = list(START_POS)
        self.revealed = set()
        self.enemy = None
        self.in_battle = False
        self.defending = False
        self.item_names = []

        self.build_ui()
        self.reveal()
        self.show_explore_panel()
        self.refresh_all()
        self.log("Welcome, adventurer! Explore with the buttons or W/A/S/D.", "info")
        self.log("You stand in the town square. Rest and shop here.", "info")

    # ----- UI construction -------------------------------------------------

    def build_ui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        left = ttk.Frame(self.root, padding=6)
        left.grid(row=0, column=0, sticky="nsew")
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)

        right = ttk.Frame(self.root, padding=6)
        right.grid(row=0, column=1, sticky="ns")

        # log
        self.log_box = scrolledtext.ScrolledText(
            left, width=62, height=20, wrap="word", state="disabled", font=("Consolas", 11))
        self.log_box.grid(row=0, column=0, sticky="nsew")
        self.log_box.tag_config("good", foreground="#2e7d32")
        self.log_box.tag_config("bad", foreground="#c62828")
        self.log_box.tag_config("info", foreground="#1565c0")

        # Action area (explore panel or battle panel)
        self.action_area = ttk.LabelFrame(left, text="Actions", padding=8)
        self.action_area.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        self.build_explore_panel()
        self.build_battle_panel()
        self.build_side_panel(right)

        for key, (dr, dc, name) in {"w": (-1, 0, "north"), "s": (1, 0, "south"),
                                    "a": (0, -1, "west"), "d": (0, 1, "east")}.items():
            self.root.bind(f"<KeyPress-{key}>", lambda e, dr=dr, dc=dc, n=name: self.move(dr,dc,n))

    def build_explore_panel(self):
        self.explore_frame = ttk.Frame(self.action_area)

        pad = ttk.Frame(self.explore_frame)
        pad.pack(side="left", padx=10)
        ttk.Button(pad, text="North", width=8,
                   command=lambda: self.move(-1, 0, "north")).grid(row=0, column=1)
        ttk.Button(pad, text="West", width=8,
                   command=lambda: self.move(0, -1, "west")).grid(row=1, column=0)
        ttk.Button(pad, text="East", width=8,
                   command=lambda: self.move(0, 1, "east")).grid(row=1, column=2)
        ttk.Button(pad, text="South", width=8,
                   command=lambda: self.move(1, 0, "south")).grid(row=2, column=1)

        self.town_frame = ttk.Frame(self.explore_frame)
        ttk.Button(self.town_frame, text="Rest (5g)", command=self.rest).pack(fill="x", pady=1)
        ttk.Button(self.town_frame, text="Buy HP Potion (10g)",
                   command=lambda: self.buy("HP Potion", 10)).pack(fill="x", pady=1)
        ttk.Button(self.town_frame, text="Buy MP Potion (10g)",
                   command=lambda: self.buy("MP Potion",10)).pack(fill="x", pady=1)

    def build_battle_panel(self):
        self.battle_frame = ttk.Frame(self.action_area)
        self.enemy_var = tk.StringVar()
        ttk.Label(self.battle_frame, textvariable=self.enemy_var,
                  font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.enemy_bar = ttk.Progressbar(self.battle_frame, length=300)
        self.enemy_bar.pack(anchor="w", pady=4)
        self.menu_frame = ttk.Frame(self.battle_frame)
        self.menu_frame.pack(fill="x")

    def build_side_panel(self, parent):
        # Mini map
        map_box = ttk.LabelFrame(parent, text="Mini Map", padding=4)
        map_box.pack(fill="x")
        self.canvas = tk.Canvas(map_box, width=COLS * CELL, height=ROWS * CELL,
                                bg="#111", highlightthickness=0)
        self.canvas.pack()

        # Stats
        stats = ttk.LabelFrame(parent, text="Hero", padding=4)
        stats.pack(fill="x", pady=6)
        self.info_var = tk.StringVar()
        self.hp_var = tk.StringVar()
        self.mp_var = tk.StringVar()
        self.stat_var = tk.StringVar()
        ttk.Label(stats, textvariable=self.info_var).pack(anchor="w")
        ttk.Label(stats, textvariable=self.hp_var).pack(anchor="w")
        self.hp_bar = ttk.Progressbar(stats, length=210)
        self.hp_bar.pack(anchor="w")
        ttk.Label(stats, textvariable=self.mp_var).pack(anchor="w")
        self.mp_bar = ttk.Progressbar(stats, length=210)
        self.mp_bar.pack(anchor="w")
        ttk.Label(stats, textvariable=self.stat_var).pack(anchor="w", pady=(4, 0))

        # Equipment
        equip_box = ttk.LabelFrame(parent, text="Equipment", padding=4)
        equip_box.pack(fill="x")
        self.equip_list = tk.Listbox(equip_box, height=6, width=34, exportselection=False)
        self.equip_list.pack(fill="x")
        ttk.Button(equip_box, text="Equip / Unequip", command=self.toggle_equip).pack(fill="x", pady=2)

        # Consumables
        item_box = ttk.LabelFrame(parent, text="Items", padding=4)
        item_box.pack(fill="x", pady=6)
        self.item_list = tk.Listbox(item_box, height=6, width=34, exportselection=False)
        self.item_list.pack()
        ttk.Button(item_box, text="Use Item", command=self.use_selected_item).pack(fill="x", pady=2)

    # ----- Logging / refreshing -------------------------------------------

    def log(self, text, tag=None):
        self.log_box.config(state="normal")
        self.log_box.insert("end", text + "\n", tag)
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def refresh_all(self):
        p = self.player
        self.info_var.set(f"{p.name}   Lv {p.level}   XP {p.xp}/{p.xp_next}   Gold {p.gold}")
        self.hp_var.set(f"HP {p.hp}/{p.max_hp}")
        self.mp_var.set(f"MP {p.mp}/{p.max_mp}")
        self.hp_bar.config(maximum=p.max_hp, value=p.hp)
        self.mp_bar.config(maximum=p.max_mp, value=p.mp)
        self.stat_var.set(f"ATK {p.attack}   DEF {p.defense}   SPD {p.speed}")

        self.equip_list.delete(0, "end")
        for item in p.owned:
            mark = "[E]" if p.equipped.get(item.slot) is item else "   "
            self.equip_list.insert("end", f"{mark}{item.name} ({item.summary()})")

        self.item_list.delete(0, "end")
        self.item_names = [n for n, c in p.consumables.items() if c > 0]
        for name in self.item_names:
            self.item_list.insert("end", f"{name} x{p.consumables[name]}")

        if self.in_battle and self.enemy:
            e = self.enemy
            self.enemy_var.set(f"{e.name}   Lv {e.level}   HP {e.hp}/{e.max_hp}")
            self.enemy_bar.config(maximum=e.max_hp, value=e.hp)

        self.draw_minimap()

    def draw_minimap(self):
        c = self.canvas
        c.delete("all")
        for r, row in enumerate(MAP):
            for col, ch in enumerate(row):
                x0, y0 = col * CELL, r * CELL
                if (r, col) in self.revealed:
                    c.create_rectangle(x0, y0, x0 + CELL, y0 + CELL,
                                       fill=TILE_COLORS[ch], outline="#222")
                    if ch == "T":
                        c.create_text(x0 + CELL / 2, y0 + CELL / 2, text="T",
                                      fill="white", font=("Segoe UI", 10, "bold"))
                else:
                    c.create_rectangle(x0, y0, x0 + CELL, y0 + CELL, fill="#111", outline="#222")
            pr, pc = self.pos
            m = 8
            c.create_oval(pc * CELL + m, pr * CELL + m, (pc + 1) * CELL - m, (pr +1) * CELL - m,
                          fill="white", outline="#222")

    # ----- Panels ----------------------------------------------------------

    def show_explore_panel(self):
        self.battle_frame.pack_forget()
        self.explore_frame.pack(fill="x")
        self.update_town_buttons()

    def show_battle_panel(self):
        self.explore_frame.pack_forget()
        self.battle_frame.pack(fill="x")
        self.show_main_menu()

    def update_town_buttons(self):
        if self.tile() == "T":
            self.town_frame.pack(side="left", padx=30)
        else:
            self.town_frame.pack_forget()

    def set_actions(self, actions):
        for child in self.menu_frame.winfo_children():
            child.destroy()
        for i, (label, command) in enumerate(actions):
            ttk.Button(self.menu_frame, text=label, width=20, command=command).grid(
                row=i // 2, column=i % 2, padx=2, pady=2)

    # ----- Exploration -----------------------------------------------------

    def tile(self):
        return MAP[self.pos[0]][self.pos[1]]

    def reveal(self):
        r0, c0 = self.pos
        for r in range(r0 - 1, r0 + 2):
            for c in range(c0 - 1, c0 + 2):
                if 0 <= r < ROWS and 0 <= c < COLS:
                    self.revealed.add((r, c))

    def move(self, dr, dc, direction):
        if self.in_battle:
            return
        nr, nc = self.pos[0] + dr, self.pos[1] + dc
        if not (0 <= nr < ROWS and 0 <= nc < COLS):
            self.log("You can't go any further that way.")
            return
        ch = MAP[nr][nc]
        if ch in BLOCKED:
            self.log(f"The {TILE_NAMES[ch].lower()} block your way to the {direction}.")
            return

        self.pos = [nr, nc]
        self.reveal()
        self.log(f"You travel {direction} into the {TILE_NAMES[ch].lower()}.")
        self.update_town_buttons()
        self.refresh_all()

        if ch == "T":
            self.log("You are in town. It's safe here.", "info")
        elif random.random() < ENCOUNTER_RATE.get(ch, 0):
            self.start_battle()

    def rest(self):
        p = self.player
        if p.hp == p.max_hp and p.mp == p.max_mp:
            self.log("You're already fully rested.")
        elif p.gold < 5:
            self.log("You can't afford a room (5g).", "bad")
        else:
            p.gold -= 5
            p.hp, p.mp = p.max_hp, p.max_mp
            self.log("You rest at the inn and feel fully restored.", "good")
        self.refresh_all()

    def buy(self, name, price):
        p = self.player
        if p.gold < price:
            self.log(f"Not enough gold for a {name}.", "bad")
        else:
            p.gold -= price
            p.consumables[name] = p.consumables.get(name, 0) + 1
            self.log(f"You bought {name}.", "good")
        self.refresh_all()

    # ----- Inventory -------------------------------------------------------

    def toggle_equip(self):
        if self.in_battle:
            self.log("You can't change equipment during battle!.", "bad")
            return
        sel = self.equip_list.curselection()
        if not sel:
            return
        item = self.player.owned[sel[0]]
        if self.player.equipped.get(item.slot) is item:
            self.player.equipped[item.slot] = None
            self.log(f"You unequip the {item.name}.")
        else:
            self.player.equipped[item.slot] = item
            self.log(f"You equip the {item.name}.", "good")
        self.refresh_all()
        self.equip_list.selection_set(sel[0])

    def apply_item(self, name):
        """Consume one item and apply its effect. Returns True if used."""
        p = self.player
        item = CONSUMABLES[name]
        if p.consumables.get(name, 0) <= 0:
            return False
        p.consumables[name] -= 1
        if item.hp:
            healed = min(item.hp, p.max_hp - p.hp)
            p.hp += healed
            self.log(f"You drink a {name} and recover {healed} hp.", "good")
        if item.mp:
            restored = min(item.mp, p.max_mp - p.mp)
            p.mp += restored
            self.log(f"You drink a {name} and recover {restored} MP.", "good")
        return True

    def use_selected_item(self):
        if self.in_battle:
            self.log("Open you Bag from the battle menu instead.")
            return
        sel = self.item_list.curselection()
        if not sel:
            return
        name = self.item_names[sel[0]]
        item, p = CONSUMABLES[name], self.player
        if (item.hp and p.hp >= p.max_hp) or (item.mp and p.mp >= p.max_mp):
            self.log("That would have no effect right now.")
            return
        self.apply_item(name)
        self.refresh_all()

    # ----- Battle ----------------------------------------------------------

    def start_battle(self):
        tile = self.tile()
        pool = [t for t in ENEMIES if tile in t["tiles"]]
        template = random.choices(pool, weights=[t["weight"] for t in pool])[0]
        level = max(1, self.player.level + random.randint(-1, 1))
        self.enemy = Enemy(template, level)
        self.in_battle = True
        self.defending = False
        self.log(f"A wild {self.enemy.name} (Lv {level}) appears!", "bad")
        self.show_battle_panel()
        self.refresh_all()

    def show_main_menu(self):
        self.set_actions([
            ("Fight", self.show_fight_menu),
            ("Bag", self.show_bag_menu),
            ("Defend", lambda: self.resolve_turn(("defend",))),
            ("Run", lambda: self.resolve_turn(("run",))),
        ])

    def show_fight_menu(self):
        actions = []
        for m in self.player.moves:
            label = f"{m.name} ({m.mp_cost} MP)" if m.mp_cost else m.name
            actions.append((label, lambda m=m: self.choose_move(m)))
        actions.append(("Back", self.show_main_menu))
        self.set_actions(actions)

    def show_bag_menu(self):
        actions = [(f"{n} x{c}", lambda n=n: self.resolve_turn(("item", n)))
                   for n, c in self.player.consumables.items() if c > 0]
        actions.append(("Back", self.show_main_menu))
        self.set_actions(actions)

    def choose_move(self, move):
        if self.player.mp < move.mp_cost:
            self.log("Not enough MP!", "bad")
            return
        self.resolve_turn(("attack", move))

    def resolve_turn(self, action):
        """Run one full round. Attacks are ordered by speed; other actions go first."""
        self.set_actions([])
        if action[0] == "attack" and self.enemy.speed > self.player.speed:
            order = ["enemy", "player"]
        else:
            order = ["player", "enemy"]

        for who in order:
            if who == "player":
                self.player_acts(action)
                if not self.in_battle:  # ran away
                    self.refresh_all()
                    return
                if self.enemy.hp <= 0:
                    self.win_battle()
                    return
            else:
                self.enemy_acts()
                if self.player.hp <= 0:
                    self.lose_battle()
                    return

        self.defending = False
        self.refresh_all()
        self.show_main_menu()

    def player_acts(self, action):
        p, e = self.player, self.enemy
        kind = action[0]

        if kind == "attack":
            move = action[1]
            p.mp -= move.mp_cost
            self.log(f"You use {move.name}!")
            if random.randint(1, 100) > move.accuracy:
                self.log("Your attack missed!")
                return
            mult = 1.0
            if move.element == e.weak:
                mult = 1.5
                self.log("It's super effective!", "good")
            elif move.element == e.resist:
                mult = 0.5
                self.log("It's not very effective...")
            dmg, crit = calc_damage(p.level, move.power, p.attack, e.defense, mult)
            if crit:
                self.log("A critical hit!", "good")
            e.hp = max(0, e.hp - dmg)
            self.log(f"{e.name} takes {dmg} damage.", "good")

        elif kind == "item":
            self.apply_item(action[1])

        elif kind == "defend":
            self.defending = True
            self.log("You brace yourself for the next attack.")

        elif kind == "run":
            chance = min(0.95, p.speed / (p.speed + e.speed) + 0.2)
            if random.random() < chance:
                self.log("You got away safely!", "info")
                self.end_battle()
            else:
                self.log("You couldn't escape!", "bad")

    def enemy_acts(self):
        p, e = self.player, self.enemy
        move = random.choice(e.moves)
        self.log(f"{e.name} uses {move.name}!")
        if random.randint(1, 100) > move.accuracy:
            self.log(f"{e.name}'s attack missed!")
            return
        dmg, crit = calc_damage(e.level, move.power, e.attack, p.defense)
        if crit:
            self.log("A critical hit!", "bad")
        if self.defending:
            dmg = max(1, dmg // 2)
            self.log("You block part of the blow!")
        p.hp = max(0, p.hp - dmg)
        self.log(f"You take {dmg} damage.", "bad")

    def win_battle(self):
        p, e = self.player, self.enemy
        self.log(f"{e.name} was defeated", "good")
        gold = random.randint(*e.gold)
        p.gold += gold
        self.log(f"You gain {e.xp} XP and {gold} gold.", "good")
        for msg in p.gain_xp(e.xp):
            self.log(msg, "good")

        if random.random() < LOOT_POTION_CHANCE:
            name = random.choice(list(CONSUMABLES))
            p.consumables[name] = p.consumables.get(name, 0) + 1
            self.log(f"The enemy dropped a {name}!", "good")
        if random.random() < LOOT_EQUIPMENT_CHANCE:
            options = [it for it in EQUIPMENT.values() if it not in p.owned]
            if options:
                drop = random.choice(options)
                p.owned.append(drop)
                self.log(f"You found a {drop.name}! ({drop.summary()})", "good")
        self.end_battle()

    def lose_battle(self):
        p = self.player
        self.log("You collapse from your wounds...", "bad")
        lost = p.gold // 2
        p.gold -= lost
        p.hp = max(1, p.max_hp // 2)
        p.mp = p.max_mp // 2
        self.pos = list(START_POS)
        self.reveal()
        self.log(f"You wake up in town. You lost {lost} gold.", "bad")
        self.end_battle()

    def end_battle(self):
        self.in_battle = False
        self.enemy = None
        self.defending = False
        self.show_explore_panel()
        self.refresh_all()