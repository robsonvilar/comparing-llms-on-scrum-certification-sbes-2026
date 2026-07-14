import pandas as pd
import math
import os

# ===== CONFIGURAÇÕES =====
arquivo_entrada = "PSM_I_CERTIFICATION.xlsx"  # Nome do seu arquivo
pasta_saida = "partes_divididas"  # Pasta onde salvar os arquivos
numero_partes = 10
# ==========================

# Criar pasta de saída se não existir
os.makedirs(pasta_saida, exist_ok=True)

# Ler o arquivo Excel
df = pd.read_excel(arquivo_entrada)

# Calcular o tamanho de cada parte
total_linhas = len(df)
linhas_por_parte = math.ceil(total_linhas / numero_partes)

print(f"Total de linhas: {total_linhas}")
print(f"Linhas por parte: {linhas_por_parte}")

# Dividir e salvar
for i in range(numero_partes):
    inicio = i * linhas_por_parte
    fim = inicio + linhas_por_parte
    df_parte = df.iloc[inicio:fim]

    if not df_parte.empty:
        nome_arquivo_saida = os.path.join(
            pasta_saida,
            f"parte_{i+1}.xlsx"
        )
        df_parte.to_excel(nome_arquivo_saida, index=False)
        print(f"Arquivo salvo: {nome_arquivo_saida}")

print("Divisão concluída com sucesso!")