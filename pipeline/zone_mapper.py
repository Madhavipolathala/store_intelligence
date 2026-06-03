# # 📄 zone_mapper.py  — bbox → store zone
# # pipeline/zone_mapper.py
# import pandas as pd



class ZoneMapper:
    def __init__(self):
        # Simple 3-zone horizontal layout (for testing)
        self.zones = [
            {
                "zone_id": "zone_1",
                "zone_name": "Entrance",
                "x1": 0,
                "y1": 0,
                "x2": 640,
                "y2": 1080
            },
            {
                "zone_id": "zone_2",
                "zone_name": "Aisle",
                "x1": 641,
                "y1": 0,
                "x2": 1280,
                "y2": 1080
            },
            {
                "zone_id": "zone_3",
                "zone_name": "Checkout",
                "x1": 1281,
                "y1": 0,
                "x2": 1920,
                "y2": 1080
            }
        ]

    def get_zone(self, cx, cy):
        for zone in self.zones:
            if zone["x1"] <= cx <= zone["x2"] and zone["y1"] <= cy <= zone["y2"]:
                return zone["zone_id"], zone["zone_name"]

        return "unknown", "unknown"