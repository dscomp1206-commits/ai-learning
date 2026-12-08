r"""Консольный чат с языковой моделью через API.

Настройки читаются из файла .env в корне проекта (образец — .env.example):
    LLM_API_KEY   — ключ провайдера
    LLM_BASE_URL  — адрес API, совместимого с OpenAI (пусто = адрес OpenAI по умолчанию)
    LLM_MODEL     — название модели

Запуск: .\.venv\Scripts\python.exe .\day02\llm_chat.py
Выход: пустая строка или Ctrl+C.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

api_key = os.environ.get("LLM_API_KEY")
base_url = os.environ.get("LLM_BASE_URL") or None
model = os.environ.get("LLM_MODEL")

if not api_key or not model:
    sys.exit("Заполните LLM_API_KEY и LLM_MODEL в файле .env (образец — .env.example).")

client = OpenAI(api_key=api_key, base_url=base_url)

# История диалога: модель получает её целиком на каждый запрос.
# Системный промпт берём из .env; если его там нет — используем запасной.
system_prompt = os.environ.get(
    "SYSTEM_PROMPT", "Ты точный ассистент. Отвечай кратко, на русском."
)
history = [
    {"role": "system", "content": system_prompt},
]

total_in = total_out = 0
shown_raw = False

print(f"Модель: {model}. Пустая строка или Ctrl+C — выход.")
while True:
    try:
        user = input("\nВы: ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if not user:
        break

    history.append({"role": "user", "content": user})
    try:
        response = client.chat.completions.create(
            model=model,
            messages=history,
            max_tokens=5,
            # Выключаем внутренние «размышления» модели:
            # иначе она тратит токены на черновик перед ответом.
            extra_body={"thinking": {"type": "disabled"}},
        )
    except Exception as e:
        history.pop()  # неудавшийся запрос не оставляем в истории
        print(f"\n[ошибка API: {e}]")
        continue
    answer = response.choices[0].message.content
    history.append({"role": "assistant", "content": answer})

    if not shown_raw:
        # Первый ответ показываем целиком: видно, из чего состоит ответ API.
        print("\n--- Необработанный ответ API ---")
        print(response.model_dump_json(indent=2))
        print("--- Конец ответа ---")
        shown_raw = True

    usage = response.usage
    tokens_in = usage.prompt_tokens if usage else 0
    tokens_out = usage.completion_tokens if usage else 0
    total_in += tokens_in
    total_out += tokens_out
    print(f"\nМодель: {answer}")
    print(
        f"[токены — вход: {tokens_in}, выход: {tokens_out}; "
        f"всего за диалог — вход: {total_in}, выход: {total_out}]"
    )

print(f"\nВсего токенов — вход: {total_in}, выход: {total_out}")
