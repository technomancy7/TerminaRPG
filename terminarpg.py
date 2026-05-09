import time
import json
import os
import sys
import random
import readline
from termina_baseworld import BaseWorld


world = BaseWorld()

APP_PATH = os.path.dirname(os.path.realpath(__file__))+"/"

# --- Configuration & Data ---
SAVE_FILE = "terminarpg.json"

DEFAULT_PLAYER = {
    "name": "Hero",
    "sex": "female",
    "race": "human",
    "level": 1,
    "xp": 0,
    "inventory": {"gold": 0},
    "skills": {
        "mining": 1,
        "woodcutting": 1,
        "fishing": 1,
        "cooking": 1,
        "combat": 1
    },
    "current_activity": None, # Name of activity
    "finish_time": 0          # Unix timestamp
}



def load_player():
    if os.path.exists(APP_PATH+SAVE_FILE):
        with open(APP_PATH+SAVE_FILE, "r") as f:
            return json.load(f)
    return DEFAULT_PLAYER.copy()

def save_player(player):
    with open(APP_PATH+SAVE_FILE, "w") as f:
        json.dump(player, f, indent=4)

# Inventory
def get_item_count(player, itemname):
    if not player["inventory"].get(itemname):
        return 0

    return player["inventory"][itemname]

def add_item(player, itemname, count = 1):
    if type(count) == list:
        count = random.randint(count[0], count[1])

    if count == 0:
        return player

    if not player["inventory"].get(itemname):
        player["inventory"][itemname] = 0

    player["inventory"][itemname] += count
    print(f"Got item: {itemname} x{count} (Total: {player['inventory'][itemname]})")
    return player

def remove_item(player, itemname, count = 1):
    if not player["inventory"].get(itemname):
        return player

    if type(count) == list:
        count = random.randint(count[0], count[1])

    if count == 0:
        return player

    player["inventory"][itemname] -= count

    if player["inventory"][itemname] < 0:
       player["inventory"][itemname] = 0

    print(f"Lost item: {itemname} x{count} (Total: {player['inventory'][itemname]})")
    return player

def add_xp(player, xp):
    player["xp"] += xp
    print(f"Got xp: {xp} (Total: {player['xp']})")
    return player


def check_progress(player):
    """Checks if the current activity is finished."""
    if not player["current_activity"]:
        return False

    now = time.time()
    if now >= player["finish_time"]:
        act_name = player["current_activity"]
        _, act_data = world.find(act_name)

        # Reward player
        if act_data.get("resource"):
            if type(act_data["resource"]) == list:
                r = random.choice(act_data["resource"])
                player = add_item(player, r["name"], r["count"])
            else:
                player = add_item(player, act_data["resource"]["name"], act_data["resource"]["count"])

        if act_data.get("resources"):
            for res in act_data['resources']:
                if res.get('odds'):
                    if random.randint(0, 100) <= res['odds']:
                        player = add_item(player, res["name"], res["count"])
                else:
                    player = add_item(player, res["name"], res["count"])

        if act_data.get("event") and world.all_events.get(act_data['event']):
            player = world.all_events.get(act_data['event'])(player)

        player = add_xp(player, act_data["xp"])

        print(f"\n[COMPLETED] You finished {act_name}!")

        player["current_activity"] = None
        player["finish_time"] = 0
        save_player(player)
        return True
    else:
        remaining = int(player["finish_time"] - now)
        fm = time.strftime("%d %b %Y %H:%M:%S", time.gmtime(player["finish_time"]))
        print(f"[BUSY] Still {player['current_activity']} until {fm}... ({remaining}s left)")
        return False

def quit_activity(player):
    print("[ENDED] Abandoned current activity.")
    player["current_activity"] = None
    player["finish_time"] = 0
    save_player(player)

def start_activity(player, activity_name):
    if player["current_activity"]:
        print(f"You are already busy {player['current_activity']}!")
        return

    name, act = world.find(activity_name)

    if not act:
        print(f"Unknown activity {activity_name}. Try: {', '.join(world.all_activities.keys())}")
        return

    player["current_activity"] = name
    player["finish_time"] = time.time() + act["duration"]
    save_player(player)
    print(f"[STARTED] {act['msg']} (Takes {act['duration']}s)")

def show_stats(player):
    print("\n--- PLAYER STATS ---")
    print(f"{player['name']}, a {player['sex']} {player['race']}")
    print(f"Level: {player['level']} | XP: {player['xp']}")
    print(f"Inventory: {player['inventory']}")
    if player["current_activity"]:
        rem = max(0, int(player["finish_time"] - time.time()))
        print(f"Status: {player['current_activity']} ({rem}s left)")
    else:
        print("Status: Idle")
    print("--------------------\n")

def handle_cmd(player, line):
    cmd = line.split(" ")[0]
    args = " ".join(line.split(" ")[1:])

    match cmd:
        case "":
            pass

        case "set":
            key = args.split(" ")[0]
            v = " ".join(args.split(" ")[1:])

            if key == "name":
                player["name"] = v.title()
                print(f"[EDIT] Name is now {v}")
                save_player(player)

            if key == "sex":
                if v in ["f", "fem", "female", "woman", "girl"]:
                    player["sex"] = "female"
                    print(f"[EDIT] Sex is now female")
                    save_player(player)
                elif v in ["m", "male", "man", "boy"]:
                    player["sex"] = "female"
                    print(f"[EDIT] Sex is now male")
                    save_player(player)

            if key == "race":
                player["race"] = v
                print(f"[EDIT] Race is now {v}")
                save_player(player)
        case "exit":
            quit()

        case "stats":
            show_stats(player)

        case "abandon":
            quit_activity(player)

        case  "do" | "run":
            start_activity(player, args)

        case "help":
            print(f"Commands: stats, exit, {', '.join(ACTIVITIES.keys())}")

        case "install":
            with open(os.path.expanduser("~/.local/bin/termina"), "w") as f:
                f.write(f"#!/bin/env bash\npython3 {APP_PATH}terminarpg.py $*")
            os.system(f"chmod +x {os.path.expanduser('~/.local/bin/termina')}")
            print("Installed shortcut.")

        case _:
            print("Invalid command.")


def main_shell(player):
    print("Welcome to the Terminal Idle RPG! (Type 'exit' to quit, 'help' for info)")

    while True:
        check_progress(player)
        handle_cmd(player, input("> ").lower().strip())



if __name__ == "__main__":
    p = load_player()
    check_progress(p)

    if len(sys.argv) > 1:
        arg = " ".join(sys.argv[1:]).lower()
        ac = world.find(arg)
        if ac:
            start_activity(p, arg)
        else:
            handle_cmd(p, arg)

    else:
        main_shell(p)
