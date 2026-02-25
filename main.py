import yfinance as yf
import pandas as pd
import psycopg2

# baixando os dados financeiros
dados = yf.download("PETR4.SA", start="2023-01-01")

# achatar colunas para resolver MultiIndex e funcionar o código
dados.columns = dados.columns.get_level_values(0)

# resetar índice
df = dados.reset_index()

# renomear colunas
df.columns = ['data', 'open', 'high', 'low', 'close', 'volume']

print(df.head())

# conectar no banco (postgres)
conn = psycopg2.connect(
    host="localhost",
    database="postgres",
    user="guilhermebaptista",
    password="1234"
)

cursor = conn.cursor()

# criando as tabelas
cursor.execute("""
CREATE TABLE IF NOT EXISTS petr4 (
data DATE,
open FLOAT,
high FLOAT,
low FLOAT,
close FLOAT,
volume FLOAT
)
""")

conn.commit()

# inserindo os dados
for _, row in df.iterrows():

    cursor.execute("""
    INSERT INTO petr4 (data, open, high, low, close, volume)
    VALUES (%s, %s, %s, %s, %s, %s)
    """,
    (
        row['data'],
        float(row['open']),
        float(row['high']),
        float(row['low']),
        float(row['close']),
        float(row['volume'])
    ))

conn.commit()

cursor.close()
conn.close()

print("Dados inseridos com sucesso!")