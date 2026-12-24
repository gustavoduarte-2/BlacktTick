"""Cadastro e consulta de eventos, lotes e clientes."""
from datetime import datetime

from blacktick.banco import RegraDeNegocio

FORMATO_DATA = "%Y-%m-%d %H:%M"


def cadastrar_evento(conexao, nome, local, data_hora):
    if not nome.strip() or not local.strip():
        raise RegraDeNegocio("Nome e local são obrigatórios.")
    try:
        data = datetime.strptime(data_hora.strip(), FORMATO_DATA)
    except ValueError:
        raise RegraDeNegocio("Use a data no formato AAAA-MM-DD HH:MM.")
    if data <= datetime.now():
        raise RegraDeNegocio("A data do evento precisa ser no futuro.")

    cursor = conexao.execute(
        "INSERT INTO evento (nome, local, data_hora) VALUES (?, ?, ?)",
        (nome.strip(), local.strip(), data.strftime(FORMATO_DATA)),
    )
    return cursor.lastrowid


def adicionar_lote(conexao, evento_id, nome, preco_centavos, quantidade):
    if not nome.strip():
        raise RegraDeNegocio("O nome do lote é obrigatório.")
    if preco_centavos < 0:
        raise RegraDeNegocio("O preço não pode ser negativo.")
    if quantidade <= 0:
        raise RegraDeNegocio("A quantidade precisa ser maior que zero.")
    evento = conexao.execute("SELECT id FROM evento WHERE id = ?", (evento_id,)).fetchone()
    if evento is None:
        raise RegraDeNegocio("Evento não encontrado.")
    repetido = conexao.execute(
        "SELECT id FROM lote WHERE evento_id = ? AND nome = ?", (evento_id, nome.strip())
    ).fetchone()
    if repetido:
        raise RegraDeNegocio("Esse evento já tem um lote com esse nome.")

    cursor = conexao.execute(
        "INSERT INTO lote (evento_id, nome, preco_centavos, quantidade) VALUES (?, ?, ?, ?)",
        (evento_id, nome.strip(), preco_centavos, quantidade),
    )
    return cursor.lastrowid


def cadastrar_cliente(conexao, nome, email):
    nome = nome.strip()
    email = email.strip().lower()
    if not nome:
        raise RegraDeNegocio("O nome é obrigatório.")
    if "@" not in email or "." not in email.split("@")[-1]:
        raise RegraDeNegocio("E-mail inválido.")
    if conexao.execute("SELECT id FROM cliente WHERE email = ?", (email,)).fetchone():
        raise RegraDeNegocio("Já existe um cliente com esse e-mail.")

    cursor = conexao.execute("INSERT INTO cliente (nome, email) VALUES (?, ?)", (nome, email))
    return cursor.lastrowid


def listar_eventos(conexao):
    return conexao.execute(
        "SELECT id, nome, local, data_hora FROM evento ORDER BY data_hora"
    ).fetchall()


def listar_lotes(conexao, evento_id):
    """Lotes de um evento, com a quantidade ainda disponível."""
    return conexao.execute(
        """
        SELECT l.id, l.nome, l.preco_centavos,
               l.quantidade - COUNT(i.id) AS disponiveis
        FROM lote l
        LEFT JOIN ingresso i ON i.lote_id = l.id AND i.status <> 'CANCELADO'
        WHERE l.evento_id = ?
        GROUP BY l.id
        ORDER BY l.preco_centavos
        """,
        (evento_id,),
    ).fetchall()


def listar_clientes(conexao):
    return conexao.execute("SELECT id, nome, email FROM cliente ORDER BY nome").fetchall()
