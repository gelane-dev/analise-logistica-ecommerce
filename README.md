# Análise de Desempenho Logístico de E-commerce

> 🚧 **Status: em desenvolvimento.** Os resultados e o dashboard serão publicados aqui quando cada etapa for concluída.

Análise de ponta a ponta (ETL em Python, consultas SQL e dashboard em Power BI) do desempenho logístico de um marketplace brasileiro, com cerca de 100 mil pedidos reais da [Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) feitos entre 2016 e 2018.

## Contexto

Em e-commerce, a entrega faz parte do produto. Um atraso gera contato no SAC, avaliação negativa e cliente que não volta a comprar. Trabalhei 4 anos em logística (estoque, conferência e expedição) e vi de perto como um gargalo em uma etapa da operação se espalha pelas seguintes. Neste projeto, uso dados reais para medir **onde** o processo atrasa, **quanto** isso custa em satisfação do cliente e **quem** concentra os problemas.

## Perguntas de negócio

| # | Pergunta | Por que importa |
|---|---|---|
| 1 | Qual a **taxa de entregas atrasadas** (entrega real depois da data prometida) e como ela varia por **estado** e por **mês**? | É o principal indicador de cumprimento da promessa feita ao cliente. |
| 2 | Quanto tempo leva cada etapa do ciclo (**compra → aprovação → postagem → entrega**)? Onde está o gargalo: no vendedor ou na transportadora? | Mostra onde agir: processo interno, vendedor ou transporte. |
| 3 | Em quais **regiões** e **categorias** o frete pesa mais, em reais e em **% do valor do produto**? | Frete caro reduz a conversão e a margem. |
| 4 | O atraso **derruba a nota** da avaliação? Em quanto, e a nota piora conforme o atraso aumenta? | Liga a operação logística à experiência do cliente. |
| 5 | Quais **vendedores** concentram mais atrasos? Eles postam depois do **prazo-limite de postagem**? | Separa um problema pontual de um problema estrutural de alguns parceiros. |
| 6 | *(bônus)* O **prazo prometido** é realista? Quantos dias antes (ou depois) da promessa os pedidos chegam? | Um prazo muito folgado esconde atrasos e pode afastar o cliente já no checkout. |

## Stack

- **Python + pandas**: limpeza e tratamento (datas, nulos, duplicados, tipos) e ETL para o SQLite.
- **SQLite + SQL**: uma consulta comentada por pergunta de negócio (JOIN, GROUP BY/HAVING, CTEs e funções de janela).
- **Power BI**: dashboard com os indicadores principais e filtros por estado e período.

## Estrutura do repositório

```
├── data/          # instruções de download (os CSVs não são versionados)
│   ├── raw/       # CSVs originais da Olist
│   └── processed/ # banco SQLite e extrações geradas pelo ETL
├── notebooks/     # exploração e checagem da qualidade dos dados
├── scripts/       # ETL: CSV → limpeza → SQLite
├── sql/           # uma consulta por pergunta de negócio
├── dashboard/     # arquivo do Power BI e prints (img/)
├── docs/          # documentação do projeto (vault do Obsidian)
└── requirements.txt
```

## Como rodar

```bash
# 1. Clonar o repositório
git clone https://github.com/gelane-dev/analise-logistica-ecommerce.git
cd analise-logistica-ecommerce

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Baixar os dados: siga data/README.md
```

Os passos de ETL, consultas e dashboard serão adicionados conforme o projeto avançar.

## Roadmap

- [x] Etapa 1: estrutura do repositório e definição das perguntas
- [ ] Etapa 2: exploração e diagnóstico da qualidade dos dados
- [ ] Etapa 3: ETL em Python → SQLite
- [ ] Etapa 4: SQL, perguntas 1 e 2 (atraso e etapas do ciclo)
- [ ] Etapa 5: SQL, perguntas 3 a 6 (frete, nota, vendedores e prazo)
- [ ] Etapa 6: dashboard no Power BI
- [ ] Etapa 7: conclusões, prints e documentação final

## Resultados

*Em breve.*

## Fonte dos dados

Olist, *Brazilian E-Commerce Public Dataset*, disponível no Kaggle sob a licença CC BY-NC-SA 4.0. Os dados são públicos e anonimizados.
