# Modelo de dados

## Diagrama entidade-relacionamento

```mermaid
erDiagram
    EVENTO ||--o{ LOTE : possui
    CLIENTE ||--o{ PEDIDO : faz
    PEDIDO ||--|{ INGRESSO : contem
    LOTE ||--o{ INGRESSO : gera

    EVENTO {
        int id PK
        string nome
        string local
        string data_hora
    }
    LOTE {
        int id PK
        int evento_id FK
        string nome
        int preco_centavos
        int quantidade
    }
    CLIENTE {
        int id PK
        string nome
        string email UK
    }
    PEDIDO {
        int id PK
        int cliente_id FK
        string criado_em
        string status
    }
    INGRESSO {
        int id PK
        int pedido_id FK
        int lote_id FK
        string codigo UK
        int preco_centavos
        string status
    }
```

## Dicionário de dados

| Tabela | Guarda | Observações |
|---|---|---|
| `evento` | Nome, local e data do evento | Data no formato `AAAA-MM-DD HH:MM` |
| `lote` | Tipos de ingresso de um evento | O nome não se repete no mesmo evento |
| `cliente` | Quem compra | E-mail único |
| `pedido` | Uma compra de um cliente | `CONFIRMADO` ou `CANCELADO` |
| `ingresso` | Cada entrada vendida | `VALIDO`, `USADO` ou `CANCELADO` |

## Decisões de modelagem

- **A quantidade disponível não é gravada.** Ela é calculada (`quantidade do lote` menos `ingressos não cancelados`), assim não há dois números que possam ficar diferentes.
- **O preço é copiado para o ingresso.** Se o preço do lote mudar, o histórico das vendas continua correto.
- **Preços em centavos, como inteiro.** Evita erros de arredondamento com números decimais.
- **Cancelar não apaga.** O registro muda de status, para manter o histórico.
