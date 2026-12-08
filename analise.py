# Explora as séries com pandas: inflação acumulada, ranking de grupos e IPCA x Selic
# Uso: python analise.py
import pandas as pd

pd.set_option("display.width", 120)
df = pd.read_csv("dados/series.csv", parse_dates=["data"])

# 1. Formato largo: uma coluna por série (pivot)
largo = df.pivot(index="data", columns="serie", values="valor").sort_index()
# A Selic já tem os meses mais recentes, mas o IPCA ainda não: corta no último mês do IPCA
largo = largo.loc[:largo["IPCA"].last_valid_index()]
print("1. Últimos 6 meses (% no mês)\n", largo.tail(6).round(2), "\n")

# 2. Acumulado em 12 meses: produto de (1 + taxa) em janela móvel
fator = 1 + largo / 100
acum12 = (fator.rolling(12).apply(lambda x: x.prod(), raw=True) - 1) * 100
print("2. IPCA acumulado em 12 meses (últimos 6)\n", acum12["IPCA"].tail(6).round(2), "\n")

# 3. Qual grupo mais subiu nos últimos 12 meses e desde 2020?
grupos = [c for c in largo.columns if c not in ("IPCA", "Selic")]
ranking = pd.DataFrame({
    "12 meses": acum12[grupos].iloc[-1],
    "desde 2020": (fator.loc["2020":, grupos].prod() - 1) * 100,
}).sort_values("12 meses", ascending=False)
print("3. Ranking dos grupos (% acumulado)\n", ranking.round(1), "\n")

# 4. Juro real: Selic acumulada x IPCA acumulado em 12 meses
real = ((1 + acum12["Selic"] / 100) / (1 + acum12["IPCA"] / 100) - 1) * 100
print("4. Juro real em 12 meses (Selic descontada a inflação), últimos 6\n", real.tail(6).round(2), "\n")

# 5. Quanto R$ 100 de jan/2020 valem hoje?
desde = fator.loc["2020":]
print(f"5. R$ 100 de jan/2020 corrigidos pelo IPCA: R$ {100 * desde['IPCA'].prod():.2f}"
      f" | aplicados na Selic: R$ {100 * desde['Selic'].prod():.2f}")
