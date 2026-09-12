import random  # модуль для случайных чисел. Для урона, шансов, порядка атаки.


class Character:
    """
    Базовый (родительский) класс всех персонажей.
    """

    def __init__(self, name, hp, attack, defense):
        # __init__ — конструктор, вызывается при создании объекта
        self.name = name          # имя персонажа
        self._hp = hp             # текущее здоровье (одно _ = «внутреннее, не трогать снаружи»)
        self._max_hp = hp         # максимальное HP — нужно для лечения
        self._attack = attack     # сила атаки
        self._defense = defense   # защита, уменьшает входящий урон

    def is_alive(self):
        # Проверяем что персонаж жив. Возвращает True, пока HP больше нуля
        return self._hp > 0

    def take_damage(self, damage):
        # Наносим урон с учётом защиты, возвращаем фактический урон
        real_damage = max(1, damage - self._defense)  # минимум 1 — защита не спасает полностью
        self._hp = self._hp - real_damage              # вычитаем урон
        if self._hp < 0:                               # проверка HP на то ушло оно в минус
            self._hp = 0                               # если HP ушло в минус, то значению присваивается 0
        return real_damage                             # отдаём наружу, чтобы напечатать

    def attack(self, target):
        # Базовая атака. Наследники могут переопределить этот метод.
        damage = random.randint(self._attack - 3, self._attack + 3)  # разброс урона
        dealt = target.take_damage(damage)                            # наносим урон цели
        print(f"  {self.name} бьёт {target.name} на {dealt} урона "
              f"(HP {target.name}: {target._hp})")

    def __str__(self):
        # __str__ — что печатать, если объект передать в print()
        # self.__class__.__name__ даёт имя класса: "Orc", "Elf", "Human"
        return f"{self.__class__.__name__} {self.name} [{self._hp}/{self._max_hp} HP]"

    """
    Наследники переопределяют attack() и take_damage() — это полиморфизм.
    """
# ---------- Наследники ----------

class Orc(Character):
    """Орк — сильный, иногда впадает в ярость (критический удар)."""

    def attack(self, target):
        # random.random() даёт число от 0 до 1, значит 0.3 = 30% шанс
        if random.random() < 0.3:
            damage = random.randint(self._attack, self._attack + 10)  # усиленный урон
            dealt = target.take_damage(damage)                        # наносим урон цели
            print(f"  {self.name} в ЯРОСТИ бьёт {target.name} на {dealt} урона! "
                  f"(HP {target.name}: {target._hp})")
        else:
            # super() — вызов метода родителя (обычная атака)
            super().attack(target)


class Elf(Character):
    """Эльф — ловкий, иногда уклоняется от ударов."""

    def take_damage(self, damage):
        # Переопределяем получение урона, добавляем шанс уклонения
        if random.random() < 0.25:  # 25% шанс
            print(f"  {self.name} уклонился от атаки!")
            return 0                # урона нет
        # Не уклонился — вызываем обычную логику родителя
        return super().take_damage(damage)


class Human(Character):
    """Человек — универсал, раз за бой может вылечиться зельем."""

    def __init__(self, name, hp, attack, defense):
        # super().__init__ — вызываем конструктор родителя, чтобы задать общие поля
        super().__init__(name, hp, attack, defense)
        # Обычный атрибут-флаг: использовано ли зелье. Храним «внутренним» (_).
        self._heal_used = False

    def attack(self, target):
        super().attack(target)  # сначала обычная атака из базового класса

        # Раз за бой: если HP упало ниже 40% — лечимся
        if not self._heal_used and self._hp < self._max_hp * 0.4:
            heal = 15
            self._hp = self._hp + heal               # добавляем HP
            if self._hp > self._max_hp:              # не превышаем максимум
                self._hp = self._max_hp
            self._heal_used = True                   # помечаем, что зелье использовано
            print(f"  {self.name} использует зелье и лечится на {heal} "
                  f"(HP: {self._hp})")


# ---------- Симуляция боя ----------

def battle(a, b):
    """Бой 1 на 1. Атакующий каждый раунд выбирается случайно. Возвращает победителя."""
    print(f"\n  {a} VS {b}")  # используется __str__

    round_num = 0
    while a.is_alive() and b.is_alive():  # цикл идёт, пока оба живы
        round_num = round_num + 1
        print(f"\n--- Раунд {round_num} ---")

        # random.choice выбирает случайную пару (кто бьёт, кого бьют)
        pair = random.choice([(a, b), (b, a)])
        attacker, defender = pair
        attacker.attack(defender)  # вызов полиморфного метода attack

    # После цикла один из них мёртв — определяем победителя
    if a.is_alive():
        winner = a
        loser = b
    else:
        winner = b
        loser = a

    print(f"\nПобедил {winner}!")
    print(f"{loser.name} пал в бою.")
    return winner  # возвращаем, чтобы использовать в следующем туре


def main():
    # Массив (список) персонажей — все они наследники Character
    characters = [
        Orc("Гром", 100, 15, 5),
        Elf("Леголас", 80, 14, 3),
        Human("Артур", 90, 12, 6),
        Orc("Крушитель", 110, 13, 7),
        Elf("Эльвира", 75, 16, 2),
        Human("Ричард", 95, 12, 9)
    ]

    print("=== Участники арены ===")
    for c in characters:
        print(" -", c)  # печатает каждого через __str__

    # Перемешиваем порядок, чтобы пары были случайными
    random.shuffle(characters)
    round_num = 1

    # Турнир на выбывание: пока не останется один
    while len(characters) > 1:
        print(f"\n\n========== ТУР {round_num} ==========")
        next_round = []  # сюда собираем победителей текущего тура

        # Идём по парам: 0-1, 2-3, 4-5...
        i = 0
        while i < len(characters):
            if i + 1 < len(characters):
                # Есть соперник — устраиваем бой, победитель идёт дальше
                winner = battle(characters[i], characters[i + 1])
                next_round.append(winner)
            else:
                # Нечётное количество участников — последний проходит без боя
                next_round.append(characters[i])
            i = i + 2

        characters = next_round  # переходим к следующему туру
        round_num = round_num + 1

    # Когда остался один персонаж — это чемпион
    print(f"\n\nАБСОЛЮТНЫЙ ЧЕМПИОН: {characters[0]}")


# Запускаем файл
if __name__ == "__main__":
    main()