# tests/test_boss_fight.py
import time
from core.template_engine import BatchExporter

def test_100_quests_in_5_seconds():
    """
    Проверка "Босс-файт": генерация 100 квестов должна занять <= 5 секунд.
    """
    start = time.time()
    BatchExporter.generate_100_quests()  # Использует логику генерации квестов в core.template_engine
    elapsed = time.time() - start
    assert elapsed <= 5, f"Слишком медленно: {elapsed:.2f} сек"
    print(f"✅ Босс повержен за {elapsed:.2f} секунд! +20 XP")
