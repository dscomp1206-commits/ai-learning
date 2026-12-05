# Математическое ожидание суммы в одном конверте.
# Условие: 10% конвертов — по 1000 руб., 20% — по 500,
# 30% — по 200, 40% — по 100.

# Словарь «сумма в конверте: сколько процентов таких конвертов».
envelopes = {
    1000: 10,
    500: 20,
    200: 30,
    100: 40,
}

# Ожидание — сумма вкладов каждой суммы: сумма × доля таких конвертов.
# Доли берём в процентах, поэтому результат делим на 100.
expected = 0
for amount, percent in envelopes.items():
    part = amount * percent / 100
    print(amount, "руб. —", percent, "% конвертов, вклад в среднее:", part, "руб.")
    expected = expected + part

print("Математическое ожидание:", expected, "руб.")

# Проверка на опыте: раздаём 100 000 случайных конвертов
# с теми же процентами и смотрим, чему равно среднее.
import random

amounts = list(envelopes)
percents = list(envelopes.values())
sample = random.choices(amounts, weights=percents, k=100_000)
average = sum(sample) / len(sample)

print("Среднее по 100 000 случайным конвертам:", round(average, 2), "руб.")
