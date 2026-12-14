"""
main.py
Projeto Auto-Expert - Gestão de Oficina

Versão completa:
- Registo de veículos com marca, modelo e versão
- Catálogo de artigos por código
- Preenchimento automático de artigo e preço
- Várias peças numa só entrada com pergunta s/n
- Desconto por artigo
- Gestão de descontos antes de emitir fatura/estimativa
- Mão de obra por hora e horas de trabalho
- IVA 23%
- Guardar dados em JSON com cópia de segurança automática
- Recuperação dos dados através de cópia de segurança
- Histórico de reparações concluídas
- Exportar orçamento/estimativa para ficheiro TXT
""" 

import json
import os
import re
import math
import shutil
from datetime import datetime, timedelta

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
    calcular_media_orcamentos,
    gerar_numero_orcamento,
    editar_artigo_catalogo,
    procurar_artigo,
    adicionar_artigo_catalogo,
    editar_dados_veiculo,
    alterar_desconto_artigo,
    eliminar_artigo_catalogo,
)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FICHEIRO_DADOS = os.path.join(BASE_DIR, "dados_oficina.json")


def carregar_dados():
    """Carrega os dados; se o ficheiro estiver danificado, tenta a cópia de segurança."""
    try:
        with open(FICHEIRO_DADOS, "r", encoding="utf-8") as ficheiro:
            return json.load(ficheiro)
    except FileNotFoundError:
        dados = criar_dados_iniciais()
        guardar_dados(dados)
        return dados
    except json.JSONDecodeError:
        backup = FICHEIRO_DADOS + ".bak"
        if os.path.exists(backup):
            try:
                with open(backup, "r", encoding="utf-8") as ficheiro:
                    dados = json.load(ficheiro)
                print("Aviso: o ficheiro principal estava danificado. Foram recuperados os dados da cópia de segurança.")
                temporario = FICHEIRO_DADOS + ".tmp"
                with open(temporario, "w", encoding="utf-8") as ficheiro:
                json.dump(dados, ficheiro, indent=4, ensure_ascii=False)
                ficheiro.flush()
                os.fsync(ficheiro.fileno())
                
                os.replace(temporario, FICHEIRO_DADOS)                
                return dados            
            except (OSError, json.JSONDecodeError):
                pass
        raise RuntimeError(
            "O ficheiro de dados está danificado e não existe uma cópia de segurança válida. "
            "Não foram criados dados novos para evitar perder informação."
        )


def guardar_dados(dados):
    """Guarda os dados de forma segura e mantém uma cópia da versão anterior."""
    temporario = FICHEIRO_DADOS + ".tmp"
    backup = FICHEIRO_DADOS + ".bak"
    if os.path.exists(FICHEIRO_DADOS):
        shutil.copy2(FICHEIRO_DADOS, backup)
    with open(temporario, "w", encoding="utf-8") as ficheiro:
        json.dump(dados, ficheiro, indent=4, ensure_ascii=False)
        ficheiro.flush()
        os.fsync(ficheiro.fileno())
    os.replace(temporario, FICHEIRO_DADOS)
    return True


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
            valor = float(input(mensagem).replace(",", "."))
            if not math.isfinite(valor):
                raise ValueError
            return valor
        except ValueError:
            print("Erro: deve inserir um número válido e finito.")


def ler_matricula(mensagem):
    """Lê e valida uma matrícula no formato XX-XX-XX."""
    while True:
        entrada = input(mensagem).strip().upper().replace(" ", "").replace("_", "-")
        compacta = entrada.replace("-", "")
        if re.fullmatch(r"[A-Z0-9]{6}", compacta):
            return f"{compacta[:2]}-{compacta[2:4]}-{compacta[4:]}"
        print("Erro: introduza uma matrícula com 6 letras/números (ex.: 58-TH-77).")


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


def ler_percentagem(mensagem):
    while True:
        valor = ler_float(mensagem)

        if valor >= 0 and valor <= 100:
            return valor

        print(f"Erro: a percentagem deve estar entre 0 e 100.")


def listar_catalogo(dados):
    catalogo = dados["catalogo_artigos"]

    print(f"\n========== CATÁLOGO DE ARTIGOS ==========")

    if len(catalogo) == 0:
        print(f"Não existem artigos registados.")
        return

    print(f"{'Código':<12}{'Descrição':<45}{'Preço':>12}")

    for codigo, artigo in catalogo.items():
        print(f"{codigo:<12}{artigo['descricao']:<45}{artigo['preco_unitario']:>12.3f} €")


def registar_veiculo(dados):
    oficina = dados["oficina"]

    print(f"\n========== REGISTAR VEÍCULO ==========")

    matricula = ler_matricula("Insira a matrícula: ")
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
        guardar_dados(dados)
        print(f"Veículo {matricula} registado com sucesso.")
    else:
        print(f"Erro: já existe um veículo com a matrícula {matricula}.")


def adicionar_artigos(dados):
    oficina = dados["oficina"]
    catalogo = dados["catalogo_artigos"]

    print(f"\n========== ADICIONAR ARTIGOS / PEÇAS ==========")

    matricula = ler_matricula("Insira a matrícula do veículo: ")

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    while True:
        codigo = ler_texto_obrigatorio("Insira o código do artigo: ").upper()
        artigo_catalogo = procurar_artigo(catalogo, codigo)

        if artigo_catalogo is not None:
            descricao = artigo_catalogo["descricao"]
            preco_unitario = artigo_catalogo["preco_unitario"]

            print(f"Artigo encontrado no catálogo.")
            print(f"Descrição: {descricao}")
            print(f"Preço unitário: {preco_unitario:.3f} €")
        else:
            print(f"Artigo não encontrado no catálogo.")
            descricao = ler_texto_obrigatorio("Insira a descrição do novo artigo: ")

            while True:
                preco_unitario = ler_float("Insira o preço unitário do novo artigo: ")

                if preco_unitario >= 0:
                    break

                print("Erro: o preço não pode ser negativo.")

            guardar_catalogo = ler_sim_nao("Pretende guardar este artigo no catálogo? (s/n): ")

            if guardar_catalogo == "s":
                adicionar_artigo_catalogo(catalogo, codigo, descricao, preco_unitario)
                print(f"Artigo {codigo} guardado no catálogo.")

        while True:
            quantidade = ler_float("Insira a quantidade: ")

            if quantidade > 0:
                break

            print("Erro: a quantidade tem de ser superior a zero.")

        desconto = ler_percentagem("Insira o desconto do artigo (%): ")

        adicionar_peca_ao_veiculo(
            oficina,
            matricula,
            codigo,
            descricao,
            quantidade,
            preco_unitario,
            desconto
        )

        total_bruto, valor_desconto, total_linha = calcular_total_linha(
            quantidade, preco_unitario, desconto
        )

        guardar_dados(dados)

        print(f"Artigo '{descricao}' adicionado com sucesso.")
        print(f"Valor bruto: {total_bruto:.2f} €")
        print(f"Desconto: {valor_desconto:.2f} €")
        print(f"Total da linha: {total_linha:.2f} €")

        resposta = ler_sim_nao("Pretende adicionar mais um artigo? (s/n): ")

        if resposta == "n":
            break

    print(f"Registo de artigos terminado.")


def adicionar_mao_obra(dados):
    oficina = dados["oficina"]

    print(f"\n========== MÃO DE OBRA ==========")

    matricula = ler_matricula("Insira a matrícula do veículo: ")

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
    guardar_dados(dados)

    print(f"Mão de obra atualizada com sucesso.")
    print(f"Valor/hora: {valor_hora:.2f} €")
    print(f"Horas de trabalho: {horas_trabalho:.2f} h")


def mostrar_linhas_artigos(oficina, matricula):
    veiculo = oficina[matricula]

    if len(veiculo["pecas"]) == 0:
        print(f"Não existem artigos associados a este veículo.")
        return

    print(f"\n{'Nº':<4}{'Código':<12}{'Descrição':<38}{'Qtd':>8}{'Preço':>10}{'Desc.':>9}{'Total':>11}")

    for i, peca in enumerate(veiculo["pecas"], start=1):
        print(f"{i:<4}{peca['codigo']:<12}{peca['descricao']:<38}{peca['quantidade']:>8.2f}{peca['preco_unitario']:>10.3f}{peca['desconto']:>8.1f}%{peca['total']:>11.2f}")


def gerir_descontos(dados):
    oficina = dados["oficina"]

    print(f"\n========== GERIR DESCONTOS ==========")

    matricula = ler_matricula("Insira a matrícula do veículo: ")

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    if len(oficina[matricula]["pecas"]) == 0:
        print(f"Este veículo ainda não tem artigos.")
        return

    while True:
        mostrar_linhas_artigos(oficina, matricula)

        numero = ler_inteiro("Escolha o número do artigo para alterar desconto: ")
        indice = numero - 1

        if indice < 0 or indice >= len(oficina[matricula]["pecas"]):
            print(f"Erro: artigo inválido.")
        else:
            novo_desconto = ler_percentagem("Insira o novo desconto (%): ")
            alterar_desconto_artigo(oficina, matricula, indice, novo_desconto)
            guardar_dados(dados)
            print(f"Desconto alterado com sucesso.")

        continuar = ler_sim_nao("Pretende alterar outro desconto? (s/n): ")

        if continuar == "n":
            break


def obter_texto_orcamento(dados, matricula, emitir_numero):
    oficina = dados["oficina"]
    veiculo = oficina[matricula]

    if emitir_numero:
        numero_orcamento = gerar_numero_orcamento(dados)
        veiculo["orcamento"] = numero_orcamento
    else:
        numero_orcamento = veiculo.get("orcamento", "")

        if numero_orcamento == "":
            numero_orcamento = "Pré-visualização"

    data = datetime.now()
    validade = data + timedelta(days=15)

    total_pecas, total_descontos, total_mao_obra, subtotal, iva, total = calcular_orcamento(
        veiculo["pecas"],
        veiculo["mao_obra_hora"],
        veiculo["horas_trabalho"]
    )

    linhas = []
    linhas.append("============================================================")
    linhas.append("AUTO-EXPERT - ESTIMATIVA DE REPARAÇÃO")
    linhas.append("============================================================")
    linhas.append(f"Nº Documento: {numero_orcamento}")
    linhas.append(f"Data: {data.strftime('%d/%m/%Y')}")
    linhas.append(f"Válido até: {validade.strftime('%d/%m/%Y')}")
    linhas.append("")
    linhas.append(f"Cliente: {veiculo['cliente']}")
    linhas.append(f"Matrícula: {matricula}")
    linhas.append(f"Marca: {veiculo['marca']}")
    linhas.append(f"Modelo: {veiculo['modelo']}")
    linhas.append(f"Versão: {veiculo['versao']}")
    linhas.append(f"Km atuais: {veiculo['km']} km")
    linhas.append(f"Estado: {veiculo['estado']}")
    linhas.append("")
    linhas.append(f"{'Código':<12}{'Descrição':<34}{'Qtd':>7}{'Preço':>10}{'Desc.':>8}{'Total':>10}")
    linhas.append("-" * 82)

    for peca in veiculo["pecas"]:
        descricao = peca["descricao"][:34]
        linhas.append(
            f"{peca['codigo']:<12}{descricao:<34}{peca['quantidade']:>7.2f}"
            f"{peca['preco_unitario']:>10.3f}{peca['desconto']:>7.1f}%{peca['total']:>10.2f}"
        )

    linhas.append(
        f"{'ST':<12}{'Serviço Técnico / Mão de obra':<34}{veiculo['horas_trabalho']:>7.2f}"
        f"{veiculo['mao_obra_hora']:>10.3f}{0:>7.1f}%{total_mao_obra:>10.2f}"
    )

    linhas.append("-" * 82)
    linhas.append(f"Descontos em artigos: {total_descontos:.2f} €")
    linhas.append(f"Total líquido: {subtotal:.2f} €")
    linhas.append(f"IVA 23%: {iva:.2f} €")
    linhas.append(f"Total: {total:.2f} €")
    linhas.append("============================================================")

    texto = "\n".join(linhas)

    return texto


def consultar_orcamento(dados):
    oficina = dados["oficina"]

    print(f"\n========== CONSULTAR ORÇAMENTO ==========")

    matricula = ler_matricula("Insira a matrícula do veículo: ")

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    texto = obter_texto_orcamento(dados, matricula, False)
    print(f"\n{texto}")


def exportar_orcamento_txt(dados, matricula, texto):
    pasta_atual = os.path.dirname(os.path.abspath(__file__))
    nome_ficheiro = f"orcamento_{matricula.replace('-', '_')}.txt"
    caminho_ficheiro = os.path.join(pasta_atual, nome_ficheiro)

    with open(caminho_ficheiro, "w", encoding="utf-8") as ficheiro:
        ficheiro.write(texto)

    return caminho_ficheiro


def emitir_fatura_estimativa(dados):
    oficina = dados["oficina"]

    print(f"\n========== EMITIR FATURA / ESTIMATIVA ==========")

    matricula = ler_matricula("Insira a matrícula do veículo: ")

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    resposta = ler_sim_nao("Pretende rever ou alterar descontos antes de emitir? (s/n): ")

    if resposta == "s":
        while True:
            mostrar_linhas_artigos(oficina, matricula)
            numero = ler_inteiro("Escolha o número do artigo para alterar desconto, ou 0 para terminar: ")

            if numero == 0:
                break

            indice = numero - 1

            if indice < 0 or indice >= len(oficina[matricula]["pecas"]):
                print(f"Erro: artigo inválido.")
            else:
                novo_desconto = ler_percentagem("Insira o novo desconto (%): ")
                alterar_desconto_artigo(oficina, matricula, indice, novo_desconto)
                print(f"Desconto atualizado.") 

    texto = obter_texto_orcamento(dados, matricula, True)
    nome_ficheiro = exportar_orcamento_txt(dados, matricula, texto)
    # Emitir uma estimativa não significa que a reparação esteja concluída.
    # A conclusão e passagem para o histórico são feitas na opção 11.
    guardar_dados(dados)

    print(f"\n{texto}")
    print(f"\nEstimativa emitida e exportada para o ficheiro: {nome_ficheiro}")




def gerir_catalogo(dados):
    """Menu para editar ou eliminar artigos do catálogo."""
    catalogo = dados["catalogo_artigos"]
    print("\n========== GERIR CATÁLOGO ==========")
    print("1 - Editar artigo")
    print("2 - Eliminar artigo")
    print("0 - Voltar")
    opcao = ler_inteiro("Escolha uma opção: ")
    if opcao == 0:
        return
    codigo = ler_texto_obrigatorio("Código do artigo: ").upper()
    if codigo not in catalogo:
        print("Erro: artigo não encontrado.")
        return
    if opcao == 1:
        descricao = ler_texto_obrigatorio("Nova descrição: ")
        while True:
            preco = ler_float("Novo preço unitário (€): ")
            if preco >= 0:
                break
            print("Erro: o preço não pode ser negativo.")
        editar_artigo_catalogo(catalogo, codigo, descricao, preco)
        guardar_dados(dados)
        print("Artigo atualizado com sucesso.")
    elif opcao == 2:
        confirmar = ler_sim_nao(
            f"Confirma a eliminação de '{catalogo[codigo]['descricao']}'? (s/n): "
        )
        if confirmar == "s":
            eliminar_artigo_catalogo(catalogo, codigo)
            guardar_dados(dados)
            print("Artigo eliminado do catálogo. As reparações antigas mantêm os seus dados.")
        else:
            print("Operação cancelada.")
    else:
        print("Opção inválida.")


def editar_veiculo_menu(dados):
    """Permite corrigir os dados de um veículo ativo."""
    oficina = dados["oficina"]
    print("\n========== EDITAR DADOS DO VEÍCULO ==========")
    matricula = ler_matricula("Matrícula do veículo: ")
    if matricula not in oficina:
        print("Erro: veículo não encontrado na oficina.")
        return
    atual = oficina[matricula]
    print("Deixe um campo vazio para manter o valor atual.")
    cliente = input(f"Cliente [{atual['cliente']}]: ").strip() or atual["cliente"]
    marca = input(f"Marca [{atual['marca']}]: ").strip() or atual["marca"]
    modelo = input(f"Modelo [{atual['modelo']}]: ").strip() or atual["modelo"]
    versao = input(f"Versão [{atual['versao']}]: ").strip() or atual["versao"]
    km_txt = input(f"Quilómetros [{atual['km']}]: ").strip()
    if km_txt:
        try:
            km = int(km_txt)
            if km < 0:
                raise ValueError
        except ValueError:
            print("Erro: indique um número inteiro de quilómetros igual ou superior a zero.")
            return
    else:
        km = atual["km"]
    editar_dados_veiculo(oficina, matricula, cliente, marca, modelo, versao, km)
    guardar_dados(dados)
    print("Dados do veículo atualizados com sucesso.")




def listar_veiculos(dados):
    oficina = dados["oficina"]

    if len(oficina) == 0:
        print(f"\nNão existem veículos registados.")
        return

    print(f"\n========== LISTA DE VEÍCULOS ==========")

    for matricula, veiculo in oficina.items():
        total_pecas, total_descontos, total_mao_obra, subtotal, iva, total = calcular_orcamento(
            veiculo["pecas"],
            veiculo["mao_obra_hora"],
            veiculo["horas_trabalho"]
        )

        print(f"\nMatrícula: {matricula}")
        print(f"Cliente: {veiculo['cliente']}")
        print(f"Marca: {veiculo['marca']}")
        print(f"Modelo: {veiculo['modelo']}")
        print(f"Versão: {veiculo['versao']}")
        print(f"Km atuais: {veiculo['km']} km")
        print(f"Estado: {veiculo['estado']}")
        print(f"Número de artigos: {len(veiculo['pecas'])}")
        print(f"Descontos em artigos: {total_descontos:.2f} €")
        print(f"Subtotal: {subtotal:.2f} €")
        print(f"IVA 23%: {iva:.2f} €")
        print(f"Total: {total:.2f} €")


def pesquisar_veiculo(dados):
    oficina = dados["oficina"]

    print(f"\n========== PESQUISAR VEÍCULO ==========")

    pesquisa = ler_texto_obrigatorio("Pesquisar por matrícula ou cliente: ").upper()
    encontrados = 0

    for matricula, veiculo in oficina.items():
        if pesquisa in matricula.upper() or pesquisa in veiculo["cliente"].upper():
            encontrados += 1
            total_pecas, total_descontos, total_mao_obra, subtotal, iva, total = calcular_orcamento(
                veiculo["pecas"],
                veiculo["mao_obra_hora"],
                veiculo["horas_trabalho"]
            )

            print(f"\nMatrícula: {matricula}")
            print(f"Cliente: {veiculo['cliente']}")
            print(f"Marca/Modelo/Versão: {veiculo['marca']} {veiculo['modelo']} {veiculo['versao']}")
            print(f"Total atual: {total:.2f} €")

    if encontrados == 0:
        print(f"Não foram encontrados veículos.")


def mudar_estado_reparacao(dados):
    oficina = dados["oficina"]

    print(f"\n========== ALTERAR ESTADO ==========")

    matricula = ler_matricula("Insira a matrícula: ")

    if matricula not in oficina:
        print(f"Erro: veículo não encontrado.")
        return

    print(f"\n1 - Em reparação")
    print(f"2 - A aguardar peças")
    print("Para concluir e arquivar, utilize a opção 11 do menu principal.")

    opcao = ler_inteiro("Escolha o novo estado: ")

    if opcao == 1:
        novo_estado = "Em reparação"
    elif opcao == 2:
        novo_estado = "A aguardar peças"
    else:
        print(f"Opção inválida.")
        return

    alterar_estado(oficina, matricula, novo_estado)
    guardar_dados(dados)

    print(f"Estado do veículo {matricula} alterado para '{novo_estado}'.")


def concluir_reparacao(dados):
    oficina = dados["oficina"]
    historico = dados["historico"]

    print(f"\n========== CONCLUIR E ARQUIVAR REPARAÇÃO ==========")

    matricula = ler_matricula("Insira a matrícula a concluir: ")

    if matricula not in oficina:
        print("Erro: veículo não encontrado ou já arquivado.")
        return

    sucesso = concluir_veiculo(oficina, historico, matricula)

    if sucesso:
        guardar_dados(dados)
        print(f"Veículo {matricula} concluído e guardado no histórico.")
    else:
        print(f"Erro: veículo não encontrado.")


def listar_historico(dados):
    historico = dados["historico"]

    print(f"\n========== HISTÓRICO DE REPARAÇÕES ==========")

    if len(historico) == 0:
        print(f"Ainda não existem reparações concluídas no histórico.")
        return

    for veiculo in historico:
        total_pecas, total_descontos, total_mao_obra, subtotal, iva, total = calcular_orcamento(
            veiculo["pecas"],
            veiculo["mao_obra_hora"],
            veiculo["horas_trabalho"]
        )

        print(f"\nMatrícula: {veiculo['matricula']}")
        print(f"Cliente: {veiculo['cliente']}")
        print(f"Veículo: {veiculo['marca']} {veiculo['modelo']} {veiculo['versao']}")
        if veiculo.get("data_conclusao"):
            print(f"Data de conclusão: {veiculo['data_conclusao']}")
        print(f"Total: {total:.2f} €")


def mostrar_relatorio(dados):
    oficina = dados["oficina"]
    historico = dados["historico"]

    print(f"\n========== RELATÓRIO DA OFICINA ==========")

    total_veiculos = contar_veiculos(oficina)
    faturacao = calcular_faturacao_total(oficina)
    media = calcular_media_orcamentos(oficina)
    mais_cara = reparacao_mais_cara(oficina)

    print(f"Total de veículos ativos: {total_veiculos}")
    print(f"Total de reparações no histórico: {len(historico)}")
    print(f"Faturação prevista ativa: {faturacao:.2f} €")
    print(f"Média dos orçamentos ativos: {media:.2f} €")

    if mais_cara is None:
        print(f"Não existem reparações ativas.")
    else:
        matricula, valor = mais_cara
        print(f"Reparação ativa mais cara: {matricula} - {valor:.2f} €")



def gerir_agenda(dados):
    """Agenda de revisões com data, matrícula e nota do trabalho a realizar."""
    dados.setdefault("agenda", [])

    while True:
        print("\n========== AGENDA DE REVISÕES ==========")
        print("1 - Marcar revisão")
        print("2 - Consultar agenda")
        print("3 - Marcar revisão como realizada")
        print("4 - Eliminar marcação")
        print("0 - Voltar")

        opcao = ler_inteiro("Escolha uma opção: ")

        if opcao == 0:
            return

        elif opcao == 1:
            matricula = ler_matricula("Matrícula da viatura: ")
            data_txt = ler_texto_obrigatorio("Dia da revisão (DD/MM/AAAA): ")
            try:
                data_revisao = datetime.strptime(data_txt, "%d/%m/%Y").date()
            except ValueError:
                print("Data inválida. Utilize o formato DD/MM/AAAA.")
                continue

            nota = ler_texto_obrigatorio(
                "Nota — o que é necessário fazer na revisão: "
            )

            dados["agenda"].append({
                "data": data_revisao.isoformat(),
                "matricula": matricula,
                "nota": nota,
                "estado": "Agendada",
                "criada_em": datetime.now().isoformat(timespec="minutes")
            })
            guardar_dados(dados)
            print("Revisão adicionada à agenda com sucesso.")

        elif opcao == 2:
            marcacoes = sorted(
                enumerate(dados["agenda"]),
                key=lambda item: (item[1].get("data", ""), item[1].get("matricula", ""))
            )
            print("\n================ AGENDA DA OFICINA ================")
            if not marcacoes:
                print("Não existem revisões agendadas.")
            else:
                for numero, (indice_original, marcacao) in enumerate(marcacoes, start=1):
                    try:
                        data_legivel = datetime.strptime(
                            marcacao["data"], "%Y-%m-%d"
                        ).strftime("%d/%m/%Y")
                    except (ValueError, KeyError):
                        data_legivel = marcacao.get("data", "Sem data")
                    print(f"\n{numero}. {data_legivel} | Matrícula: {marcacao.get('matricula', '-')}")
                    print(f"   Nota: {marcacao.get('nota', marcacao.get('tipo', 'Sem nota'))}")
                    print(f"   Estado: {marcacao.get('estado', 'Agendada')}")
            print("===================================================")

        
        elif opcao in (3, 4):
            if not dados["agenda"]:
                print("Não existem marcações.")
                continue

            marcacoes = sorted(
                enumerate(dados["agenda"]),
                key=lambda item: (item[1].get("data", ""), item[1].get("matricula", "") )
            )

            for numero, (indice_original, marcacao) in enumerate(marcacoes, start=1):
                print(
                    f"{numero} - {marcacao.get('data', '')} | "
                    f"{marcacao.get('matricula', '')} | "
                    f"{marcacao.get('nota', marcacao.get('tipo', ''))} | "
                    f"{marcacao.get('estado', 'Agendada')}"
                )

            if opcao == 3:
                numero = ler_inteiro("Número da marcação realizada: ")
            else:
                numero = ler_inteiro("Número da marcação a eliminar: ")

            if 1 <= numero <= len(marcacoes):
                indice_original = marcacoes[numero - 1][0]

                if opcao == 3:
                    dados["agenda"][indice_original]["estado"] = "Realizada"
                    guardar_dados(dados)
                    print("Marcação atualizada.")
                else:
                    removida = dados["agenda"].pop(indice_original)
                    guardar_dados(dados)
                    print(f"Marcação de {removida.get('matricula', '')} eliminada.")
            else:
                print("Número de marcação inválido.")

def menu():
    dados = carregar_dados ()
    while True:
        print(f"\n================ AUTO-EXPERT ================")
        print(f"1 - Registar novo veículo")
        print(f"2 - Listar veículos")
        print(f"3 - Listar catálogo de artigos")
        print(f"4 - Adicionar artigos / peças")
        print(f"5 - Adicionar mão de obra")
        print(f"6 - Gerir descontos dos artigos")
        print(f"7 - Consultar orçamento")
        print(f"8 - Emitir fatura / estimativa e exportar TXT")
        print(f"9 - Pesquisar veículo por matrícula ou cliente")
        print(f"10 - Alterar estado da reparação")
        print(f"11 - Concluir e arquivar reparação")
        print(f"12 - Listar histórico")
        print(f"13 - Relatório da oficina")
        print("14 - Agenda de revisões")
        print("15 - Editar dados de veículo")
        print("16 - Gerir catálogo de artigos")
        print("0 - Sair")

        opcao = ler_inteiro("Escolha uma opção: ")

        if opcao == 1:
            registar_veiculo(dados)
        elif opcao == 2:
            listar_veiculos(dados)
        elif opcao == 3:
            listar_catalogo(dados)
        elif opcao == 4:
            adicionar_artigos(dados)
        elif opcao == 5:
            adicionar_mao_obra(dados)
        elif opcao == 6:
            gerir_descontos(dados)
        elif opcao == 7:
            consultar_orcamento(dados)
        elif opcao == 8:
            emitir_fatura_estimativa(dados)
        elif opcao == 9:
            pesquisar_veiculo(dados)
        elif opcao == 10:
            mudar_estado_reparacao(dados)
        elif opcao == 11:
            concluir_reparacao(dados)
        elif opcao == 12:
            listar_historico(dados)
        elif opcao == 13:
            mostrar_relatorio(dados)
        elif opcao == 14:
            gerir_agenda(dados)
        elif opcao == 15:
            editar_veiculo_menu(dados)
        elif opcao == 16:
            gerir_catalogo(dados)
        elif opcao == 0:
            guardar_dados(dados)
            print(f"Obrigado por utilizar o Auto-Expert. A sair...")
            break

if __name__ == "__main__":
    menu()
