"""Быстрая проверка: какие модели отвечают.

Пробует модели из списка по очереди, при ошибке 429 повторяет до 3 раз.
Запуск: .venv/Scripts/python.exe day02/test_model.py
Можно проверить конкретные: .venv/Scripts/python.exe day02/test_model.py glm-5.3-flash
"""

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"])

candidates = sys.argv[1:] or ["glm-4.7-flash", "glm-4.5-flash"]

for name in candidates:
    print(f"Проверяю {name}...")
    for attempt in range(1, 5):
        try:
            r = client.chat.completions.create(
                model=name,
                messages=[{"role": "user", "content": "Скажи привет одним словом"}],
                max_tokens=200,
            )
        except RateLimitError:
            print(f"  попытка {attempt}: 429, подожду 12 секунд")
            time.sleep(12)
            continue
        except Exception as e:
            print(f"  ошибка: {e}")
            break
        print(f"  OK: {r.choices[0].message.content.strip()} (токенов: {r.usage.total_tokens})")
        break
    else:
        print("  все 3 попытки исчерпаны")
