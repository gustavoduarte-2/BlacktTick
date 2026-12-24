-- Estrutura do banco de dados do blacktick (SQLite)

CREATE TABLE IF NOT EXISTS evento (
    id         INTEGER PRIMARY KEY,
    nome       TEXT NOT NULL,
    local      TEXT NOT NULL,
    data_hora  TEXT NOT NULL            -- formato AAAA-MM-DD HH:MM
);

-- Cada evento tem um ou mais lotes (ex.: Pista, VIP)
CREATE TABLE IF NOT EXISTS lote (
    id              INTEGER PRIMARY KEY,
    evento_id       INTEGER NOT NULL REFERENCES evento (id),
    nome            TEXT    NOT NULL,
    preco_centavos  INTEGER NOT NULL CHECK (preco_centavos >= 0),
    quantidade      INTEGER NOT NULL CHECK (quantidade > 0),
    UNIQUE (evento_id, nome)
);

CREATE TABLE IF NOT EXISTS cliente (
    id     INTEGER PRIMARY KEY,
    nome   TEXT NOT NULL,
    email  TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS pedido (
    id          INTEGER PRIMARY KEY,
    cliente_id  INTEGER NOT NULL REFERENCES cliente (id),
    criado_em   TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'CONFIRMADO'
                CHECK (status IN ('CONFIRMADO', 'CANCELADO'))
);

CREATE TABLE IF NOT EXISTS ingresso (
    id              INTEGER PRIMARY KEY,
    pedido_id       INTEGER NOT NULL REFERENCES pedido (id),
    lote_id         INTEGER NOT NULL REFERENCES lote (id),
    codigo          TEXT    NOT NULL UNIQUE,
    preco_centavos  INTEGER NOT NULL,   -- preço pago no momento da compra
    status          TEXT    NOT NULL DEFAULT 'VALIDO'
                    CHECK (status IN ('VALIDO', 'USADO', 'CANCELADO'))
);
