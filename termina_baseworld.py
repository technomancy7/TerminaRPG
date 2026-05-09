class BaseWorld:
    def slime_end(self, player):
        print("Slime was defeated, the day is saved.")
        return player

    def find(self, name):
        if self.all_activities.get(name):
            return name, self.all_activities[name]

        for n, act in self.all_activities.items():
            if name.lower() in act.get('aliases', []):
                return n, act

        return None

    def __init__(self):
        self.all_events = {
            "slime end": self.slime_end
        }

        self.all_activities = {
            "mining": {
                "duration": 30,
                "resource": {"count": 5, "name": "copper ore"},
                "xp": 10,
                "msg": "Mining deep in the caves...",
                "aliases": ["mines"]
            },
            "woodcutting": {
                "duration": 20,
                "resource": {"count": 5, "name": "wood"},
                "xp": 5,
                "msg": "Chopping down ancient oaks..."
            },
            "hunting": {
                "duration": 100,
                "resources": [{"count": [0, 5], "name": "meat", "odds": 50}, {"name": "pelts", "count": [0, 5], "odds": 50}],
                "xp": 3,
                "msg": "Going hunting..."
            },
            "fishing": {
                "duration": 100,
                "resources": [{"count": [0, 3], "name": "fish", "odds": 50}, {"name": "junk", "count": 1, "odds": 50}],
                "xp": 3,
                "msg": "Casting a line into the lake..."
            },
            "dungeon caves": {
                "duration": 1000,
                "resources": [
                    {"count": [1, 10], "name": "common treasure", "odds": 60},
                    {"count": [1, 4], "name": "rare treasure", "odds": 30},
                    {"count": 1, "name": "legendary treasure", "odds": 10},
                ],
                "xp": 50,
                "msg": "Slaying monsters in the dark..."
            },
            "battle slime": {
                "duration": 1000,
                "resource": None,
                "xp": 50,
                "msg": "Fighting a slime...",
                "event": "slime end"
            }
        }
