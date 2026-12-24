import unittest

from blacktick import cadastros, relatorios, vendas
from blacktick.banco import RegraDeNegocio, conectar, preparar_banco


class TesteBase(unittest.TestCase):
    def setUp(self):
        self.conexao = conectar(":memory:")  # banco novo, só na memória, a cada teste
        preparar_banco(self.conexao)
        self.evento = cadastros.cadastrar_evento(self.conexao, "Teste", "Sala 1", "2999-01-01 20:00")
        self.lote = cadastros.adicionar_lote(self.conexao, self.evento, "Único", 1000, 3)

    def tearDown(self):
        self.conexao.close()

    def disponiveis(self):
        return cadastros.listar_lotes(self.conexao, self.evento)[0]["disponiveis"]


class TesteVendas(TesteBase):
    def test_venda_gera_codigos_diferentes_e_baixa_estoque(self):
        _, codigos = vendas.vender(self.conexao, 1, self.lote, 2)
        self.assertEqual(len(set(codigos)), 2)
        self.assertEqual(self.disponiveis(), 1)

    def test_nao_vende_alem_do_estoque(self):
        vendas.vender(self.conexao, 1, self.lote, 2)
        with self.assertRaises(RegraDeNegocio):
            vendas.vender(self.conexao, 2, self.lote, 2)
        self.assertEqual(self.disponiveis(), 1)
        total_pedidos = self.conexao.execute("SELECT COUNT(*) FROM pedido").fetchone()[0]
        self.assertEqual(total_pedidos, 1)  # o pedido recusado não ficou gravado

    def test_limite_por_pedido(self):
        for quantidade in (0, -1, vendas.MAXIMO_POR_PEDIDO + 1):
            with self.assertRaises(RegraDeNegocio):
                vendas.vender(self.conexao, 1, self.lote, quantidade)

    def test_nao_vende_evento_passado(self):
        self.conexao.execute("UPDATE evento SET data_hora = '2000-01-01 20:00' WHERE id = ?",
                             (self.evento,))
        with self.assertRaises(RegraDeNegocio):
            vendas.vender(self.conexao, 1, self.lote, 1)

    def test_cliente_ou_lote_inexistente(self):
        with self.assertRaises(RegraDeNegocio):
            vendas.vender(self.conexao, 999, self.lote, 1)
        with self.assertRaises(RegraDeNegocio):
            vendas.vender(self.conexao, 1, 999, 1)


class TesteCancelamentoEPortaria(TesteBase):
    def test_cancelar_devolve_ao_estoque(self):
        pedido, codigos = vendas.vender(self.conexao, 1, self.lote, 3)
        vendas.cancelar_pedido(self.conexao, pedido)
        self.assertEqual(self.disponiveis(), 3)
        with self.assertRaises(RegraDeNegocio):
            vendas.validar_ingresso(self.conexao, codigos[0])
        with self.assertRaises(RegraDeNegocio):
            vendas.cancelar_pedido(self.conexao, pedido)

    def test_ingresso_entra_uma_vez_so(self):
        pedido, codigos = vendas.vender(self.conexao, 1, self.lote, 1)
        vendas.validar_ingresso(self.conexao, codigos[0].lower())
        with self.assertRaises(RegraDeNegocio):
            vendas.validar_ingresso(self.conexao, codigos[0])
        with self.assertRaises(RegraDeNegocio):  # já usado: não pode cancelar
            vendas.cancelar_pedido(self.conexao, pedido)

    def test_codigo_inexistente(self):
        with self.assertRaises(RegraDeNegocio):
            vendas.validar_ingresso(self.conexao, "NAOEXISTE")


class TesteCadastrosERelatorios(TesteBase):
    def test_email_repetido(self):
        with self.assertRaises(RegraDeNegocio):
            cadastros.cadastrar_cliente(self.conexao, "Outra Ana", "ANA@example.com")

    def test_evento_no_passado_ou_data_errada(self):
        for data in ("2000-01-01 10:00", "01/01/2999"):
            with self.assertRaises(RegraDeNegocio):
                cadastros.cadastrar_evento(self.conexao, "X", "Y", data)

    def test_lote_invalido(self):
        casos = [(self.evento, "Único", 100, 1), (self.evento, "B", -1, 1),
                 (self.evento, "C", 100, 0), (999, "D", 100, 1)]
        for caso in casos:
            with self.assertRaises(RegraDeNegocio):
                cadastros.adicionar_lote(self.conexao, *caso)

    def test_relatorios_ignoram_cancelados(self):
        vendas.vender(self.conexao, 1, self.lote, 2)
        cancelado, _ = vendas.vender(self.conexao, 2, self.lote, 1)
        vendas.cancelar_pedido(self.conexao, cancelado)

        linha = next(l for l in relatorios.vendas_por_evento(self.conexao) if l["nome"] == "Teste")
        self.assertEqual((linha["vendidos"], linha["capacidade"], linha["receita_centavos"]),
                         (2, 3, 2000))
        clientes = relatorios.melhores_clientes(self.conexao)
        self.assertEqual([(c["nome"], c["ingressos"]) for c in clientes], [("Ana Exemplo", 2)])


if __name__ == "__main__":
    unittest.main()
