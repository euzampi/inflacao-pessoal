# Baixa as séries do IPCA (geral e por grupo) e da Selic da API do Banco Central (SGS)
# Uso: python coletar.py
import time
import pandas as pd
import requests

SERIES = {
    433: "IPCA",
    1635: "Alimentação e bebidas",
    1636: "Habitação",
    1637: "Artigos de residência",
    1638: "Vestuário",
    1639: "Transportes",
    1640: "Comunicação",
    1641: "Saúde e cuidados pessoais",
    1642: "Despesas pessoais",
    1643: "Educação",
    4390: "Selic",
}
URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
INICIO = "01/01/2015"


def baixa(codigo, tentativas=3):
    params = {"formato": "json", "dataInicial": INICIO}
    for i in range(tentativas):
        try:
            r = requests.get(URL.format(codigo=codigo), params=params, timeout=30)
            r.raise_for_status()
            return pd.DataFrame(r.json())
        except requests.RequestException as erro:
            print(f"  tentativa {i + 1} falhou: {erro}")
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"Não consegui baixar a série {codigo}")


partes = []
for codigo, nome in SERIES.items():
    df = baixa(codigo)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = pd.to_numeric(df["valor"])
    df["codigo"], df["serie"] = codigo, nome
    partes.append(df)
    ult = df.iloc[-1]
    print(f"{codigo:>5} {nome:<27} {len(df):>4} meses | último: {ult.data:%m/%Y} = {ult.valor:.2f}%")

base = pd.concat(partes, ignore_index=True)[["codigo", "serie", "data", "valor"]]
base.to_csv("dados/series.csv", index=False)
print(f"\nSalvo: dados/series.csv ({len(base):,} linhas)")
