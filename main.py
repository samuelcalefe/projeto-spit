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

#Trecho desenvolvido por Téo
def dano_no_inimigo(dano, atacante, pode_parry=True):
    if pode_parry and inimigo["parry"]:
        inimigo["parry"] = False
        print(f"O inimigo deu parry e refletiu {dano} de dano em {atacante['nome']}!")
        atacante["hp"] = clamp(atacante["hp"] - dano, 0, atacante["max_hp"])
        estado["dano_levado"] += dano
        return 0
    if inimigo["defend"]:
        dano //= 2
        inimigo["defend"] = False
        print("O inimigo defendeu e reduziu o dano pela metade!")
    real = min(inimigo["hp"], dano)
    inimigo["hp"] -= real
    estado["dano_causado"] += real
    atacante["dano"] += real
    return real


def dano_no_jogador(j, dano):
    if j == p2 and p1["block"]:
        abs_dano = dano // 2
        dano -= abs_dano
        final_p1 = max(0, abs_dano - p1["def"]) // (2 if p1["defend"] else 1)
        p1["hp"] = clamp(p1["hp"] - final_p1, 0, p1["max_hp"])
        estado["dano_levado"] += final_p1
        print(f"{p1['nome']} bloqueou e absorveu {final_p1} do dano!")
        p1["block"] = False


    dano = max(0, dano - j["def"])
    if j["mot_def"]:
        dano //= 2
        j["mot_def"] = False
    if j["defend"]:
        dano //= 2
    j["hp"] = clamp(j["hp"] - dano, 0, j["max_hp"])
    estado["dano_levado"] += dano
    return dano


def p1_desviou():
    if p1["taunt_on"]:
        return random.randint(1, 100) <= (60 if estado["speed_t"] > 0 else 40)
    return estado["speed_t"] > 0 and random.randint(1, 4) == 1


def processar_fogo_jogador(j):
    if j["fogo"] > 0:
        print(f"{j['nome']} está queimando! -10 HP")
        j["hp"] = clamp(j["hp"] - 10, 0, j["max_hp"])
        estado["dano_levado"] += 10
        j["fogo"] -= 1
        if j["fogo"] == 0:
            print(f"O fogo de {j['nome']} apagou...")
        wait(); clear()


def abrir_upgrades(j, is_p1):
    print(f"------------------{j['nome']} - UPGRADE-----------------")
    dobro = [random.randint(1, 5) == 5 for _ in range(3)]
    nomes = [("ATK", "ataque"), ("DEF", "defesa"), ("HP", "HP máximo")] if is_p1 else [("MAG", "magia"), ("DEF", "defesa"), ("SP", "SP máximo")]
    
    for idx, ((sigla, desc), d) in enumerate(zip(nomes, dobro), 1):
        mult = "++++ | (2X)" if d else "++   |"
        val = (20 if idx == 3 else 6) if d else (10 if idx == 3 else 3)
        print(f"[{idx}] {sigla}{mult} Aumenta {desc} em {val}.")


    opcoes = [1, 2, 3]
    desbloqueios = [
        (4, 6, "taunt", "TAUNT", "habilidade Taunt"),
        (5, 9, "charge", "CHRG", "habilidade Charge"),
        (6, 12, "steal", "STEAL", "habilidade Life Steal")
    ] if is_p1 else [
        (4, 6, "parry", "PARRY", "habilidade Parry"),
        (5, 9, "sac", "SAC", "habilidade Sacrifice"),
        (6, 12, "summon", "ANIM", "livro de animais")
    ]


    for op, turno_req, chave, sigla, desc in desbloqueios:
        if estado["turnos"] >= turno_req and not j["skills"][chave]:
            print(f"[{op}] {sigla:<6}| Desbloqueia {desc}.")
            opcoes.append(op)


    if is_p1 and not p1["skills"]["inv"] and random.randint(1, 5) == 5:
        print("[7] INV   | Drop raro! Recebe uma mochila de itens.")
        opcoes.append(7)


    esc = ler_opcao("Escolha seu upgrade: ", opcoes)
    estado["upgrades"] += 1


    if esc in [1, 2, 3]:
        d = dobro[esc - 1]
        if esc == 1:
            chave = "atk" if is_p1 else "mag"
            j[chave] += 6 if d else 3
        elif esc == 2:
            j["def"] += 6 if d else 3
        elif esc == 3:
            if is_p1:
                ganho = 20 if d else 10
                j["max_hp"] += ganho; j["hp"] += ganho
            else:
                j["max_sp"] += 20 if d else 10
                j["sp"] += 30 if d else 15
        j["sp"] = clamp(j["sp"] + 5, 0, j["max_sp"])
        print("Upgrade aplicado e +5 SP restaurado!")
    elif esc == 7:
        p1["skills"]["inv"] = True
        print("Recebeu a mochila de itens!")
    else:
        chave = desbloqueios[esc - 4][2]
        j["skills"][chave] = True
        print(f"Desbloqueou {desbloqueios[esc - 4][4]}!")


    req_ult = ["taunt", "charge", "steal"] if is_p1 else ["parry", "sac", "summon"]
    if not j["skills"]["ult"] and all(j["skills"][k] for k in req_ult):
        j["skills"]["ult"] = True
        print("Todas as habilidades desbloqueadas... Recebeu ULT!")
    wait(); clear()
    
def menu_mochila():
    clear()
    print(f"------------------------{p1['nome']} - Mochila------------------------")
    catalogo = [
        ([1, 2], "Poção de vida", "Cura 20 HP"),
        ([6, 7], "Poção de energia", "Recupera 20 SP"),
        ([3, 8], "Poção de motivação", "Motiva aliado (ATK+ e DEF+)"),
        ([4, 9], "Menta da vida", f"Revive {p2['nome']} com 40 HP"),
        ([5], "Refrescador", "Restaura HP e SP ao máximo"),
        ([10], "Proteína pura", "Enche carga do Ult para 100%")
    ]
    for ids, nome, desc in catalogo:
        disp = [i for i in ids if i in estado["inv"]]
        if disp:
            print(f"{', '.join(f'[{i}]' for i in disp)} {nome} (x{len(disp)}) - {desc}")
    print("[0] Voltar")
    item = ler_opcao("Escolha um item: ", estado["inv"] + [0])
    if item == 0:
        clear(); return False


    if item in [4, 9]:
        if p2["hp"] > 0:
            print(f"{p2['nome']} já está vivo!"); wait(); clear(); return False
        p2["hp"] = 40
        print(f"{p2['nome']} foi revivido!")
        estado["inv"].remove(item); wait(); clear(); return True


    print(f"[1] {p1['nome']} | [2] {p2['nome']} | [0] Voltar")
    alvo_id = ler_opcao("Em quem usar: ", [0, 1, 2])
    if alvo_id == 0:
        clear(); return False
    alvo = p1 if alvo_id == 1 else p2


    if alvo["hp"] <= 0:
        print(f"{alvo['nome']} está morto!"); wait(); clear(); return False


    if item in [1, 2]:
        alvo["hp"] = clamp(alvo["hp"] + 20, 0, alvo["max_hp"])
    elif item in [6, 7]:
        alvo["sp"] = clamp(alvo["sp"] + 20, 0, alvo["max_sp"])
    elif item in [3, 8]:
        alvo["mot_atk"] = alvo["mot_def"] = True
    elif item == 5:
        alvo["hp"], alvo["sp"] = alvo["max_hp"], alvo["max_sp"]
    elif item == 10:
        if not alvo["skills"]["ult"]:
            print("Ult não desbloqueado!"); wait(); clear(); return False
        alvo["ult"] = 100


    print(f"{alvo['nome']} usou o item!")
    estado["inv"].remove(item); wait(); clear()
    return True