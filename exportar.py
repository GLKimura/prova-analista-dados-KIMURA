import sqlite3
import pandas as pd

conn = sqlite3.connect('dados.db')
df = pd.read_sql('SELECT * FROM vendas', conn)
df.to_csv('vendas.csv', index=False)
conn.close()
print('vendas.csv criado com', len(df), 'registros')