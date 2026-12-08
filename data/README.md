# Dados

Os arquivos de dados **não são versionados** (ficam no `.gitignore`). Para reproduzir o projeto, baixe o dataset e coloque os CSVs em `data/raw/`.

## Fonte

**Brazilian E-Commerce Public Dataset by Olist**: <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>

- Cerca de 100 mil pedidos reais feitos entre 2016 e 2018 em marketplaces brasileiros, anonimizados.
- Licença: CC BY-NC-SA 4.0 (uso não comercial, com atribuição).

## Opção A: download manual (mais simples)

1. Entre na sua conta do Kaggle (crie uma, se precisar).
2. Abra o link acima e clique em **Download**.
3. Extraia o `.zip` em `data/raw/`.

## Opção B: download pela linha de comando (Kaggle API)

1. No Kaggle, abra **Settings → API → Create New Token**. Um arquivo `kaggle.json` será baixado.
2. Mova o arquivo para `C:\Users\<seu-usuario>\.kaggle\kaggle.json` (no Linux/macOS: `~/.kaggle/kaggle.json`).
   **Nunca** coloque esse arquivo dentro do repositório.
3. Com o ambiente virtual ativado, rode na raiz do projeto:

```bash
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip
```

## Opção C: download direto, sem login (curl)

```bash
curl -L -o data/raw/olist.zip https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce
tar -xf data/raw/olist.zip -C data/raw     # funciona no Windows 10+, Linux e macOS
```

## Arquivos esperados em `data/raw/`

| Arquivo | Conteúdo |
|---|---|
| `olist_orders_dataset.csv` | Pedidos: status e todas as datas do ciclo (compra, aprovação, envio, entrega, prazo estimado) |
| `olist_order_items_dataset.csv` | Itens de cada pedido: produto, vendedor, preço, frete e prazo-limite de postagem |
| `olist_customers_dataset.csv` | Clientes: cidade, UF e CEP (prefixo) |
| `olist_sellers_dataset.csv` | Vendedores: cidade, UF e CEP (prefixo) |
| `olist_products_dataset.csv` | Produtos: categoria, peso e dimensões |
| `olist_order_reviews_dataset.csv` | Avaliações: nota de 1 a 5 e comentários |
| `olist_order_payments_dataset.csv` | Pagamentos: tipo, parcelas e valor |
| `olist_geolocation_dataset.csv` | Latitude e longitude por prefixo de CEP |
| `product_category_name_translation.csv` | Tradução das categorias (PT → EN) |

## Pastas

- `raw/`: CSVs originais, **nunca editados à mão**.
- `processed/`: saídas do ETL (banco SQLite `olist.db` e extrações para o Power BI).
