class XPManager:
    LEVELS = [("Ученик", 0), ("Мастер пергаментов", 50), ("Архимаг документов", 100)]

    def __init__(self):
        self.state = {"level_name": "Ученик", "xp": 0}

    def add_event(self, event: str):
        if event == "create_quest":
            self.state["xp"] += 3
        elif event == "export_quest":
            self.state["xp"] += 2
        elif event == "save_map":
            self.state["xp"] += 5
        self._update_level()

    def _update_level(self):
        xp = self.state["xp"]
        for name, threshold in reversed(self.LEVELS):
            if xp >= threshold:
                self.state["level_name"] = name
                break

    def get_progress_to_next_level(self) -> int:
        xp = self.state["xp"]
        for name, threshold in self.LEVELS:
            if xp < threshold:
                prev = 0
                break
            prev = threshold
        next_threshold = next((t for n,t in self.LEVELS if t > xp), xp)
        progress = int((xp - prev) / max(1, next_threshold - prev) * 100)
        return min(progress, 100)
