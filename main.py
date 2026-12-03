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

# Trecho desenvolvido por Pedro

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

def turno_p1():
    if p1["hp"] <= 0: return
    p1["defend"] = p1["block"] = False
    if p1["skip"]:
        mostrar_status(p1); print(f"{p1['nome']} não pode se mexer!")
        p1["skip"] = False; wait(); clear(); return
    if estado["coelho_t"] > 0:
        print(f"O coelho curou {p1['nome']} em 10 HP!")
        p1["hp"] = clamp(p1["hp"] + 10, 0, p1["max_hp"])


    while p1["hp"] > 0 and inimigo["hp"] > 0:
        mostrar_status(p1)
        print(f"[1] Atacar | [2] Habilidades | [3] Defender", end="")
        ops = [1, 2, 3]
        if p1["skills"]["inv"]: print(f" | [4] Itens ({len(estado['inv'])})", end=""); ops.append(4)
        if inimigo["skip"] and p2["hp"] > 0: print(f" | [5] Trocar", end=""); ops.append(5)
        print()
        acao = ler_opcao("O que fazer: ", ops)


        if acao == 1:
            dmg = random.randint(6, 24) + p1["atk"] + (7 if inimigo["def_debuff"] > 0 else 0)
            crit = random.randint(3 if p1["charge"] else 1, 6) == 6
            if p1["mot_atk"] or p1["charge"]:
                dmg *= 2; p1["mot_atk"] = p1["charge"] = False
            if crit: dmg = int(dmg * 1.5)
            real = dano_no_inimigo(dmg, p1)
            if real > 0:
                print(f"{'CRÍTICO! Derrubou o inimigo! ' if crit else ''}{p1['nome']} causou {real} de dano!")
                if crit:
                    inimigo["skip"] = True; wait(); clear()
                    if inimigo["hp"] > 0: print("--- TURNO EXTRA! ---"); continue
            wait(); clear(); return


        elif acao == 2:
            clear(); mostrar_status(p1)
            print("[5] Slash (25 HP) | [6] Block (6 SP) | [7] Fire (8 SP) | [8] Adrenaline (9 SP)")
            h_ops = [0, 5, 6, 7, 8]
            if p1["skills"]["taunt"]: print("[9] Taunt (9 SP)"); h_ops.append(9)
            if p1["skills"]["charge"]: print("[10] Charge (12 SP)"); h_ops.append(10)
            if p1["skills"]["steal"]: print("[11] Life Steal (10 SP)"); h_ops.append(11)
            if p1["skills"]["ult"]: print(f"[12] Ult (20 SP) [{p1['ult']}%]"); h_ops.append(12)
            print("[0] Voltar")
            hab = ler_opcao("Habilidade: ", h_ops)
            if hab == 0: clear(); continue


            if hab == 5:
                if p1["hp"] <= 25: print("HP insuficiente!"); wait(); clear(); continue
                dmg = random.randint(10, 40) + p1["atk"] + (7 if inimigo["def_debuff"] > 0 else 0)
                crit = inimigo["frozen"] or (random.randint(2 if p1["charge"] else 1, 3) == 3)
                if p1["mot_atk"] or p1["charge"]: dmg *= 2; p1["mot_atk"] = p1["charge"] = False
                if crit: dmg = int(dmg * 1.5)
                p1["hp"] -= 25
                real = dano_no_inimigo(dmg, p1)
                if real > 0:
                    print(f"{'CRÍTICO! ' if crit else ''}{p1['nome']} usou Slash e causou {real} de dano!")
                    if crit:
                        inimigo["skip"] = True; inimigo["frozen"] = False; wait(); clear()
                        if inimigo["hp"] > 0: print("--- TURNO EXTRA! ---"); continue
                wait(); clear(); return


            custos = {6: 6, 7: 8, 8: 9, 9: 9, 10: 12, 11: 10, 12: 20}
            if p1["sp"] < custos[hab]: print("SP insuficiente!"); wait(); clear(); continue
            if hab == 6 and p2["hp"] <= 0: print(f"{p2['nome']} está morto!"); wait(); clear(); continue
            if hab == 12 and p1["ult"] < 100: print("Carga insuficiente!"); wait(); clear(); continue


            p1["sp"] -= custos[hab]
            if hab == 6: p1["block"] = True; print(f"Protegendo {p2['nome']}!")
            elif hab == 7:
                dmg = random.randint(8, 32) + p1["atk"] + (7 if inimigo["def_debuff"] > 0 else 0)
                if p1["mot_atk"]: dmg *= 2; p1["mot_atk"] = False
                real = dano_no_inimigo(dmg, p1)
                print(f"{p1['nome']} usou Fire e causou {real} de dano!")
                if real > 0 and random.randint(1, 3) == 3 and inimigo["hp"] > 0:
                    inimigo["fogo"] = 3; print("O inimigo pegou fogo!")
            elif hab == 8: estado["speed_t"] = 3; print("Reflexos aumentados por 3 turnos!")
            elif hab == 9: p1["taunt_on"] = True; p1["taunt_t"] = 3; print(f"{p1['nome']} provocou o inimigo!")
            elif hab == 10: p1["charge"] = True; print("Próximo ataque carregado!")
            elif hab == 11:
                real = dano_no_inimigo(int(p1["max_hp"] * 0.25), p1)
                p1["hp"] = clamp(p1["hp"] + real, 0, p1["max_hp"])
                print(f"Roubou {real} HP do inimigo!")
            elif hab == 12:
                p1["ult"] = 0; inimigo["skip"] = True
                real = dano_no_inimigo(75 + p1["atk"], p1, False)
                p1["hp"] = clamp(p1["hp"] + 15, 0, p1["max_hp"])
                if p2["hp"] > 0: p2["hp"] = clamp(p2["hp"] + 15, 0, p2["max_hp"])
                print(f"ULT! Causou {real} de dano, atordoou e curou aliados!")
            wait(); clear(); return


        elif acao == 3:
            p1["sp"] = clamp(p1["sp"] + 10, 0, p1["max_sp"]); p1["defend"] = True
            print(f"{p1['nome']} defendeu e recuperou 10 SP!"); wait(); clear(); return
        elif acao == 4:
            if menu_mochila(): return
        elif acao == 5:
            print(f"Passou o turno para {p2['nome']}!"); wait(1.5); clear(); turno_p2(); return

def turno_p2():
    if p2["hp"] <= 0: return
    p2["defend"] = p2["parry"] = False
    if p2["skip"]:
        mostrar_status(p2); print(f"{p2['nome']} não pode se mexer!")
        p2["skip"] = False; wait(); clear(); return
    if estado["coelho_t"] > 0:
        print(f"O coelho curou {p2['nome']} em 10 HP!")
        p2["hp"] = clamp(p2["hp"] + 10, 0, p2["max_hp"])


    while p2["hp"] > 0 and inimigo["hp"] > 0:
        mostrar_status(p2)
        ops = [1, 2, 3] + ([4] if p2["skills"]["summon"] else [])
        print("[1] Atacar | [2] Magia | [3] Defender" + (" | [4] Sumonar" if 4 in ops else ""))
        acao = ler_opcao("O que fazer: ", ops)


        if acao == 1:
            dmg = random.randint(4, 16) + (7 if inimigo["def_debuff"] > 0 else 0)
            if p2["mot_atk"]: dmg *= 2; p2["mot_atk"] = False
            real = dano_no_inimigo(dmg, p2)
            print(f"{p2['nome']} atacou e causou {real} de dano!")
            if real > 0 and random.randint(1, 6) == 6 and inimigo["hp"] > 0:
                inimigo["distress"] = 3; print("O inimigo ficou distressado! (-ATK)")
            wait(); clear(); return


        elif acao == 2:
            clear(); mostrar_status(p2)
            print(f"[5] Ice (9 SP) | [6] Pray (10 SP) | [7] Motivate (15 SP) | [8] Health Song (20 SP)")
            m_ops = [0, 5, 6, 7, 8]
            if p2["skills"]["parry"]: print("[9] Parry (18 SP)"); m_ops.append(9)
            if p2["skills"]["sac"]: print("[10] Sacrifice (20 HP)"); m_ops.append(10)
            if p2["skills"]["ult"]: print(f"[11] Ult (40 HP) [{p2['ult']}%]"); m_ops.append(11)
            print("[0] Voltar")
            mag = ler_opcao("Magia: ", m_ops)
            if mag == 0: clear(); continue


            if mag == 10:
                if p2["hp"] <= 20: print("HP insuficiente!"); wait(); clear(); continue
                p2["hp"] -= 20
                p1["sp"] = clamp(p1["sp"] + 15, 0, p1["max_sp"])
                p2["sp"] = clamp(p2["sp"] + p2["max_sp"] // 2, 0, p2["max_sp"])
                print("Sacrificou HP para restaurar SP dos aliados!"); wait(); clear(); return


            if mag == 11:
                if p2["ult"] < 100 or p2["hp"] <= 40: print("Carga ou HP insuficiente!"); wait(); clear(); continue
                p2["ult"] = 0; p2["hp"] -= 40; p2["sp"] = p2["max_sp"]
                inimigo["atk_debuff"] = inimigo["def_debuff"] = 3
                real = dano_no_inimigo(50, p2, False)
                print(f"ULT! Causou {real} de dano, aplicou debuffs e encheu SP!"); wait(); clear(); return


            custos = {5: 9, 6: 10, 7: 15, 8: 20, 9: 18}
            if p2["sp"] < custos[mag]: print("SP insuficiente!"); wait(); clear(); continue


            if mag == 5:
                p2["sp"] -= 9
                dmg = random.randint(8, 36) + p2["mag"] + (7 if inimigo["def_debuff"] > 0 else 0)
                if p2["mot_atk"]: dmg *= 2; p2["mot_atk"] = False
                if inimigo["fogo"] > 0:
                    dmg = int(dmg * 1.5); inimigo["fogo"] = 0; print("Choque térmico! Dano ampliado!")
                real = dano_no_inimigo(dmg, p2)
                print(f"{p2['nome']} usou Ice e causou {real} de dano!")
                if real > 0 and random.randint(1, 3) == 3 and inimigo["hp"] > 0:
                    inimigo["skip"] = inimigo["frozen"] = True; print("Congelou o inimigo!")
                wait(); clear(); return


            elif mag in [6, 7]:
                print(f"[1] {p1['nome']} | [2] {p2['nome']} | [0] Voltar")
                alvo_id = ler_opcao("Alvo: ", [0, 1, 2])
                if alvo_id == 0: clear(); continue
                alvo = p1 if alvo_id == 1 else p2
                if alvo["hp"] <= 0: print(f"{alvo['nome']} está morto!"); wait(); clear(); continue
                p2["sp"] -= custos[mag]
                if mag == 6:
                    cura = p2["heal"] + p2["mag"]
                    alvo["hp"] = clamp(alvo["hp"] + cura, 0, alvo["max_hp"])
                    print(f"Curou {alvo['nome']} em {cura} HP!")
                else:
                    alvo["mot_atk"] = alvo["mot_def"] = True
                    print(f"{alvo['nome']} foi motivado! (ATK+ e DEF+)")
                wait(); clear(); return


            elif mag == 8:
                s_ops = [0, 1] + ([2] if p1["hp"] <= 0 else [])
                print("[1] Curar todos" + (f" | [2] Reviver {p1['nome']}" if 2 in s_ops else "") + " | [0] Voltar")
                esc = ler_opcao("Música: ", s_ops)
                if esc == 0: clear(); continue
                p2["sp"] -= 20
                if esc == 1:
                    cura = 15 + p2["mag"]
                    for j in [p1, p2]:
                        if j["hp"] > 0: j["hp"] = clamp(j["hp"] + cura, 0, j["max_hp"])
                    print(f"Ambos os jogadores foram curados em {cura} HP!")
                else:
                    p1["hp"] = p1["max_hp"] // 2
                    print(f"{p1['nome']} foi revivido!")
                wait(); clear(); return


            elif mag == 9:
                p2["sp"] -= 18; p2["parry"] = True
                print("Entrou em postura de Parry por 1 turno!"); wait(); clear(); return


        elif acao == 3:
            p2["sp"] = clamp(p2["sp"] + 15, 0, p2["max_sp"]); p2["defend"] = True
            print(f"{p2['nome']} defendeu e recuperou 15 SP!"); wait(); clear(); return


        elif acao == 4:
            clear()
            print("[1] Lobo - Ataca por 3 turnos (20 SP) | [2] Coelho - Cura por 3 turnos (20 SP) | [0] Voltar")
            ani = ler_opcao("Sumonar: ", [0, 1, 2])
            if ani == 0: clear(); continue
            if p2["sp"] < 20: print("SP insuficiente!"); wait(); clear(); continue
            if estado["lobo_t"] > 0 or estado["coelho_t"] > 0: print("Já existe um animal ativo!"); wait(); clear(); continue
            p2["sp"] -= 20
            if ani == 1: estado["lobo_t"] = 3; print("Sumonou o Lobo!")
            else: estado["coelho_t"] = 3; print("Sumonou o Coelho!")
            wait(); clear(); return

# Trecho desenvolvido por Samuel

# Trecho desenvolvido por Samuel

def turno_inimigo():
    if p1["hp"] <= 0 and p2["hp"] <= 0:
        return
    if inimigo["skip"]:
        print("O inimigo está atordoado e perdeu o turno!")
        inimigo["skip"] = inimigo["frozen"] = inimigo["defend"] = inimigo["parry"] = False
        wait(); clear()
        return

    turnos_extra, combo = 1, False
    while turnos_extra > 0 and (p1["hp"] > 0 or p2["hp"] > 0) and inimigo["hp"] > 0:
        turnos_extra -= 1

        if (p1["charge"] or p1["mot_atk"] or p2["mot_atk"]) and random.randint(1, 100) <= 55:
            inimigo["defend"] = True
            print("O inimigo sentiu a pressão e assumiu postura defensiva!")
            wait(); clear()
            continue

        if inimigo["rage"] and not inimigo["charge"] and not inimigo["parry"] and random.randint(1, 100) <= 30:
            if random.randint(1, 2) == 1:
                inimigo["charge"] = True
                print("O inimigo carregou o próximo ataque!")
            else:
                inimigo["parry"] = True
                print("O inimigo entrou em postura de Parry!")
            wait(); clear()
            continue

        ratio = inimigo["hp"] / inimigo["max_hp"]
        if inimigo["hp"] < inimigo["max_hp"] - 15 and ratio <= 0.65 and random.randint(1, 100) <= (65 if ratio <= 0.25 else 35):
            cura = 50 if inimigo["rage"] else 30
            inimigo["hp"] = clamp(inimigo["hp"] + cura, 0, inimigo["max_hp"])
            print(f"O inimigo se curou em {cura} HP!")
            wait(); clear()
            continue

        if p1["taunt_on"] and p1["hp"] > 0:
            alvo = p1
        elif p1["hp"] > 0 and p2["hp"] > 0:
            peso = 50 + (25 if p1["hp"] < p2["hp"] else -25) + (30 if p2["parry"] else 0)
            alvo = p1 if random.randint(1, 100) <= clamp(peso, 10, 90) else p2
        else:
            alvo = p1 if p1["hp"] > 0 else p2

        acao = random.choice(["atk", "fire", "ice"] + (["aoe"] if inimigo["rage"] else []))

        if acao == "aoe":
            base = 35 // (2 if inimigo["distress"] > 0 else 1)
            for j in [p1, p2]:
                if j["hp"] <= 0:
                    continue
                if (j == p1 and p1_desviou()) or (j == p2 and estado["speed_t"] > 0 and random.randint(1, 4) == 1):
                    print(f"Ataque em área! Mas {j['nome']} desviou!")
                elif j == p2 and p2["parry"]:
                    ref = dano_no_inimigo(base, p2, False)
                    inimigo["skip"] = True
                    p2["parry"] = False
                    print(f"{p2['nome']} deu PARRY no ataque em área! -{ref} HP no inimigo!")
                else:
                    dano = int(base * (1.25 if j["skip"] else 1) * (0.8 if j == p1 and p1["taunt_on"] else 1))
                    print(f"Ataque louco atingiu {j['nome']} em {dano_no_jogador(j, dano)} HP!")
            wait(); clear()
            continue

        if (alvo == p1 and p1_desviou()) or (alvo == p2 and estado["speed_t"] > 0 and random.randint(1, 4) == 1):
            print(f"O inimigo atacou {alvo['nome']}, mas ele(a) desviou!")
            wait(); clear()
            continue

        if acao == "atk":
            dano = random.randint(10, 35) if inimigo["rage"] else random.randint(7, 28)
            if inimigo["charge"]:
                dano *= 2
                inimigo["charge"] = False
        elif acao == "fire":
            dano = random.randint(12, 40) if inimigo["rage"] else random.randint(10, 36)
        else:
            dano = random.randint(10, 35) if inimigo["rage"] else random.randint(8, 30)
            if alvo["fogo"] > 0:
                dano *= 2
                print("Choque térmico! Dano dobrado!")

        if inimigo["atk_debuff"] > 0:
            dano = max(0, dano - 7)
        if inimigo["distress"] > 0:
            dano //= 2
        if alvo == p1 and p1["taunt_on"]:
            dano = int(dano * 0.8)
        if alvo["skip"]:
            dano = int(dano * 1.25)

        if alvo == p2 and p2["parry"]:
            ref = dano_no_inimigo(dano, p2, False)
            inimigo["skip"] = True
            p2["parry"] = False
            print(f"{p2['nome']} deu PARRY e refletiu {ref} de dano, derrubando o inimigo!")
            wait(); clear()
            continue

        crit = (acao == "atk" and (alvo["skip"] or (inimigo["rage"] and random.randint(1, 4) == 4)))
        if crit:
            dano = int(dano * 1.5)
        final = dano_no_jogador(alvo, dano)
        nomes_acao = {"atk": "atacou", "fire": "usou fogo contra", "ice": "usou gelo contra"}
        print(f"{'CRÍTICO! ' if crit else ''}O inimigo {nomes_acao[acao]} {alvo['nome']} ({final} de dano)!")

        if crit and inimigo["rage"]:
            alvo["skip"] = True
            print(f"{alvo['nome']} foi derrubado!")
            if not combo:
                combo = True
                turnos_extra += 1
        elif acao == "fire" and alvo["hp"] > 0 and random.randint(1, 4) == 1:
            alvo["fogo"] = 3
            print(f"{alvo['nome']} pegou fogo!")
        elif acao == "ice" and alvo["hp"] > 0 and random.randint(1, 2 if inimigo["rage"] else 3) == 1:
            alvo["skip"] = True
            print(f"{alvo['nome']} foi congelado!")
            if inimigo["rage"] and not combo:
                combo = True
                turnos_extra += 1
        wait(); clear()

clear()
print("-----------------------------------\n        Batalha iniciada!\n-----------------------------------")
wait(1.5); clear()

while (p1["hp"] > 0 or p2["hp"] > 0) and inimigo["hp"] > 0:
    if inimigo["fogo"] > 0:
        real = dano_no_inimigo(15, p1, False)
        print(f"O inimigo queimou! -{real} HP")
        inimigo["fogo"] -= 1; wait(); clear()
    if inimigo["hp"] <= 0: break

    if estado["lobo_t"] > 0:
        real = dano_no_inimigo(15, p2, False)
        print(f"O lobo atacou e causou {real} de dano!")
        estado["lobo_t"] -= 1; wait(); clear()
    if inimigo["hp"] <= 0: break

    for j, is_p1, fn_turno in [(p1, True, turno_p1), (p2, False, turno_p2)]:
        if j["hp"] > 0 and inimigo["hp"] > 0:
            processar_fogo_jogador(j)
            if j["hp"] > 0:
                if estado["turnos"] > 0 and estado["turnos"] % 3 == 0:
                    abrir_upgrades(j, is_p1)
                fn_turno()

    if inimigo["hp"] <= 0: break

    if inimigo["hp"] <= 125 and not inimigo["rage"]:
        print("O inimigo entrou em FÚRIA! Status aumentados e ganhou Parry e Charge!")
        inimigo["max_hp"], inimigo["hp"], inimigo["rage"] = 500, 375, True
        wait(); clear()

    turno_inimigo()

    for k in ["distress", "atk_debuff", "def_debuff"]:
        if inimigo[k] > 0: inimigo[k] -= 1
    for k in ["speed_t", "coelho_t"]:
        if estado[k] > 0: estado[k] -= 1
    if p1["taunt_t"] > 0:
        p1["taunt_t"] -= 1
        if p1["taunt_t"] == 0: p1["taunt_on"] = False
    p2["parry"] = False

    estado["turnos"] += 1
    if p1["skills"]["ult"]: p1["ult"] = clamp(p1["ult"] + 10, 0, 100)
    if p2["skills"]["ult"]: p2["ult"] = clamp(p2["ult"] + 10, 0, 100)

mvp = f"{p1['nome']} ({p1['dano']})" if p1["dano"] > p2["dano"] else (f"{p2['nome']} ({p2['dano']})" if p2["dano"] > p1["dano"] else f"Empate ({p1['dano']})")
print("------ Estatísticas Finais ------")
print("Os jogadores venceram! yippie!" if inimigo["hp"] <= 0 else "Os jogadores perderam... womp womp")
print(f"Turnos: {estado['turnos']} | Dano levado: {estado['dano_levado']} | Dano causado: {estado['dano_causado']}")
print(f"Dano {p1['nome']}: {p1['dano']} | Dano {p2['nome']}: {p2['dano']} | Upgrades: {estado['upgrades']} | MVP: {mvp}")