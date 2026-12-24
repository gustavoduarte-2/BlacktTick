# Requisitos do blacktick

## 1. Objetivo

Controlar a venda de ingressos de eventos pequenos, sem vender mais do que a capacidade e sem permitir que o mesmo ingresso entre duas vezes.

## 2. Atores

| Ator | O que faz |
|---|---|
| Organizador | Cadastra eventos e lotes, consulta relatórios |
| Vendedor | Cadastra clientes, vende e cancela pedidos |
| Portaria | Valida o código do ingresso na entrada |

O cliente compra o ingresso, mas não usa o sistema diretamente. Nesta versão não há login: qualquer pessoa no terminal acessa todas as opções.

## 3. Requisitos funcionais

| Código | Requisito |
|---|---|
| RF01 | Cadastrar evento com nome, local, data e hora |
| RF02 | Cadastrar lotes de um evento com nome, preço e quantidade |
| RF03 | Cadastrar cliente com nome e e-mail |
| RF04 | Listar eventos, lotes e ingressos disponíveis |
| RF05 | Vender ingressos de um lote para um cliente |
| RF06 | Cancelar um pedido |
| RF07 | Validar um ingresso na portaria |
| RF08 | Mostrar vendas e receita por evento |
| RF09 | Mostrar os clientes que mais compraram |

## 4. Requisitos não funcionais

| Código | Requisito |
|---|---|
| RNF01 | Rodar apenas com Python 3, sem bibliotecas externas |
| RNF02 | Guardar os dados em um banco SQLite local |
| RNF03 | Não gravar venda pela metade em caso de erro (transação) |
| RNF04 | Usar parâmetros nas consultas, para evitar SQL injection |

## 5. Regras de negócio

| Código | Regra | Onde está | Teste |
|---|---|---|---|
| RN01 | Não vender além da quantidade do lote | `vendas.vender` | `test_nao_vende_alem_do_estoque` |
| RN02 | Cada pedido tem de 1 a 5 ingressos | `vendas.vender` | `test_limite_por_pedido` |
| RN03 | Não vender para evento que já aconteceu | `vendas.vender` | `test_nao_vende_evento_passado` |
| RN04 | Cancelar o pedido devolve os ingressos ao estoque | `vendas.cancelar_pedido` | `test_cancelar_devolve_ao_estoque` |
| RN05 | Pedido com ingresso já usado não pode ser cancelado | `vendas.cancelar_pedido` | `test_ingresso_entra_uma_vez_so` |
| RN06 | Cada ingresso só entra uma vez; cancelado não entra | `vendas.validar_ingresso` | `test_ingresso_entra_uma_vez_so` |
| RN07 | Não repetir e-mail de cliente | `cadastros.cadastrar_cliente` | `test_email_repetido` |
| RN08 | Evento novo precisa ter data no futuro | `cadastros.cadastrar_evento` | `test_evento_no_passado_ou_data_errada` |
| RN09 | Lote precisa de quantidade maior que zero e preço não negativo | `cadastros.adicionar_lote` | `test_lote_invalido` |

## 6. Casos de uso principais

### UC01: Vender ingressos

**Ator:** vendedor. **Antes:** cliente, evento e lote cadastrados.

```mermaid
flowchart TD
    A[Escolher cliente, lote e quantidade] --> B{Quantidade entre 1 e 5?}
    B -- não --> X[Recusar a venda]
    B -- sim --> C{Cliente e lote existem?}
    C -- não --> X
    C -- sim --> D{Evento ainda vai acontecer?}
    D -- não --> X
    D -- sim --> E{Há ingressos disponíveis?}
    E -- não --> X
    E -- sim --> F[Criar pedido e ingressos com código único]
    F --> G[Mostrar número do pedido e códigos]
```

### UC02: Cancelar pedido

**Ator:** vendedor.

1. Informar o número do pedido.
2. O sistema confere se o pedido existe, se está confirmado e se nenhum ingresso foi usado.
3. O pedido e os ingressos passam para `CANCELADO` e voltam ao estoque.

**Alternativa:** se alguma conferência falhar, nada é alterado.

### UC03: Validar ingresso

**Ator:** portaria.

1. Informar o código do ingresso.
2. Se estiver `VALIDO`, passa para `USADO` e a entrada é liberada.

**Alternativas:** código inexistente, já usado ou cancelado mostram uma mensagem de erro.
