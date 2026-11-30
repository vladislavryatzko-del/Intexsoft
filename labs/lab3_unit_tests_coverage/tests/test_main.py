"""Юнит-тесты для модуля простой боевой системы (main.py)."""
import pytest

from main import damage, hit, is_alive, make_fighter, simulate_fight


# ---------- фикстуры ----------
@pytest.fixture
def knight():
    return make_fighter("Knight", hp=30, attack=10, defense=4)


@pytest.fixture
def goblin():
    return make_fighter("Goblin", hp=12, attack=5, defense=1)


# ---------- make_fighter ----------
class TestMakeFighter:
    def test_returns_dict_with_given_stats(self):
        f = make_fighter("Elf", 20, 7, 3)
        assert f == {"name": "Elf", "hp": 20, "attack": 7, "defense": 3}

    def test_zero_attack_and_defense_are_allowed(self):
        f = make_fighter("Peasant", 1, 0, 0)
        assert f["attack"] == 0 and f["defense"] == 0

    @pytest.mark.parametrize("hp", [0, -1, -100])
    def test_non_positive_hp_rejected(self, hp):
        with pytest.raises(ValueError, match="invalid stats"):
            make_fighter("X", hp, 1, 1)

    def test_negative_attack_rejected(self):
        with pytest.raises(ValueError, match="invalid stats"):
            make_fighter("X", 10, -1, 1)

    def test_negative_defense_rejected(self):
        with pytest.raises(ValueError, match="invalid stats"):
            make_fighter("X", 10, 1, -1)

    def test_each_call_returns_independent_dict(self):
        a = make_fighter("A", 10, 1, 1)
        b = make_fighter("A", 10, 1, 1)
        a["hp"] = 1
        assert b["hp"] == 10


# ---------- damage ----------
class TestDamage:
    def test_attack_minus_defense(self, knight, goblin):
        assert damage(knight, goblin) == 9  # 10 - 1

    def test_minimum_damage_is_one_when_defense_higher(self, goblin, knight):
        assert damage(goblin, knight) == 1  # 5 - 4 = 1

    def test_minimum_damage_is_one_when_defense_much_higher(self):
        weak = make_fighter("Weak", 5, 1, 0)
        tank = make_fighter("Tank", 50, 0, 99)
        assert damage(weak, tank) == 1

    def test_minimum_damage_is_one_when_equal(self):
        a = make_fighter("A", 5, 5, 0)
        b = make_fighter("B", 5, 0, 5)
        assert damage(a, b) == 1  # 5 - 5 = 0 -> max(1, 0)

    def test_zero_attack_still_deals_one(self):
        a = make_fighter("A", 5, 0, 0)
        b = make_fighter("B", 5, 0, 0)
        assert damage(a, b) == 1

    def test_damage_does_not_mutate_fighters(self, knight, goblin):
        before = (dict(knight), dict(goblin))
        damage(knight, goblin)
        assert (knight, goblin) == before


# ---------- hit ----------
class TestHit:
    def test_hit_reduces_defender_hp_and_returns_damage(self, knight, goblin):
        dmg = hit(knight, goblin)
        assert dmg == 9
        assert goblin["hp"] == 3

    def test_hit_does_not_change_attacker(self, knight, goblin):
        hit(knight, goblin)
        assert knight["hp"] == 30

    def test_hp_can_go_negative(self, knight, goblin):
        hit(knight, goblin)
        hit(knight, goblin)
        assert goblin["hp"] == -6

    def test_hit_with_minimum_damage(self, goblin, knight):
        assert hit(goblin, knight) == 1
        assert knight["hp"] == 29


# ---------- is_alive ----------
class TestIsAlive:
    def test_positive_hp_is_alive(self):
        assert is_alive({"hp": 1}) is True

    def test_zero_hp_is_dead(self):
        assert is_alive({"hp": 0}) is False

    def test_negative_hp_is_dead(self):
        assert is_alive({"hp": -5}) is False


# ---------- simulate_fight ----------
class TestSimulateFight:
    def test_first_attacker_wins_when_stronger(self, knight, goblin):
        winner, log = simulate_fight(knight, goblin)
        assert winner == "Knight"
        assert is_alive(knight) and not is_alive(goblin)

    def test_exact_log_for_short_fight(self):
        a = make_fighter("A", 10, 6, 0)
        b = make_fighter("B", 5, 1, 0)
        winner, log = simulate_fight(a, b)
        assert winner == "A"
        assert log == ["R1: A hits B for 6, hp=-1"]

    def test_log_contains_both_sides_and_round_numbers(self):
        a = make_fighter("A", 10, 3, 0)
        b = make_fighter("B", 5, 2, 0)
        winner, log = simulate_fight(a, b)
        # A: 3 dmg/раунд, B hp 5 -> 2 -> -1 (2 раунда); B: 2 dmg/раунд, A hp 10 -> 8
        assert winner == "A"
        assert log == [
            "R1: A hits B for 3, hp=2",
            "R1: B hits A for 2, hp=8",
            "R2: A hits B for 3, hp=-1",
        ]

    def test_second_fighter_can_win(self):
        a = make_fighter("A", 3, 1, 0)
        b = make_fighter("B", 30, 5, 0)
        winner, log = simulate_fight(a, b)
        assert winner == "B"
        assert log[-1].startswith("R")
        assert "B hits A" in log[-1]
        assert not is_alive(a)

    def test_first_attacker_advantage_in_mirror_match(self):
        a = make_fighter("A", 10, 5, 0)
        b = make_fighter("B", 10, 5, 0)
        winner, _ = simulate_fight(a, b)
        assert winner == "A"  # бьёт первым, оба умирают за одинаковое число ударов

    def test_fight_always_terminates_even_with_zero_attack(self):
        a = make_fighter("A", 3, 0, 10)
        b = make_fighter("B", 3, 0, 10)
        winner, log = simulate_fight(a, b)  # минимальный урон = 1 -> бой конечен
        assert winner == "A"
        # R1: A,B -> hp 2/2; R2: A,B -> hp 1/1; R3: A добивает -> 5 записей
        assert len(log) == 5
        assert log[-1] == "R3: A hits B for 1, hp=0"

    def test_fight_mutates_fighters_hp(self, knight, goblin):
        simulate_fight(knight, goblin)
        assert goblin["hp"] <= 0
        assert knight["hp"] < 30

    def test_unreachable_branch_when_first_fighter_already_dead(self):
        # Не через make_fighter: вручную собранные «мёртвые» бойцы.
        dead = {"name": "Ghost", "hp": 0, "attack": 5, "defense": 0}
        alive = {"name": "Hero", "hp": 5, "attack": 5, "defense": 0}
        winner, log = simulate_fight(dead, alive)
        assert winner == "Hero"
        assert log == []

    def test_fallback_when_second_fighter_already_dead(self):
        alive = {"name": "Hero", "hp": 5, "attack": 5, "defense": 0}
        dead = {"name": "Ghost", "hp": 0, "attack": 5, "defense": 0}
        winner, log = simulate_fight(alive, dead)
        assert winner == "Hero"
        assert log == []

    def test_fallback_when_both_dead_returns_second_name(self):
        a = {"name": "A", "hp": 0, "attack": 1, "defense": 0}
        b = {"name": "B", "hp": -3, "attack": 1, "defense": 0}
        winner, log = simulate_fight(a, b)
        assert winner == "B"
        assert log == []
