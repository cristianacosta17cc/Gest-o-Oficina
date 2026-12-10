"""
funcoes_oficina.py
Funções de processamento do projeto.
"""

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime

IVA = Decimal("0.23")
CENTIMOS = Decimal("0.01")


def _decimal(valor):
    """Converte valores numéricos para Decimal sem erros binários de float."""
    return Decimal(str(valor))


def _moeda(valor):
    """Arredonda um valor monetário a cêntimos (arredondamento comercial)."""
    return _decimal(valor).quantize(CENTIMOS, rounding=ROUND_HALF_UP)


def _numero_json(valor):
    """Devolve um float compatível com JSON, mantendo os cálculos em Decimal."""
    return float(valor)


def criar_dados_iniciais():
    """
    Cria os dados iniciais do programa.
    """
    dados = {
        "contador_orcamentos": 1,
        "catalogo_artigos": {
            "VV890608": {"descricao": "Oil System Cleaner", "preco_unitario": 10.570},
            "TXECOLUB": {"descricao": "Serviço ECO-LUB Dec-Lei 153/2003", "preco_unitario": 0.030},
            "LX4040": {"descricao": "Filtro de ar MAHLE", "preco_unitario": 14.610},
            "KL1002D": {"descricao": "Filtro de Combustível MAHLE", "preco_unitario": 40.980},
            "LA1505": {"descricao": "Filtro de habitáculo MAHLE", "preco_unitario": 20.560},
            "OX351D": {"descricao": "Filtro de Óleo MAHLE", "preco_unitario": 14.530},
            "02024MC": {"descricao": "Anilha de bujão", "preco_unitario": 0.813},
            "VV908805": {"descricao": "SynPower XL-III C3 0W-30", "preco_unitario": 16.650},
            "VV908809": {"descricao": "Valvolina 75W", "preco_unitario": 15.570},
            "ST": {"descricao": "Serviço Técnico / Mão de obra", "preco_unitario": 32.500}
        },
        "oficina": {
            "58-TH-77": {
                "cliente": "Cristiana Dionisio",
                "marca": "KIA",
                "modelo": "RIO IV",
                "versao": "1.4 CRDI 77",
                "km": 185000,
                "pecas": [
                    criar_linha_artigo("VV890608", "Oil System Cleaner", 1.00, 10.570, 0.0),
                    criar_linha_artigo("TXECOLUB", "Serviço ECO-LUB Dec-Lei 153/2003", 1.00, 0.030, 0.0),
                    criar_linha_artigo("LX4040", "Filtro de ar MAHLE", 1.00, 14.610, 0.0),
                    criar_linha_artigo("KL1002D", "Filtro de Combustível MAHLE", 1.00, 40.980, 0.0),
                    criar_linha_artigo("LA1505", "Filtro de habitáculo MAHLE", 1.00, 20.560, 0.0),
                    criar_linha_artigo("OX351D", "Filtro de Óleo MAHLE", 1.00, 14.530, 0.0),
                    criar_linha_artigo("02024MC", "Anilha de bujão", 1.00, 0.813, 0.0),
                    criar_linha_artigo("VV908805", "SynPower XL-III C3 0W-30", 5.30, 16.650, 0.0),
                    criar_linha_artigo("TXECOLUB", "Serviço ECO-LUB Dec-Lei 153/2003", 5.30, 0.070, 0.0),
                    criar_linha_artigo("VV908809", "Valvolina 75W", 1.80, 15.570, 0.0)
                ],
                "mao_obra_hora": 32.50,
                "horas_trabalho": 2.75,
                "estado": "Em reparação",
                "orcamento": ""
            }
        },
        "historico": []
    }

    return dados


def adicionar_veiculo(oficina, matricula, marca, modelo, versao, km, cliente):
    """
    Adiciona um veículo novo.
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
        "estado": "Em reparação",
        "orcamento": ""
    }

    return True


def procurar_artigo(catalogo, codigo):
    """
    Procura artigo pelo código.
    """
    if codigo in catalogo:
        return catalogo[codigo]

    return None


def adicionar_artigo_catalogo(catalogo, codigo, descricao, preco_unitario):
    """
    Adiciona artigo ao catálogo.
    """
    if codigo in catalogo:
        return False

    catalogo[codigo] = {
        "descricao": descricao,
        "preco_unitario": preco_unitario
    }

    return True


def calcular_total_linha(quantidade, preco_unitario, desconto):
    """Calcula uma linha usando Decimal e arredondamento a cêntimos."""
    quantidade = _decimal(quantidade)
    preco_unitario = _decimal(preco_unitario)
    desconto = _decimal(desconto)

    valor_bruto = _moeda(quantidade * preco_unitario)
    valor_desconto = _moeda(valor_bruto * desconto / Decimal("100"))
    total = _moeda(valor_bruto - valor_desconto)

    return tuple(_numero_json(v) for v in (valor_bruto, valor_desconto, total))


def criar_linha_artigo(codigo, descricao, quantidade, preco_unitario, desconto):
    """
    Cria uma linha de artigo para orçamento.
    """
    valor_bruto, valor_desconto, total = calcular_total_linha(
        quantidade,
        preco_unitario,
        desconto
    )

    linha = {
        "codigo": codigo,
        "descricao": descricao,
        "quantidade": quantidade,
        "preco_unitario": preco_unitario,
        "desconto": desconto,
        "valor_bruto": valor_bruto,
        "valor_desconto": valor_desconto,
        "total": total
    }

    return linha


def adicionar_peca_ao_veiculo(oficina, matricula, codigo, descricao, quantidade, preco_unitario, desconto):
    """
    Adiciona artigo/peça ao veículo.
    """
    if matricula not in oficina:
        return False

    linha = criar_linha_artigo(codigo, descricao, quantidade, preco_unitario, desconto)
    oficina[matricula]["pecas"].append(linha)

    return True


def alterar_desconto_artigo(oficina, matricula, indice_artigo, novo_desconto):
    """
    Altera desconto de artigo já registado.
    """
    desconto = _decimal(novo_desconto)
    if not desconto.is_finite() or desconto < 0 or desconto > 100:
        raise ValueError("O desconto deve estar entre 0 e 100%.")
        
    if matricula not in oficina:
        return False

    if indice_artigo < 0 or indice_artigo >= len(oficina[matricula]["pecas"]):
        return False

    artigo = oficina[matricula]["pecas"][indice_artigo]

    valor_bruto, valor_desconto, total = calcular_total_linha(
        artigo["quantidade"],
        artigo["preco_unitario"],
        desconto
    )

    artigo["desconto"] = float(desconto)
    artigo["valor_bruto"] = valor_bruto
    artigo["valor_desconto"] = valor_desconto
    artigo["total"] = total

    return True


def atualizar_mao_obra(oficina, matricula, valor_hora, horas_trabalho):
    """
    Atualiza mão de obra.
    """
    if matricula not in oficina:
        return False

    oficina[matricula]["mao_obra_hora"] = valor_hora
    oficina[matricula]["horas_trabalho"] = horas_trabalho

    return True


def calcular_total_pecas(pecas):
    """Soma os totais das peças com precisão decimal."""
    return _numero_json(_moeda(sum((_decimal(p["total"]) for p in pecas), Decimal("0"))))


def calcular_descontos_artigos(pecas):
    """Soma os descontos com precisão decimal."""
    total = sum((_decimal(p["valor_desconto"]) for p in pecas), Decimal("0"))
    return _numero_json(_moeda(total))


def calcular_total_mao_obra(valor_hora, horas_trabalho):
    """Calcula mão de obra com precisão decimal e arredonda a cêntimos."""
    return _numero_json(_moeda(_decimal(valor_hora) * _decimal(horas_trabalho)))


def calcular_orcamento(pecas, valor_hora, horas_trabalho):
    """Calcula peças, descontos, mão de obra, IVA e total com Decimal."""
    total_pecas = _moeda(sum((_decimal(p["total"]) for p in pecas), Decimal("0")))
    total_descontos = _moeda(sum((_decimal(p["valor_desconto"]) for p in pecas), Decimal("0")))
    total_mao_obra = _moeda(_decimal(valor_hora) * _decimal(horas_trabalho))
    subtotal = _moeda(total_pecas + total_mao_obra)
    iva = _moeda(subtotal * IVA)
    total = _moeda(subtotal + iva)

    return tuple(_numero_json(v) for v in (
        total_pecas, total_descontos, total_mao_obra, subtotal, iva, total
    ))


def calcular_faturacao_total(oficina):
    """Calcula a faturação prevista dos veículos ainda ativos."""
    total_faturacao = Decimal("0")
    for dados in oficina.values():
        valores = calcular_orcamento(
            dados["pecas"], dados["mao_obra_hora"], dados["horas_trabalho"]
        )
        total_faturacao += _decimal(valores[-1])
    return _numero_json(_moeda(total_faturacao))


def reparacao_mais_cara(oficina):
    """
    Devolve a reparação mais cara.
    """
    if len(oficina) == 0:
        return None

    matricula_mais_cara = None
    valor_mais_caro = -1

    for matricula, dados in oficina.items():
        total_pecas, total_descontos, total_mao_obra, subtotal, iva, total = calcular_orcamento(
            dados["pecas"],
            dados["mao_obra_hora"],
            dados["horas_trabalho"]
        )

        if total > valor_mais_caro:
            valor_mais_caro = total
            matricula_mais_cara = matricula

    return matricula_mais_cara, valor_mais_caro


def procurar_veiculo(oficina, matricula):
    """
    Procura veículo pela matrícula.
    """
    if matricula in oficina:
        return oficina[matricula]

    return None


def alterar_estado(oficina, matricula, novo_estado):
    """
    Altera estado da reparação.
    """
    if matricula not in oficina:
        return False

    oficina[matricula]["estado"] = novo_estado
    return True


def concluir_veiculo(oficina, historico, matricula):
    """
    Move um veículo da oficina para o histórico.
    """
    if matricula not in oficina:
        return False

    veiculo = oficina.pop(matricula)
    veiculo["matricula"] = matricula
    veiculo["estado"] = "Concluído"
    from datetime import date
    veiculo["data_conclusao"] = date.today().isoformat()
    historico.append(veiculo)

    return True


def contar_veiculos(oficina):
    """
    Conta veículos ativos.
    """
    return len(oficina)


def calcular_media_orcamentos(oficina):
    """
    Calcula média dos orçamentos.
    """
    if len(oficina) == 0:
        return 0

    total = _decimal(calcular_faturacao_total(oficina))
    media = _moeda(total / Decimal(len(oficina)))

    return _numero_json(media)


def gerar_numero_orcamento(dados):
    """Gera número automático de orçamento."""
    ano = datetime.now().year
    numero = f"EST{ano}/{dados['contador_orcamentos']:03d}"
    dados["contador_orcamentos"] += 1
    return numero


def editar_artigo_catalogo(catalogo, codigo, nova_descricao, novo_preco):
    """Atualiza a descrição e o preço de um artigo existente."""
    if codigo not in catalogo:
        return False
    if not str(nova_descricao).strip():
        raise ValueError("A descrição não pode ficar vazia.")
    preco = _decimal(novo_preco)
    if not preco.is_finite() or preco < 0:
        raise ValueError("O preço tem de ser um número válido e não negativo.")
    catalogo[codigo] = {
        "descricao": str(nova_descricao).strip(),
        "preco_unitario": float(preco)
    }
    return True


def eliminar_artigo_catalogo(catalogo, codigo):
    """Remove um artigo do catálogo, sem alterar peças já associadas a veículos."""
    if codigo not in catalogo:
        return False
    del catalogo[codigo]
    return True


def editar_dados_veiculo(oficina, matricula, cliente, marca, modelo, versao, km):
    """Atualiza os dados principais de um veículo que ainda está na oficina."""
    if matricula not in oficina:
        return False
    campos = [cliente, marca, modelo, versao]
    if any(not str(campo).strip() for campo in campos):
        raise ValueError("Os campos de texto são obrigatórios.")
    if isinstance(km, bool) or int(km) < 0:
        raise ValueError("Os quilómetros não podem ser negativos.")
    oficina[matricula].update({
        "cliente": str(cliente).strip(),
        "marca": str(marca).strip().upper(),
        "modelo": str(modelo).strip().upper(),
        "versao": str(versao).strip(),
        "km": int(km)
    })
    return True

