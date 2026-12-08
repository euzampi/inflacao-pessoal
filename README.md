# 📈 Qual é a SUA inflação?

App web que calcula a **inflação pessoal** de cada um: você informa quanto gasta por mês em cada área (mercado, aluguel, transporte, faculdade...) e o app compara com o **IPCA oficial** e com o rendimento da **Selic**.

**👉 Teste o app: https://inflacao-persona.streamlit.app/**

![App](imagens/app.png)

## 🎯 O que os dados mostram (jan/2020 a out/2026)

| Achado | Resultado |
|---|---|
| IPCA acumulado desde 2020 | **44,9%**: R$ 100 de 2020 equivalem a R$ 144,85 hoje |
| Alimentação e bebidas desde 2020 | **62,4%**, o grupo que mais subiu |
| Comunicação desde 2020 | **14,6%**, o que menos subiu |
| Selic acumulada desde 2020 | **93,0%**, quase o dobro da inflação |
| IPCA em 12 meses (out/26) | **4,63%** |
| Juro real em 12 meses (out/26) | **9,2%** (Selic descontada a inflação) |
| R$ 1.000 parados na conta desde 2020 | hoje compram o mesmo que **~R$ 690** |

**Conclusão:** o IPCA é a média de uma família típica, mas quase ninguém é a média. Quem gasta mais com mercado ou com saúde (como aposentados) teve uma inflação maior que a oficial. E dinheiro parado perdeu cerca de um terço do poder de compra desde 2020, enquanto a Selic rendeu bem acima da inflação.

## 🛠️ O que foi feito em cada etapa

| Etapa | Ferramenta | O que foi feito |
|---|---|---|
| Coleta | **Python** (`requests`) | Consome a API do Sistema Gerenciador de Séries Temporais (SGS) do Banco Central: IPCA, os 9 grupos do IPCA e a Selic, com nova tentativa automática se a API falhar |
| Análise | **pandas** | `pivot` (formato largo), acumulado em 12 meses com `rolling` + produto de (1 + taxa), ranking dos grupos, juro real |
| App | **Streamlit** + **Plotly** | Entrada de gastos em R$ com perfis prontos, inflação pessoal como média ponderada mensal acumulada com `cumprod`, gráficos interativos e cache dos dados |
| Deploy | **GitHub** + **Streamlit Community Cloud** | App publicado com link público |

## ▶️ Como rodar

```bash
pip install -r requirements.txt
python coletar.py                  # baixa os dados do Banco Central -> dados/series.csv
python analise.py                  # explora as séries no terminal
python -m streamlit run app.py     # abre o app no navegador
```

## 📚 Fonte

Banco Central do Brasil, SGS: séries 433 (IPCA), 1635 a 1643 (grupos do IPCA, que é calculado pelo IBGE) e 4390 (Selic acumulada no mês).
