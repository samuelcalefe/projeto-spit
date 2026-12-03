# Parte Igor
import time
import random
import os


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def wait(s=2.5):
    time.sleep(s)


def ler_opcao(prompt, validas):
    while True:
        try:
            val = int(input(prompt))
            if val in validas:
                return val
        except ValueError:
            pass
        prompt = "Escolha uma opção válida: "


def clamp(val, minimo, maximo):
    return max(minimo, min(val, maximo))


clear()
print("------------------------------------")
nome_p1 = input("Nome do 1º jogador: ")
nome_p2 = input("Nome do 2º jogador: ")


p1 = {
    "nome": nome_p1, "hp": 100, "max_hp": 100, "sp": 30, "max_sp": 30,
    "atk": 0, "def": 0, "ult": 0, "dano": 0, "fogo": 0,
    "skip": False, "defend": False, "block": False, "mot_atk": False, "mot_def": False,
    "charge": False, "taunt_on": False, "taunt_t": 0,
    "skills": {"taunt": False, "charge": False, "steal": False, "ult": False, "inv": False}
}


p2 = {
    "nome": nome_p2, "hp": 80, "max_hp": 80, "sp": 60, "max_sp": 60,
    "mag": 0, "def": 0, "heal": 18, "ult": 0, "dano": 0, "fogo": 0,
    "skip": False, "defend": False, "parry": False, "mot_atk": False, "mot_def": False,
    "skills": {"parry": False, "sac": False, "summon": False, "ult": False}
}


inimigo = {
    "hp": 425, "max_hp": 425, "fogo": 0, "distress": 0, "atk_debuff": 0, "def_debuff": 0,
    "skip": False, "frozen": False, "defend": False, "charge": False, "parry": False, "rage": False
}


estado = {
    "turnos": 0, "dano_levado": 0, "dano_causado": 0, "upgrades": 0,
    "speed_t": 0, "lobo_t": 0, "coelho_t": 0, "inv": list(range(1, 11))
}


def mostrar_status(j):
    print("------------------------------------")
    print(f"HP do {j['nome']}: {j['hp']}/{j['max_hp']}")
    print(f"SP do {j['nome']}: {j['sp']}/{j['max_sp']}")
    print(f"HP do inimigo: {inimigo['hp']}/{inimigo['max_hp']}")