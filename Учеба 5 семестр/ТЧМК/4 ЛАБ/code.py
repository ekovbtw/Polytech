import json
import math
import os
import random
import time
from collections import deque

A = 13
B = 3
P = 50091786122438801387
Q = 25045893061219400693

RHO_RUN_TIME_LIMIT_SECONDS = 10800
RHO_CHECKPOINT_INTERVAL = 5_000_000
RHO_TIME_CHECK_INTERVAL = 10_000
RHO_PROGRESS_INTERVAL = 1_000_000
RHO_MAX_RESTARTS = 1000

BSGS_MAX_STEPS = 1_000_000
BSGS_TIME_LIMIT_SECONDS = 600

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(BASE_DIR, "output.txt")
CHECKPOINT_FILE = os.path.join(BASE_DIR, "pollard_checkpoint.json")


def log(out, text=""):
    out.write(str(text) + "\n")
    out.flush()


def format_time(seconds):
    return f"{seconds:.2f} сек. ({seconds / 3600:.2f} ч.)"


def pollard_step(state, a, b, p, q):
    c, u, v = state

    if c <= p // 2:
        return (c * a % p, (u + 1) % q, v)

    return (c * b % p, u, (v + 1) % q)


def solve_linear_congruence(coef, rhs, modulus):
    coef %= modulus
    rhs %= modulus
    g = math.gcd(coef, modulus)

    if rhs % g != 0:
        return []

    if g > 10000:
        return None

    reduced_modulus = modulus // g

    if reduced_modulus == 1:
        x0 = 0
    else:
        x0 = ((rhs // g) * pow(coef // g, -1, reduced_modulus)) % reduced_modulus

    return [(x0 + j * reduced_modulus) % modulus for j in range(g)]


def write_rho_samples(out, title, samples, x, q):
    log(out, title)
    log(out, "Итерация | c | d | log_a(c) | log_a(d)")

    for i, c, d, u1, v1, u2, v2 in samples:
        lc = f"{u1}+{v1}*x"
        ld = f"{u2}+{v2}*x"

        if x is not None:
            lc += f" = {(u1 + v1 * x) % q}"
            ld += f" = {(u2 + v2 * x) % q}"

        log(out, f"{i} | {c} | {d} | {lc} | {ld}")


def create_attempt_state(attempt, a, b, p, q, total_iterations, elapsed_seconds):
    if attempt == 1:
        u0, v0 = 2, 2
    else:
        rng = random.Random(20261125 + attempt)
        u0 = rng.randrange(q)
        v0 = rng.randrange(q)

    c0 = pow(a, u0, p) * pow(b, v0, p) % p

    return {
        "version": 1,
        "parameters": {"a": a, "b": b, "p": p, "q": q},
        "attempt": attempt,
        "u0": u0,
        "v0": v0,
        "slow": [c0, u0, v0],
        "fast": [c0, u0, v0],
        "local_iterations": 0,
        "total_iterations": total_iterations,
        "elapsed_seconds": elapsed_seconds,
        "first_samples": [],
        "tail_samples": []
    }


def save_checkpoint(state):
    temporary_file = CHECKPOINT_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False)
        file.flush()
        os.fsync(file.fileno())

    os.replace(temporary_file, CHECKPOINT_FILE)


def load_checkpoint(a, b, p, q):
    with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
        state = json.load(file)

    expected = {"a": a, "b": b, "p": p, "q": q}

    if state.get("version") != 1 or state.get("parameters") != expected:
        raise ValueError("Файл контрольной точки не соответствует текущему варианту.")

    return state


def pollard_rho(a, b, p, q, out):
    log(out, "\n" + "=" * 60)
    log(out, "РО-МЕТОД ПОЛЛАРДА")
    log(out, "=" * 60)

    if os.path.exists(CHECKPOINT_FILE):
        state = load_checkpoint(a, b, p, q)
        log(out, "Найдена контрольная точка. Продолжаем вычисления.")
        log(out, f"Попытка: {state['attempt']}")
        log(out, f"Итерация попытки: {state['local_iterations']}")
        log(out, f"Всего итераций: {state['total_iterations']}")
        log(out, f"Медленный бегун: {state['slow']}")
        log(out, f"Быстрый бегун: {state['fast']}")
    else:
        state = create_attempt_state(1, a, b, p, q, 0, 0.0)
        save_checkpoint(state)
        log(out, "Создана новая контрольная точка.")

    run_started = time.perf_counter()
    elapsed_before_run = state["elapsed_seconds"]

    while state["attempt"] <= RHO_MAX_RESTARTS:
        slow = tuple(state["slow"])
        fast = tuple(state["fast"])
        local_iterations = state["local_iterations"]
        total_iterations = state["total_iterations"]
        first_samples = list(state["first_samples"])
        tail_samples = deque(state["tail_samples"], maxlen=5)
        attempt = state["attempt"]
        found_x = None
        restart_attempt = False

        while True:
            slow = pollard_step(slow, a, b, p, q)
            fast = pollard_step(fast, a, b, p, q)
            fast = pollard_step(fast, a, b, p, q)

            local_iterations += 1
            total_iterations += 1

            record = (
                local_iterations,
                slow[0], fast[0],
                slow[1], slow[2],
                fast[1], fast[2]
            )

            if len(first_samples) < 5:
                first_samples.append(record)
            tail_samples.append(record)

            if slow[0] == fast[0]:
                log(out, "\nОбнаружена коллизия.")
                log(out, f"u1 = {slow[1]}, v1 = {slow[2]}")
                log(out, f"u2 = {fast[1]}, v2 = {fast[2]}")

                coef = (slow[2] - fast[2]) % q
                rhs = (fast[1] - slow[1]) % q
                log(out, f"Линейное сравнение: {coef} * x = {rhs} (mod {q})")

                solutions = solve_linear_congruence(coef, rhs, q)

                if solutions is not None:
                    for candidate in solutions:
                        if 0 <= candidate < q and pow(a, candidate, p) == b % p:
                            found_x = candidate
                            break

                if found_x is not None:
                    elapsed = elapsed_before_run + time.perf_counter() - run_started
                    write_rho_samples(out, "Первые значения успешной попытки:", first_samples, found_x, q)
                    write_rho_samples(out, "Последние значения успешной попытки:", list(tail_samples), found_x, q)
                    log(out, f"\nНайдено x = {found_x}")
                    log(out, f"Проверка a^x mod p = {pow(a, found_x, p)}")
                    log(out, f"Итераций в успешной попытке: {local_iterations}")
                    log(out, f"Всего итераций: {total_iterations}")
                    log(out, f"Суммарное время: {format_time(elapsed)}")

                    if os.path.exists(CHECKPOINT_FILE):
                        os.remove(CHECKPOINT_FILE)

                    return found_x

                log(out, "Коллизия вырожденная или не дала проверяемого решения. Начинаем новую попытку.")
                write_rho_samples(out, "Первые значения неудачной попытки:", first_samples, None, q)
                write_rho_samples(out, "Последние значения неудачной попытки:", list(tail_samples), None, q)

                attempt += 1
                state = create_attempt_state(
                    attempt, a, b, p, q,
                    total_iterations,
                    elapsed_before_run + time.perf_counter() - run_started
                )
                save_checkpoint(state)
                restart_attempt = True
                break

            elapsed_this_run = time.perf_counter() - run_started

            if local_iterations % RHO_CHECKPOINT_INTERVAL == 0:
                state.update({
                    "slow": list(slow),
                    "fast": list(fast),
                    "local_iterations": local_iterations,
                    "total_iterations": total_iterations,
                    "elapsed_seconds": elapsed_before_run + elapsed_this_run,
                    "first_samples": first_samples,
                    "tail_samples": list(tail_samples)
                })
                save_checkpoint(state)

            if local_iterations % RHO_PROGRESS_INTERVAL == 0:
                log(out, f"Попытка {attempt}: {local_iterations} итераций; всего {total_iterations}; время текущего запуска {format_time(elapsed_this_run)}")

            if local_iterations % RHO_TIME_CHECK_INTERVAL == 0:
                if elapsed_this_run >= RHO_RUN_TIME_LIMIT_SECONDS:
                    state.update({
                        "slow": list(slow),
                        "fast": list(fast),
                        "local_iterations": local_iterations,
                        "total_iterations": total_iterations,
                        "elapsed_seconds": elapsed_before_run + elapsed_this_run,
                        "first_samples": first_samples,
                        "tail_samples": list(tail_samples)
                    })
                    save_checkpoint(state)

                    elapsed_total = state["elapsed_seconds"]
                    rate = total_iterations / elapsed_total if elapsed_total else 0
                    expected_iterations = 2.82 * math.sqrt(q) / 3
                    remaining = max(0, expected_iterations - total_iterations) / rate if rate else 0

                    write_rho_samples(out, "Первые значения текущей попытки:", first_samples, None, q)
                    write_rho_samples(out, "Последние значения текущей попытки:", list(tail_samples), None, q)
                    log(out, "\nЛимит времени текущего запуска достигнут.")
                    log(out, f"Сохранена контрольная точка: {CHECKPOINT_FILE}")
                    log(out, f"Попытка: {attempt}")
                    log(out, f"Итерация попытки: {local_iterations}")
                    log(out, f"Всего итераций: {total_iterations}")
                    log(out, f"Суммарное время: {format_time(elapsed_total)}")
                    log(out, f"Средняя скорость: {rate:.2f} итераций/сек.")
                    log(out, f"Оценка оставшегося времени: {format_time(remaining)}")
                    log(out, "Для продолжения запустите code.py повторно.")
                    return None

        if restart_attempt:
            continue

    log(out, f"Достигнут лимит перезапусков: {RHO_MAX_RESTARTS}.")
    log(out, f"Контрольная точка сохранена в {CHECKPOINT_FILE}.")
    return None


def gelfond(a, b, p, q, out):
    log(out, "\n" + "=" * 60)
    log(out, "МЕТОД ГЕЛЬФОНДА")
    log(out, "=" * 60)

    started = time.perf_counter()
    deadline = started + BSGS_TIME_LIMIT_SECONDS

    s = math.isqrt(q) + 1
    giant_count = (q + s - 1) // s
    factor = pow(a, -s, p)

    log(out, f"s = {s}")
    log(out, f"Количество элементов первой последовательности: {s}")
    log(out, f"Количество элементов второй последовательности: {giant_count}")

    baby = {}
    baby_first = []
    baby_tail = deque(maxlen=5)
    value = 1
    baby_done = 0
    baby_started = time.perf_counter()

    for t in range(min(s, BSGS_MAX_STEPS)):
        if time.perf_counter() >= deadline:
            break
        baby[value] = t
        record = (t, value)
        if len(baby_first) < 5:
            baby_first.append(record)
        baby_tail.append(record)
        value = value * a % p
        baby_done += 1

    baby_time = time.perf_counter() - baby_started
    log(out, f"Построено малых шагов: {baby_done}")
    log(out, f"Первые элементы: {baby_first}")
    log(out, f"Последние элементы: {list(baby_tail)}")
    log(out, f"Время построения: {format_time(baby_time)}")

    giant_first = []
    giant_tail = deque(maxlen=5)
    giant = b % p
    giant_done = 0
    found_x = None
    giant_started = time.perf_counter()

    for k in range(min(giant_count, BSGS_MAX_STEPS)):
        if time.perf_counter() >= deadline:
            break
        record = (k, giant)
        if len(giant_first) < 5:
            giant_first.append(record)
        giant_tail.append(record)
        giant_done += 1

        if giant in baby:
            t = baby[giant]
            candidate = k * s + t
            if 0 <= candidate < q and pow(a, candidate, p) == b % p:
                found_x = candidate
                break

        giant = giant * factor % p

    giant_time = time.perf_counter() - giant_started
    elapsed = time.perf_counter() - started

    log(out, f"Построено больших шагов: {giant_done}")
    log(out, f"Первые элементы: {giant_first}")
    log(out, f"Последние элементы: {list(giant_tail)}")
    log(out, f"Время построения: {format_time(giant_time)}")

    if found_x is not None:
        log(out, f"Найдено совпадение: x = {found_x}")
        log(out, f"Проверка a^x mod p = {pow(a, found_x, p)}")
        log(out, f"Общее время: {format_time(elapsed)}")
        return found_x

    estimated_memory_gib = s * 120 / (1024 ** 3)
    log(out, "Полный дискретный логарифм методом Гельфонда не найден.")
    log(out, f"Ограничение шагов: {BSGS_MAX_STEPS}")
    log(out, f"Оценка памяти полной таблицы (приблизительно): {estimated_memory_gib:.2f} ГиБ")
    log(out, f"Общее время: {format_time(elapsed)}")
    return None


def main():
    resuming = os.path.exists(CHECKPOINT_FILE)
    mode = "a" if resuming else "w"

    with open(OUTPUT_FILE, mode, encoding="utf-8") as out:
        if not resuming:
            log(out, "ЛАБОРАТОРНАЯ РАБОТА №4")
            log(out, f"a = {A}")
            log(out, f"b = {B}")
            log(out, f"p = {P}")
            log(out, f"q = {Q}")
            log(out, f"Проверка a^q mod p = {pow(A, Q, P)}")
            log(out, f"Проверка b^q mod p = {pow(B, Q, P)}")
            gelfond_result = gelfond(A, B, P, Q, out)
            log(out, f"Результат метода Гельфонда: {gelfond_result}")
        else:
            log(out, "\nПРОДОЛЖЕНИЕ ВЫЧИСЛЕНИЙ ПО КОНТРОЛЬНОЙ ТОЧКЕ")

        rho_result = pollard_rho(A, B, P, Q, out)
        log(out, f"Результат ро-метода Полларда в этом запуске: {rho_result}")

        if rho_result is not None:
            log(out, f"Финальная проверка: {pow(A, rho_result, P)} == {B % P}")


if __name__ == "__main__":
    main()
