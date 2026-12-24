"""blacktick - venda de ingressos pelo terminal. Execute com: python main.py"""
from blacktick import cadastros, relatorios, vendas
from blacktick.banco import RegraDeNegocio, conectar, preparar_banco

MENU = """
===== BLACKTICK =====
1. Listar eventos e lotes
2. Cadastrar evento
3. Adicionar lote a um evento
4. Cadastrar cliente
5. Vender ingressos
6. Cancelar pedido
7. Validar ingresso (portaria)
8. Relatórios
0. Sair
"""


def ler_inteiro(pergunta):
    texto = input(pergunta).strip()
    try:
        return int(texto)
    except ValueError:
        raise RegraDeNegocio("Digite um número inteiro.")


def ler_preco(pergunta):
    """Lê um preço como 25,50 e devolve em centavos (2550)."""
    texto = input(pergunta).strip().replace(",", ".")
    try:
        return round(float(texto) * 100)
    except (ValueError, OverflowError):
        raise RegraDeNegocio("Preço inválido.")


def reais(centavos):
    return f"R$ {centavos / 100:.2f}".replace(".", ",")


def mostrar_eventos(conexao):
    for evento in cadastros.listar_eventos(conexao):
        print(f"\n[{evento['id']}] {evento['nome']} - {evento['local']} - {evento['data_hora']}")
        for lote in cadastros.listar_lotes(conexao, evento["id"]):
            print(f"    lote {lote['id']}: {lote['nome']} - {reais(lote['preco_centavos'])}"
                  f" - {lote['disponiveis']} disponíveis")


def novo_evento(conexao):
    nome = input("Nome: ")
    local = input("Local: ")
    data_hora = input("Data e hora (AAAA-MM-DD HH:MM): ")
    evento_id = cadastros.cadastrar_evento(conexao, nome, local, data_hora)
    print(f"Evento {evento_id} cadastrado.")


def novo_lote(conexao):
    mostrar_eventos(conexao)
    evento_id = ler_inteiro("\nNúmero do evento: ")
    nome = input("Nome do lote: ")
    preco = ler_preco("Preço em reais: ")
    quantidade = ler_inteiro("Quantidade de ingressos: ")
    cadastros.adicionar_lote(conexao, evento_id, nome, preco, quantidade)
    print("Lote cadastrado.")


def novo_cliente(conexao):
    nome = input("Nome: ")
    email = input("E-mail: ")
    cliente_id = cadastros.cadastrar_cliente(conexao, nome, email)
    print(f"Cliente {cliente_id} cadastrado.")


def nova_venda(conexao):
    for cliente in cadastros.listar_clientes(conexao):
        print(f"[{cliente['id']}] {cliente['nome']} ({cliente['email']})")
    cliente_id = ler_inteiro("Número do cliente: ")
    mostrar_eventos(conexao)
    lote_id = ler_inteiro("\nNúmero do lote: ")
    quantidade = ler_inteiro("Quantidade: ")
    pedido_id, codigos = vendas.vender(conexao, cliente_id, lote_id, quantidade)
    print(f"Pedido {pedido_id} confirmado. Códigos: {', '.join(codigos)}")


def cancelamento(conexao):
    vendas.cancelar_pedido(conexao, ler_inteiro("Número do pedido: "))
    print("Pedido cancelado.")


def portaria(conexao):
    vendas.validar_ingresso(conexao, input("Código do ingresso: "))
    print("Entrada liberada.")


def mostrar_relatorios(conexao):
    print("\nVendas por evento:")
    for linha in relatorios.vendas_por_evento(conexao):
        print(f"  {linha['nome']}: {linha['vendidos']}/{linha['capacidade']} ingressos,"
              f" {reais(linha['receita_centavos'])}")
    print("\nClientes que mais compraram:")
    for linha in relatorios.melhores_clientes(conexao):
        print(f"  {linha['nome']}: {linha['ingressos']} ingressos, {reais(linha['total_centavos'])}")


ACOES = {
    "1": mostrar_eventos,
    "2": novo_evento,
    "3": novo_lote,
    "4": novo_cliente,
    "5": nova_venda,
    "6": cancelamento,
    "7": portaria,
    "8": mostrar_relatorios,
}


def main():
    conexao = conectar()
    preparar_banco(conexao)
    try:
        while True:
            print(MENU)
            opcao = input("Escolha: ").strip()
            if opcao == "0":
                break
            acao = ACOES.get(opcao)
            if acao is None:
                print("Opção inválida.")
                continue
            try:
                acao(conexao)
            except (RegraDeNegocio, OverflowError) as erro:
                print(f"Erro: {erro}")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        conexao.close()


if __name__ == "__main__":
    main()
