import unittest

from funcoes_oficina import (
    calcular_total_linha, calcular_orcamento, concluir_veiculo, criar_linha_artigo,
    editar_artigo_catalogo, eliminar_artigo_catalogo, editar_dados_veiculo,
    alterar_desconto_artigo
)


class TestesAutoExpert(unittest.TestCase):
    def test_calculo_linha_arredonda_a_centimos(self):
        bruto, desconto, total = calcular_total_linha(3, 0.333, 10)
        self.assertEqual((bruto, desconto, total), (1.00, 0.10, 0.90))

    def test_orcamento_com_iva(self):
        pecas = [criar_linha_artigo("P1", "Peça", 2, 10.00, 10)]
        resultado = calcular_orcamento(pecas, 20, 1.5)
        self.assertEqual(resultado, (18.0, 2.0, 30.0, 48.0, 11.04, 59.04))

    def test_concluir_move_veiculo_para_historico(self):
        oficina = {"58-TH-77": {"cliente": "Cliente", "pecas": [], "estado": "Em reparação"}}
        historico = []
        self.assertTrue(concluir_veiculo(oficina, historico, "58-TH-77"))
        self.assertNotIn("58-TH-77", oficina)
        self.assertEqual(len(historico), 1)
        self.assertEqual(historico[0]["estado"], "Concluído")
        self.assertIn("data_conclusao", historico[0])

    def test_nao_conclui_matricula_inexistente(self):
        oficina = {}
        historico = []
        self.assertFalse(concluir_veiculo(oficina, historico, "00-AA-00"))
        self.assertEqual(historico, [])


    def test_editar_artigo_catalogo(self):
        catalogo = {"P1": {"descricao": "Filtro", "preco_unitario": 10.0}}
        self.assertTrue(editar_artigo_catalogo(catalogo, "P1", "Filtro novo", 12.5))
        self.assertEqual(catalogo["P1"]["descricao"], "Filtro novo")
        self.assertEqual(catalogo["P1"]["preco_unitario"], 12.5)

    def test_eliminar_artigo_catalogo(self):
        catalogo = {"P1": {"descricao": "Filtro", "preco_unitario": 10.0}}
        self.assertTrue(eliminar_artigo_catalogo(catalogo, "P1"))
        self.assertNotIn("P1", catalogo)

    def test_editar_dados_veiculo(self):
        oficina = {"AA-00-AA": {"cliente": "A", "marca": "X", "modelo": "Y", "versao": "Z", "km": 10}}
        self.assertTrue(editar_dados_veiculo(oficina, "AA-00-AA", "B", "KIA", "RIO", "1.4", 20))
        self.assertEqual(oficina["AA-0acrescento não 0-AA"]["cliente"], "B")
        self.assertEqual(oficina["AA-00-AA"]["km"], 20)
        
    def test_alterar_desconto_artigo(self):
        oficina = {
            "AA-00-AA": {
                "pecas": [
                    criar_linha_artigo("P1", "Filtro", 1, 100, 0)
                ]
            }
        }

        self.assertTrue(
            alterar_desconto_artigo(oficina, "AA-00-AA", 0, 15)
        )
        self.assertEqual(
            oficina["AA-00-AA"]["pecas"][0]["desconto"], 15.0
        )
        self.assertEqual(
            oficina["AA-00-AA"]["pecas"][0]["total"], 85.0
        )

    def test_rejeitar_desconto_fora_do_intervalo(self):
        oficina = {
            "AA-00-AA": {
                "pecas": [
                    criar_linha_artigo("P1", "Filtro", 1, 100, 0)
                ]
            }
        }

        with self.assertRaises(ValueError):
            alterar_desconto_artigo(oficina, "AA-00-AA", 0, 120)

    def test_rejeitar_preco_negativo_artigo(self):
        catalogo = {"P1": {"descricao": "Filtro", "preco_unitario": 10.0}}
        with self.assertRaises(ValueError):
            editar_artigo_catalogo(catalogo, "P1", "Filtro", -1)

if __name__ == "__main__":
    unittest.main()
