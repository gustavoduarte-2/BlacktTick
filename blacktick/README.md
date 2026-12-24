# 🎟️ blacktick

Sistema de venda de ingressos para eventos, feito em **Python** e **SQL (SQLite)** e usado pelo terminal.

É um projeto de estudo para praticar análise de sistemas: levantar requisitos, modelar o banco, programar as regras de negócio e testar.

## O que o sistema faz

- Cadastra eventos, lotes (ex.: Pista, VIP) e clientes
- Vende ingressos, gerando um código único para cada um
- Impede vender além da quantidade do lote
- Cancela pedidos e devolve os ingressos ao estoque
- Valida o ingresso na portaria (cada código entra uma vez só)
- Mostra vendas por evento e os clientes que mais compraram

## Como executar

Precisa apenas do Python 3, sem instalar nenhuma biblioteca.

```bash
python main.py
```

Na primeira execução, o arquivo `blacktick.db` é criado com dados fictícios de exemplo. Para recomeçar do zero, apague esse arquivo.

No Linux ou macOS, o comando pode ser `python3`.

## Como testar

```bash
python -m unittest
```

## Documentação

- [Requisitos, regras de negócio e casos de uso](docs/requisitos.md)
- [Modelo de dados (diagrama ER e dicionário)](docs/modelo-de-dados.md)

## Organização do projeto

```text
main.py                  menu no terminal (entrada e saída de dados)
blacktick/banco.py       conexão e criação do banco
blacktick/cadastros.py   eventos, lotes e clientes
blacktick/vendas.py      venda, cancelamento e portaria
blacktick/relatorios.py  consultas dos relatórios
sql/schema.sql           tabelas
sql/dados_exemplo.sql    dados fictícios
tests/                   testes automatizados
docs/                    documentação
```

## Limitações

- Não há pagamento: a venda é apenas registrada.
- Não há login nem níveis de acesso.
- A interface é só pelo terminal.

## Próximos passos possíveis

- Cancelar um evento inteiro
- Meia-entrada
- Versão web
