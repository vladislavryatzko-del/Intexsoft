from typing import Dict, List, Tuple


def make_fighter(name: str, hp: int, attack: int, defense: int) -> Dict:
    if hp <= 0 or attack < 0 or defense < 0:
        raise ValueError("invalid stats")
    return {"name": name, "hp": hp, "attack": attack, "defense": defense}


def damage(attacker: Dict, defender: Dict) -> int:
    return max(1, attacker["attack"] - defender["defense"])


def hit(attacker: Dict, defender: Dict) -> int:
    dmg = damage(attacker, defender)
    defender["hp"] -= dmg
    return dmg


def is_alive(fighter: Dict) -> bool:
    return fighter["hp"] > 0


def simulate_fight(a: Dict, b: Dict) -> Tuple[str, List[str]]:
    log: List[str] = []
    round_no = 1
    while is_alive(a) and is_alive(b):
        dmg = hit(a, b)
        log.append(f"R{round_no}: {a['name']} hits {b['name']} for {dmg}, hp={b['hp']}")
        if not is_alive(b):
            return a["name"], log
        dmg = hit(b, a)
        log.append(f"R{round_no}: {b['name']} hits {a['name']} for {dmg}, hp={a['hp']}")
        if not is_alive(a):
            return b["name"], log
        round_no += 1
    # теоретически недостижимо при корректных данных
    return a["name"] if is_alive(a) else b["name"], log
