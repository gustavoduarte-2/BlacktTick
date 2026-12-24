# BlacktTick
<div align="center"> <img width="2560" height="800" alt="image" src="https://github.com/user-attachments/assets/c1ae26bd-08e5-4d3a-8218-bb63e534d7f7" />



![blacktick: venda de ingressos para eventos](docs/banner.png)

![Python](https://img.shields.io/badge/Python-3-c8ff3d?style=flat-square&labelColor=0b0b0f&logo=python&logoColor=c8ff3d)
![SQLite](https://img.shields.io/badge/SQL-SQLite-c8ff3d?style=flat-square&labelColor=0b0b0f&logo=sqlite&logoColor=c8ff3d)

**Venda de ingressos para eventos, com estoque controlado e entrada uma só vez.**

[Funções](#-o-que-o-sistema-faz) · [Executar](#-como-executar) · [Venda](#-como-uma-venda-acontece) · [Documentação](#-documentação)

</div>

---

## 🎯 Sobre o projeto

Projeto de estudo para praticar análise de sistemas: levantar requisitos, modelar o banco, programar as regras de negócio e testar. É usado pelo terminal.

## 🎟️ O que o sistema faz

| Função | Descrição |
|---|---|
| **Cadastros** | Eventos, lotes (ex.: Pista, VIP) e clientes |
| **Venda** | Gera um código único para cada ingresso |
| **Estoque** | Não vende além da quantidade do lote |
| **Cancelamento** | Cancela o pedido e devolve os ingressos ao estoque |
| **Portaria** | Cada código é aceito uma vez só |
| **Relatórios** | Vendas por evento e clientes que mais compraram |

## 🚀 Como executar

Precisa apenas do Python 3, sem instalar nenhuma biblioteca.

```bash
python main.py
```

Na primeira execução, o arquivo `blacktick.db` é criado com dados fictícios de exemplo. Para recomeçar do zero, apague esse arquivo. No Linux ou macOS, o comando pode ser `python3`.

Trecho da lista de eventos:

```text
[1] Festival Indie - Parque Central (fictício) - 2027-02-22 16:00
    lote 1: Pista - R$ 80,00 - 200 disponíveis
    lote 2: VIP - R$ 180,00 - 30 disponíveis
```

Para rodar os testes:

```bash
python -m unittest
```

## 🔄 Como uma venda acontece

```mermaid
flowchart LR
    A[Cliente, lote e quantidade] --> B[Conferir regras]
    B -->|falhou| C[Nada é gravado]
    B -->|passou| D[Criar pedido]
    D --> E[Gerar ingressos com código]
```

## 📚 Documentação

- [Requisitos, regras de negócio e casos de uso](docs/requisitos.md)
- [Modelo de dados (diagrama ER e dicionário)](docs/modelo-de-dados.md)
- `index.html`: página de apresentação do projeto

## 🗂️ Organização

```text
main.py                  menu no terminal (entrada e saída de dados)
blacktick/banco.py       conexão e criação do banco
blacktick/cadastros.py   eventos, lotes e clientes
blacktick/vendas.py      venda, cancelamento e portaria
blacktick/relatorios.py  consultas dos relatórios
sql/schema.sql           tabelas
sql/dados_exemplo.sql    dados fictícios
tests/                   testes automatizados
docs/                    documentação e imagem
index.html               página de apresentação
```

## ⚠️ Limitações

- Não há pagamento: a venda é apenas registrada.
- Não há login nem níveis de acesso.
- O sistema funciona só pelo terminal.

## 🔭 Próximos passos possíveis

- Cancelar um evento inteiro
- Meia-entrada
- Versão web do sistema

