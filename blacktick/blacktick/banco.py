"""Conexão com o banco de dados SQLite."""
import sqlite3
from pathlib import Path

PASTA_SQL = Path(__file__).resolve().parent.parent / "sql"


class RegraDeNegocio(Exception):
    """Erro quando uma operação quebra uma regra do sistema."""


def conectar(caminho="blacktick.db"):
    # isolation_level=None: as transações são abertas por nós (BEGIN / COMMIT)
    conexao = sqlite3.connect(caminho, isolation_level=None)
    conexao.row_factory = sqlite3.Row  # permite acessar coluna pelo nome
    conexao.execute("PRAGMA foreign_keys = ON")  # o SQLite vem com isso desligado
    return conexao


def executar_arquivo(conexao, nome):
    conexao.executescript((PASTA_SQL / nome).read_text(encoding="utf-8"))


def preparar_banco(conexao):
    """Cria as tabelas e, se o banco estiver vazio, insere os dados de exemplo."""
    executar_arquivo(conexao, "schema.sql")
    total = conexao.execute("SELECT COUNT(*) FROM evento").fetchone()[0]
    if total == 0:
        executar_arquivo(conexao, "dados_exemplo.sql")
