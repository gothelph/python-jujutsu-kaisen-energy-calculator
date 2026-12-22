import argparse
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Technique:
    name: str
    cost: int
    repetitions: int


@dataclass(frozen=True)
class Result:
    technique: Technique
    rest_turns: int
    energy: int


def amount(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("нужно целое число") from error
    if not 0 <= number <= 1_000_000:
        raise argparse.ArgumentTypeError("допустимо от 0 до 1000000")
    return number


def technique(value: str) -> Technique:
    match = re.fullmatch(r"([^=]+)=([0-9]{1,7})(?:x([0-9]{1,4}))?", value)
    if not match:
        raise argparse.ArgumentTypeError("формат — название=стоимость или название=стоимостьxповторы")
    name, cost, repeats = match.groups()
    repetitions = int(repeats or "1")
    if not name.strip() or not 1 <= int(cost) <= 1_000_000 or not 1 <= repetitions <= 1000:
        raise argparse.ArgumentTypeError("нужны название, стоимость от 1 и до 1000 повторов")
    return Technique(name.strip(), int(cost), repetitions)


def plan(capacity: int, energy: int, recovery: int, moves: list[Technique]) -> list[Result]:
    report = []
    for move in moves:
        if move.cost > capacity:
            raise ValueError(f"стоимость «{move.name}» выше вместимости запаса")
        rest_turns = 0
        for _ in range(move.repetitions):
            missing = move.cost - energy
            if missing > 0:
                if recovery == 0:
                    raise ValueError(f"для «{move.name}» не хватает {missing} ед. энергии, восстановления нет")
                rest = (missing + recovery - 1) // recovery
                rest_turns += rest
                energy = min(capacity, energy + rest * recovery)
            energy -= move.cost
        report.append(Result(move, rest_turns, energy))
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Магическая битва — план расхода проклятой энергии.")
    parser.add_argument("--capacity", required=True, type=amount, help="максимум энергии")
    parser.add_argument("--start", type=amount, help="начальная энергия, по умолчанию максимум")
    parser.add_argument("--recovery", type=amount, default=10, help="пополнение за ход отдыха")
    parser.add_argument("--technique", required=True, type=technique, action="append",
                        metavar="ИМЯ=ЦЕНА[xПОВТОРЫ]")
    args = parser.parse_args()
    energy = args.capacity if args.start is None else args.start

    if args.capacity == 0 or energy > args.capacity:
        parser.error("максимум должен быть больше нуля, начальная энергия не должна его превышать")

    total_casts = sum(move.repetitions for move in args.technique)
    if total_casts > 10_000:
        parser.error("суммарно допустимо до 10000 применений")
    try:
        results = plan(args.capacity, energy, args.recovery, args.technique)
    except ValueError as error:
        parser.error(str(error))

    for result in results:
        print(f"{result.technique.name} × {result.technique.repetitions} — отдых {result.rest_turns}, "
              f"остаток энергии {result.energy}.")
    total_rest = sum(result.rest_turns for result in results)
    spent = sum(move.cost * move.repetitions for move in args.technique)
    print(f"Ходов с учётом отдыха — {total_casts + total_rest}. Потрачено энергии — {spent}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
