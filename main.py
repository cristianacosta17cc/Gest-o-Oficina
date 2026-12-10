"""
Projeto: Auto-Expert - Gestão de Oficina

Programa inspirado num orçamento real de oficina.
Permite registar veículos com matrícula, marca, modelo, versão, km,
peças, serviços, mão de obra e orçamento com IVA, 

import json
import os
import re
import math
import shutil
form datetime import datetime, timedate

from funcoes_oficina import (
    criar_dados_iniciais,
    adicionar_veiculo,
    adicionar_peca_ao_veiculo,
    atualizar_mao_obra,
    calcular_orcamento,
    calcular_total_linha,
    calcular_faturacao_total,
    reparacao_mais_cara,
    procurar_veiculo,
    alterar_estado,
    concluir_veiculo,
    contar_veiculos,
    calcular_media_orcamentos
    gerar_numero_orcamento,
    editar_artigo_catalogo
    procurar_artigo,
    adicionar_artigo_catalogo,
    reparacao_mais_cara,
    eliminar_dados_veiculo
    editar_dados_veiculo



)


oficina = {
    "58-TH-77": {
        "cliente": "Cristiana Dionisio",
        "marca": "KIA",
        "modelo": "RIO IV",
        "versao": "1.4 CRDI 77",
        "km": 185000,
        "pecas": [
            {"codigo": "VV890608", "descricao": "Oil System Cleaner", "quantidade": 1.00, "preco_unitario": 10.570, "total": 10.57},
            {"codigo": "TXECOLUB", "descricao": "Serviço ECO-LUB Dec-Lei 153/2003", "quantidade": 1.00, "preco_unitario": 0.030, "total": 0.03},
            {"codigo": "LX4040", "descricao": "Filtro de ar MAHLE", "quantidade": 1.00, "preco_unitario": 14.610, "total": 14.61},
            {"codigo": "KL1002D", "descricao": "Filtro de Combustível MAHLE", "quantidade": 1.00, "preco_unitario": 40.980, "total": 40.98},
            {"codigo": "LA1505", "descricao": "Filtro de habitáculo MAHLE", "quantidade": 1.00, "preco_unitario": 20.560, "total": 20.56},
            {"codigo": "OX351D", "descricao": "Filtro de Óleo MAHLE", "quantidade": 1.00, "preco_unitario": 14.530, "total": 14.53},
            {"codigo": "02024MC", "descricao": "Anilha de bujão", "quantidade": 1.00, "preco_unitario": 0.813, "total": 0.81},
            {"codigo": "VV908805", "descricao": "SynPower XL-III C3 0W-30", "quantidade": 5.30, "preco_unitario": 16.650, "total": 88.25},
            {"codigo": "TXECOLUB", "descricao": "Serviço ECO-LUB Dec-Lei 153/2003", "quantidade": 5.30, "preco_unitario": 0.070, "total": 0.37},
            {"codigo": "VV908809", "descricao": "Valvolina 75W", "quantidade": 1.80, "preco_unitario": 15.570, "total": 28.03}
        ],
        "mao_obra_hora": 32.50,
        "horas_trabalho": 2.75,
        "estado": "Em reparação"
    }
}


def ler_inteiro(mensagem):
    while True:
        try:
            valor = int(input(mensagem))
            return valor
        except ValueError:
            print(f"Erro: deve inserir um número inteiro válido.")


def ler_float(mensagem):
    while True:
        try:
            valor = float(input(mensagem))
            return valor
        except ValueError:
            print(f"Erro: deve inserir um número válido.")


def ler_texto_obrigatorio(mensagem):
    while True:
        texto = input(mensagem).strip()

        if texto != "":
            return texto

        print(f"Erro: este campo não pode ficar vazio.")


def ler_sim_nao(mensagem):
    while True:
        resposta = input(mensagem).strip().lower()

        if resposta == "s" or resposta == "n":
            return resposta

        print(f"Erro: responda apenas com s ou n.")


def listar_veiculos():
    if len(oficina) == 0:
        print(f"\nNão existem veículos registados.")
        return

    print(f"\n========== LISTA DE VEÍCULOS ==========")

    for matricula, dados in oficina.items():
        total_pecas, total_mao_obra, subtotal, iva, total = calcular_orcamento(
            dados["pecas"],
            dados["mao_obra_hora"],
            dados["horas_trabalho"]
        )

        print(f"\nMatrícula: {matricula}")
        print(f"Cliente: {dados['cliente']}")
        print(f"Marca: {dados['marca']}")
        print(f"Modelo: {dados['modelo']}")
        print(f"Versão: {dados['versao']}")
        print(f"Km atuais: {dados['km']} km")
        print(f"Estado: {dados['estado']}")
        print(f"Número de artigos: {len(dados['pecas'])}")
        print(f"Total artigos: {total_pecas:.2f} €")
        print(f"Mão de obra: {dados['horas_trabalho']:.2f} h x {dados['mao_obra_hora']:.2f} €/h = {total_mao_obra:.2f} €")
        print(f"Subtotal: {subtotal:.2f} €")
        print(f"IVA 23%: {iva:.2f} €")
        print(f"Total: {total:.2f} €")


def registar_veiculo():
    print(f"\n========== REGISTAR VEÍCULO ==========")

    matricula = ler_texto_obrigatorio("Insira a matrícula: ").upper()
    cliente = ler_texto_obrigatorio("Insira o nome do cliente: ")
    marca = ler_texto_obrigatorio("Insira a marca: ").upper()
    modelo = ler_texto_obrigatorio("Insira o modelo: ").upper()
    versao = ler_texto_obrigatorio("Insira a versão: ")

    while True:
        km = ler_inteiro("Insira os quilómetros atuais: ")

        if km >= 0:
            break

        print(f"Erro: os quilómetros não podem ser negativos.")

    sucesso = adicionar_veiculo(oficina, matricula, marca, modelo, versao, km, cliente)

    if sucesso:
        print(f"Veículo {matricula} registado com sucesso.")
    else:
        print(f"Erro: já existe um veículo com a matrícula {matricula}.")


def adicionar_pecas():
    print(f"\n========== ADICIONAR ARTIGOS / PEÇAS ==========")

    matricula = ler_texto_obrigatorio("Insira a matrícula do veículo: ").upper()

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    while True:
        codigo = ler_texto_obrigatorio("Insira o código do artigo: ").upper()
        descricao = ler_texto_obrigatorio("Insira a descrição: ")

        while True:
            quantidade = ler_float("Insira a quantidade: ")

            if quantidade >= 0:
                break

            print(f"Erro: a quantidade não pode ser negativa.")

        while True:
            preco_unitario = ler_float("Insira o preço unitário: ")

            if preco_unitario >= 0:
                break

            print(f"Erro: o preço não pode ser negativo.")

        adicionar_peca_ao_veiculo(oficina, matricula, codigo, descricao, quantidade, preco_unitario)
        total_linha = quantidade * preco_unitario

        print(f"Artigo '{descricao}' adicionado com sucesso.")
        print(f"Total da linha: {total_linha:.2f} €")

        resposta = ler_sim_nao("Pretende adicionar mais um artigo? (s/n): ")

        if resposta == "n":
            break

    print(f"Registo de artigos terminado.")


def adicionar_mao_obra():
    print(f"\n========== MÃO DE OBRA ==========")

    matricula = ler_texto_obrigatorio("Insira a matrícula do veículo: ").upper()

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    while True:
        valor_hora = ler_float("Insira o valor da mão de obra por hora (€): ")

        if valor_hora >= 0:
            break

        print(f"Erro: o valor por hora não pode ser negativo.")

    while True:
        horas_trabalho = ler_float("Insira o número de horas de trabalho: ")

        if horas_trabalho >= 0:
            break

        print(f"Erro: as horas de trabalho não podem ser negativas.")

    atualizar_mao_obra(oficina, matricula, valor_hora, horas_trabalho)

    print(f"Mão de obra atualizada com sucesso.")
    print(f"Valor/hora: {valor_hora:.2f} €")
    print(f"Horas de trabalho: {horas_trabalho:.2f} h")


def consultar_orcamento():
    print(f"\n========== ESTIMATIVA DE REPARAÇÃO ==========")

    matricula = ler_texto_obrigatorio("Insira a matrícula do veículo: ").upper()
    veiculo = procurar_veiculo(oficina, matricula)

    if veiculo is None:
        print(f"Erro: veículo não encontrado.")
        return

    total_pecas, total_mao_obra, subtotal, iva, total = calcular_orcamento(
        veiculo["pecas"],
        veiculo["mao_obra_hora"],
        veiculo["horas_trabalho"]
    )

    print(f"\nCliente: {veiculo['cliente']}")
    print(f"Matrícula: {matricula}")
    print(f"Marca: {veiculo['marca']}")
    print(f"Modelo: {veiculo['modelo']}")
    print(f"Versão: {veiculo['versao']}")
    print(f"Km atuais: {veiculo['km']} km")
    print(f"Estado: {veiculo['estado']}")

    print(f"\n{'Código':<12}{'Descrição':<45}{'Qtd':>8}{'Preço':>12}{'Total':>12}")

    for peca in veiculo["pecas"]:
        print(f"{peca['codigo']:<12}{peca['descricao']:<45}{peca['quantidade']:>8.2f}{peca['preco_unitario']:>12.3f}{peca['total']:>12.2f}")

    print(f"{'ST':<12}{'Serviço Técnico / Mão de obra':<45}{veiculo['horas_trabalho']:>8.2f}{veiculo['mao_obra_hora']:>12.3f}{total_mao_obra:>12.2f}")

    print(f"\nTotal líquido: {subtotal:.2f} €")
    print(f"IVA 23%: {iva:.2f} €")
    print(f"Total: {total:.2f} €")


def pesquisar_veiculo():
    print(f"\n========== PESQUISAR VEÍCULO ==========")

    matricula = ler_texto_obrigatorio("Insira a matrícula: ").upper()
    veiculo = procurar_veiculo(oficina, matricula)

    if veiculo is None:
        print(f"Erro: veículo não encontrado.")
        return

    total_pecas, total_mao_obra, subtotal, iva, total = calcular_orcamento(
        veiculo["pecas"],
        veiculo["mao_obra_hora"],
        veiculo["horas_trabalho"]
    )

    print(f"\nVeículo encontrado:")
    print(f"Matrícula: {matricula}")
    print(f"Cliente: {veiculo['cliente']}")
    print(f"Marca: {veiculo['marca']}")
    print(f"Modelo: {veiculo['modelo']}")
    print(f"Versão: {veiculo['versao']}")
    print(f"Km atuais: {veiculo['km']} km")
    print(f"Estado: {veiculo['estado']}")
    print(f"Total atual: {total:.2f} €")


def mudar_estado_reparacao():
    print(f"\n========== ALTERAR ESTADO ==========")

    matricula = ler_texto_obrigatorio("Insira a matrícula: ").upper()

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    print(f"\n1 - Em reparação")
    print(f"2 - A aguardar peças")
    print(f"3 - Concluído")

    opcao = ler_inteiro("Escolha o novo estado: ")

    if opcao == 1:
        novo_estado = "Em reparação"
    elif opcao == 2:
        novo_estado = "A aguardar peças"
    elif opcao == 3:
        novo_estado = "Concluído"
    else:
        print(f"Opção inválida.")
        return

    alterar_estado(oficina, matricula, novo_estado)
    print(f"Estado do veículo {matricula} alterado para '{novo_estado}'.")


def concluir_reparacao():
    print(f"\n========== REMOVER REPARAÇÃO ==========")

    matricula = ler_texto_obrigatorio("Insira a matrícula a remover: ").upper()
    removido = remover_veiculo(oficina, matricula)

    if removido:
        print(f"Registo do veículo {matricula} removido com sucesso.")
    else:
        print(f"Erro: veículo não encontrado.")


def mostrar_relatorio():
    print(f"\n========== RELATÓRIO DA OFICINA ==========")

    total_veiculos = contar_veiculos(oficina)
    faturacao = calcular_faturacao_total(oficina)
    media = calcular_media_orcamentos(oficina)
    mais_cara = reparacao_mais_cara(oficina)

    print(f"Total de veículos registados: {total_veiculos}")
    print(f"Faturação total prevista: {faturacao:.2f} €")
    print(f"Média dos orçamentos: {media:.2f} €")

    if mais_cara is None:
        print(f"Não existem reparações registadas.")
    else:
        matricula, valor = mais_cara
        print(f"Reparação mais cara: {matricula} - {valor:.2f} €")


def menu():
    while True:
        print(f"\n================ AUTO-EXPERT ================")
        print(f"1 - Registar novo veículo")
        print(f"2 - Listar veículos")
        print(f"3 - Adicionar artigos / peças")
        print(f"4 - Adicionar mão de obra")
        print(f"5 - Consultar orçamento")
        print(f"6 - Pesquisar veículo por matrícula")
        print(f"7 - Alterar estado da reparação")
        print(f"8 - Remover reparação concluída")
        print(f"9 - Relatório da oficina")
        print(f"0 - Sair")

        opcao = ler_inteiro("Escolha uma opção: ")

        if opcao == 1:
            registar_veiculo()
        elif opcao == 2:
            listar_veiculos()
        elif opcao == 3:
            adicionar_pecas()
        elif opcao == 4:
            adicionar_mao_obra()
        elif opcao == 5:
            consultar_orcamento()
        elif opcao == 6:
            pesquisar_veiculo()
        elif opcao == 7:
            mudar_estado_reparacao()
        elif opcao == 8:
            concluir_reparacao()
        elif opcao == 9:
            mostrar_relatorio()
        elif opcao == 0:
            print(f"Obrigado por utilizar o Auto-Expert. A sair...")
            break
        else:
            print(f"Opção inválida. Tente novamente.")


if __name__ == "__main__":
    menu()
