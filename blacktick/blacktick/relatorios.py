"""Consultas para os relatórios do organizador."""


def vendas_por_evento(conexao):
    """Ingressos vendidos, capacidade e receita de cada evento."""
    return conexao.execute(
        """
        WITH capacidade AS (
            SELECT evento_id, SUM(quantidade) AS total
            FROM lote
            GROUP BY evento_id
        ),
        vendas AS (
            SELECT l.evento_id,
                   COUNT(i.id) AS vendidos,
                   SUM(i.preco_centavos) AS receita_centavos
            FROM ingresso i
            JOIN lote l ON l.id = i.lote_id
            WHERE i.status <> 'CANCELADO'
            GROUP BY l.evento_id
        )
        SELECT e.nome,
               COALESCE(v.vendidos, 0)         AS vendidos,
               COALESCE(c.total, 0)            AS capacidade,
               COALESCE(v.receita_centavos, 0) AS receita_centavos
        FROM evento e
        LEFT JOIN capacidade c ON c.evento_id = e.id
        LEFT JOIN vendas v     ON v.evento_id = e.id
        ORDER BY receita_centavos DESC, e.nome
        """
    ).fetchall()


def melhores_clientes(conexao, limite=5):
    """Clientes que mais compraram."""
    return conexao.execute(
        """
        SELECT c.nome,
               COUNT(i.id) AS ingressos,
               SUM(i.preco_centavos) AS total_centavos
        FROM cliente c
        JOIN pedido p   ON p.cliente_id = c.id
        JOIN ingresso i ON i.pedido_id = p.id
        WHERE i.status <> 'CANCELADO'
        GROUP BY c.id
        ORDER BY total_centavos DESC, c.nome
        LIMIT ?
        """,
        (limite,),
    ).fetchall()
