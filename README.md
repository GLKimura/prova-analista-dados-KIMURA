# Prova Pratica - Analista de Dados (ETL + Power BI)

## Sobre o Projeto

Projeto de analise de dados desenvolvido como prova pratica para a vaga de Analista de Dados. Envolve pipeline ETL em Python, analise de dados com SQLite e dashboard interativo no Power BI.

## Dataset

- **Fonte:** [Superstore Dataset - Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)
- **Descricao:** Dataset de vendas de uma rede varejista americana com informacoes de pedidos, clientes, produtos e lucro
- **Registros:** 9.994
- **Campos:** Row ID, Order ID, Order Date, Ship Date, Ship Mode, Customer ID, Customer Name, Segment, Country, City, State, Postal Code, Region, Product ID, Category, Sub-Category, Product Name, Sales, Quantity, Discount, Profit


## Estrutura

```
prova-analista-dados-KIMURA/
├── README.md
├── requirements.txt
├── etl.py
├── conexao.py
├── queries.py
├── exportar.py
├── dados_originais.csv
├── dados.db
├── vendas.csv
├── resultados.txt
├── dashboard.png
└── dashboard.pbix
```

## Tecnologias

- Python 3.8+ (pandas, sqlalchemy)
- SQLite
- Power BI Desktop

## Como Executar

```bash
pip install -r requirements.txt
python etl.py dados_originais.csv dados.db
python queries.py
```

## Processo ETL

O pipeline ETL e composto por tres etapas principais executadas sequencialmente pelo script `etl.py`.

---

### Extract (Extracao)

A etapa de extracao e responsavel por carregar os dados brutos do arquivo de origem para a memoria.

- O script aceita arquivos nos formatos `.csv`, `.json` e `.xlsx`, detectando automaticamente a extensao
- Para arquivos CSV, tenta primeiro o encoding `UTF-8` e, em caso de falha, aplica `Latin-1` para garantir compatibilidade com arquivos gerados no Windows
- Apos a leitura, exibe no terminal o numero total de registros carregados e a lista de colunas encontradas, permitindo validacao imediata antes de prosseguir

---

### Transform (Transformacao)

A etapa de transformacao e o nucleo do pipeline. Sao aplicadas 7 transformacoes em sequencia sobre o DataFrame carregado:

**1. Remocao de Duplicatas**
Linhas completamente identicas sao eliminadas com `drop_duplicates()`. O numero de registros removidos e exibido no log para rastreabilidade. No dataset Superstore, 0 duplicatas foram encontradas.

**2. Tratamento de Valores Nulos**
Todos os valores ausentes (`NaN`) sao substituidos por `0` via `fillna(0)`. O total de celulas nulas tratadas e registrado no log. Essa abordagem garante que operacoes numericas posteriores nao falhem por valores faltantes.

**3. Normalizacao dos Nomes de Colunas**
Espacos em branco no inicio e fim dos nomes de colunas sao removidos com `str.strip()`, e espacos internos sao substituidos por underline (`_`) com `str.replace(' ', '_')`. Isso evita erros de referencia ao acessar colunas no SQLite e no Power BI.

Exemplo:
```
"Product Name"  →  "Product_Name"
"Order ID"      →  "Order_ID"
```

**4. Renomeacao de Colunas para Padrao do Sistema**
As colunas originais do Superstore sao mapeadas para os nomes esperados pelo restante do pipeline (`queries.py` e Power BI):

| Coluna Original | Coluna Renomeada |
|----------------|-----------------|
| Sales          | Valor           |
| Quantity       | Quantidade      |
| Category       | Categoria       |
| Product_Name   | Produto         |

Essa etapa e essencial para que as queries analiticas funcionem corretamente, pois dependem dos nomes padronizados.

**5. Conversao de Colunas de Data**
O script percorre todas as colunas e identifica automaticamente aquelas cujo nome contem `date` ou `data` (case insensitive). Essas colunas sao convertidas para o tipo `datetime` com `pd.to_datetime(..., errors='coerce')`. O parametro `errors='coerce'` garante que valores invalidos sejam convertidos para `NaT` em vez de gerar excecao, tornando o processo robusto.

Colunas convertidas no Superstore:
- `Order_Date` (Data do pedido)
- `Ship_Date` (Data de envio)

**6. Criacao da Coluna Calculada `Total`**
Caso o DataFrame contenha simultaneamente as colunas `Valor` e `Quantidade`, uma nova coluna `Total` e criada como o produto entre elas:

```python
df['Total'] = df['Valor'] * df['Quantidade']
```

Essa coluna representa a receita bruta por linha de pedido e e utilizada nas queries de soma total e no dashboard do Power BI.

**7. Padronizacao de Colunas Numericas**
Todas as colunas do tipo `float64` passam por uma conversao forcada com `pd.to_numeric(..., errors='coerce')` seguida de `fillna(0)`. Isso elimina eventuais valores corrompidos ou strings que tenham sido lidas como numericas, garantindo integridade dos dados antes do carregamento.

---

### Load (Carregamento)

A etapa de carregamento persiste o DataFrame transformado no banco de dados SQLite.

- Conecta ao arquivo `dados.db` via `sqlite3.connect()`
- Salva o DataFrame na tabela `vendas` usando `df.to_sql(..., if_exists='replace')`, substituindo a tabela caso ja exista
- Apos o carregamento, executa um `SELECT COUNT(*)` para confirmar o numero de registros gravados e exibe no log
- A conexao e encerrada apos a confirmacao

**Resultado do carregamento:**
```
[LOAD] Salvando em dados.db...
   Tabela 'vendas' com 9994 registros
SUCESSO - ETL Concluido!
```

## Resultados

| Metrica | Valor |
|---------|-------|
| Total Registros | 9.994 |
| Soma Total | R$ 1.131.840.435 |
| Total de Itens Vendidos | 37.873 |
| Lucro Total | R$ 1.799.876.340 |

## Dashboard Power BI

![Dashboard]
![alt text](image.png)

## Autor

Gabriel Lopes Kimura

24/Abril/2026
