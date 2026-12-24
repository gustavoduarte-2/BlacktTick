"""Venda, cancelamento e validação de ingressos (as principais regras de negócio)."""
import secrets
from datetime import datetime

from blacktick.banco import RegraDeNegocio

MAXIMO_POR_PEDIDO = 5


def vender(conexao, cliente_id, lote_id, quantidade):
    """Cria um pedido com os ingressos. Devolve (número do pedido, lista de códigos)."""
    if not 1 <= quantidade <= MAXIMO_POR_PEDIDO:
        raise RegraDeNegocio(f"Cada pedido aceita de 1 a {MAXIMO_POR_PEDIDO} ingressos.")

    # BEGIN IMMEDIATE trava a escrita: duas vendas ao mesmo tempo não passam do limite
    conexao.execute("BEGIN IMMEDIATE")
    try:
        if conexao.execute("SELECT id FROM cliente WHERE id = ?", (cliente_id,)).fetchone() is None:
            raise RegraDeNegocio("Cliente não encontrado.")

        lote = conexao.execute(
            """
            SELECT l.preco_centavos, l.quantidade, e.data_hora
            FROM lote l
            JOIN evento e ON e.id = l.evento_id
            WHERE l.id = ?
            """,
            (lote_id,),
        ).fetchone()
        if lote is None:
            raise RegraDeNegocio("Lote não encontrado.")
        if lote["data_hora"] <= datetime.now().strftime("%Y-%m-%d %H:%M"):
            raise RegraDeNegocio("Esse evento já aconteceu.")

        vendidos = conexao.execute(
            "SELECT COUNT(*) FROM ingresso WHERE lote_id = ? AND status <> 'CANCELADO'",
            (lote_id,),
        ).fetchone()[0]
        disponiveis = lote["quantidade"] - vendidos
        if quantidade > disponiveis:
            raise RegraDeNegocio(f"Restam apenas {disponiveis} ingressos nesse lote.")

        pedido_id = conexao.execute(
            "INSERT INTO pedido (cliente_id, criado_em) VALUES (?, ?)",
            (cliente_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ).lastrowid

        codigos = []
        for _ in range(quantidade):
            codigo = secrets.token_hex(4).upper()  # código aleatório, difícil de adivinhar
            conexao.execute(
                "INSERT INTO ingresso (pedido_id, lote_id, codigo, preco_centavos) "
                "VALUES (?, ?, ?, ?)",
                (pedido_id, lote_id, codigo, lote["preco_centavos"]),
            )
            codigos.append(codigo)

        conexao.execute("COMMIT")
        return pedido_id, codigos
    except Exception:
        conexao.execute("ROLLBACK")  # deu erro: nada fica gravado pela metade
        raise


def cancelar_pedido(conexao, pedido_id):
    """Cancela o pedido inteiro e devolve os ingressos ao estoque."""
    conexao.execute("BEGIN IMMEDIATE")
    try:
        pedido = conexao.execute("SELECT status FROM pedido WHERE id = ?", (pedido_id,)).fetchone()
        if pedido is None:
            raise RegraDeNegocio("Pedido não encontrado.")
        if pedido["status"] == "CANCELADO":
            raise RegraDeNegocio("Esse pedido já foi cancelado.")
        usado = conexao.execute(
            "SELECT id FROM ingresso WHERE pedido_id = ? AND status = 'USADO'", (pedido_id,)
        ).fetchone()
        if usado:
            raise RegraDeNegocio("Não dá para cancelar: há ingresso já usado na portaria.")

        conexao.execute("UPDATE pedido SET status = 'CANCELADO' WHERE id = ?", (pedido_id,))
        conexao.execute("UPDATE ingresso SET status = 'CANCELADO' WHERE pedido_id = ?", (pedido_id,))
        conexao.execute("COMMIT")
    except Exception:
        conexao.execute("ROLLBACK")
        raise


def validar_ingresso(conexao, codigo):
    """Usado na portaria. Cada ingresso só entra uma vez."""
    codigo = codigo.strip().upper()
    # O UPDATE só altera se o ingresso ainda estiver VALIDO
    cursor = conexao.execute(
        "UPDATE ingresso SET status = 'USADO' WHERE codigo = ? AND status = 'VALIDO'", (codigo,)
    )
    if cursor.rowcount == 1:
        return

    ingresso = conexao.execute("SELECT status FROM ingresso WHERE codigo = ?", (codigo,)).fetchone()
    if ingresso is None:
        raise RegraDeNegocio("Código não encontrado.")
    if ingresso["status"] == "USADO":
        raise RegraDeNegocio("Esse ingresso já foi usado.")
    raise RegraDeNegocio("Esse ingresso foi cancelado.")
