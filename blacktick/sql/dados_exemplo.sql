-- Dados fictícios para testar o sistema.
-- As datas são calculadas a partir de hoje, para os eventos nunca "vencerem".

INSERT INTO evento (id, nome, local, data_hora) VALUES
    (1, 'Festival Indie',         'Parque Central (fictício)', strftime('%Y-%m-%d 16:00', 'now', '+60 days')),
    (2, 'Semana de Tecnologia',   'Auditório Azul (fictício)', strftime('%Y-%m-%d 19:00', 'now', '+90 days'));

INSERT INTO lote (evento_id, nome, preco_centavos, quantidade) VALUES
    (1, 'Pista', 8000, 200),
    (1, 'VIP',  18000,  30),
    (2, 'Geral', 2500, 100);

INSERT INTO cliente (nome, email) VALUES
    ('Ana Exemplo',   'ana@example.com'),
    ('Bruno Exemplo', 'bruno@example.com');
