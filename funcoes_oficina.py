"""
Módulo com as funções de processamento da aplicação Auto-Expert.
"""

IVA = 0.23


def adicionar_veiculo(oficina, matricula, marca, modelo, versao, km, cliente):
    """
    Adiciona um novo veículo ao dicionário da oficina.
    """
    if matricula in oficina:
        return False

    oficina[matricula] = {
        "cliente": cliente,
        "marca": marca,
        "modelo": modelo,
        "versao": versao,
        "km": km,
        "pecas": [],
        "mao_obra_hora": 0.0,
        "horas_trabalho": 0.0,
        "estado": "Em reparação"
    }

    return True


def adicionar_peca_ao_veiculo(oficina, matricula, codigo, descricao, quantidade, preco_unitario):
    """
    Adiciona uma peça ou serviço ao veículo.
    """
    if matricula not in oficina:
        return False

    total = quantidade * preco_unitario

    oficina[matricula]["pecas"].append({
        "codigo": codigo,
        "descricao": descricao,
        "quantidade": quantidade,
        "preco_unitario": preco_unitario,
        "total": total
    })

    return True


def atualizar_mao_obra(oficina, matricula, valor_hora, horas_trabalho):
    """
    Atualiza o valor da mão de obra por hora e as horas de trabalho.
    """
    if matricula not in oficina:
        return False

    oficina[matricula]["mao_obra_hora"] = valor_hora
    oficina[matricula]["horas_trabalho"] = horas_trabalho

    return True


def calcular_total_pecas(pecas):
    """
    Calcula o total das peças e serviços sem IVA.
    """
    total_pecas = sum(peca["total"] for peca in pecas)
    return total_pecas


def calcular_total_mao_obra(valor_hora, horas_trabalho):
    """
    Calcula o valor total da mão de obra sem IVA.
    """
    total_mao_obra = valor_hora * horas_trabalho
    return total_mao_obra


def calcular_orcamento(pecas, valor_hora, horas_trabalho):
    """
    Calcula o orçamento total: peças + mão de obra + IVA.
    """
    total_pecas = calcular_total_pecas(pecas)
    total_mao_obra = calcular_total_mao_obra(valor_hora, horas_trabalho)
    subtotal = total_pecas + total_mao_obra
    iva = subtotal * IVA
    total = subtotal + iva

    return total_pecas, total_mao_obra, subtotal, iva, total


def calcular_faturacao_total(oficina):
    """
    Calcula a faturação total prevista da oficina.
    """
    total_faturacao = 0

    for dados in oficina.values():
        total_pecas, total_mao_obra, subtotal, iva, total = calcular_orcamento(
            dados["pecas"],
            dados["mao_obra_hora"],
            dados["horas_trabalho"]
        )
        total_faturacao += total

    return total_faturacao


def reparacao_mais_cara(oficina):
    """
    Procura a reparação com valor mais alto.
    """
    if len(oficina) == 0:
        return None

    matricula_mais_cara = None
    valor_mais_caro = -1

    for matricula, dados in oficina.items():
        total_pecas, total_mao_obra, subtotal, iva, total = calcular_orcamento(
            dados["pecas"],
            dados["mao_obra_hora"],
            dados["horas_trabalho"]
        )

        if total > valor_mais_caro:
            valor_mais_caro = total
            matricula_mais_cara = matricula

    return matricula_mais_cara, valor_mais_caro


def remover_veiculo(oficina, matricula):
    """
    Remove um veículo do dicionário da oficina.
    """
    if matricula in oficina:
        oficina.pop(matricula)
        return True

    return False


def procurar_veiculo(oficina, matricula):
    """
    Procura um veículo pela matrícula.
    """
    if matricula in oficina:
        return oficina[matricula]

    return None


def alterar_estado(oficina, matricula, novo_estado):
    """
    Altera o estado da reparação.
    """
    if matricula not in oficina:
        return False

    oficina[matricula]["estado"] = novo_estado
    return True


def contar_veiculos(oficina):
    """
    Conta o número total de veículos registados.
    """
    return len(oficina)


def calcular_media_orcamentos(oficina):
    """
    Calcula a média dos orçamentos da oficina.
    """
    if len(oficina) == 0:
        return 0

    total = calcular_faturacao_total(oficina)
    media = total / len(oficina)

    return media
