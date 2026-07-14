from pathlib import Path
import pandas as pd
import sys

BASE_DIR = Path(__file__).parent.parent.parent  # Project root

# ================================
# DIRETÓRIOS
# ================================
OUTPUT_PROMPT_1 = BASE_DIR / "03_output" / "01_output_prompt_1"
OUTPUT_PROMPT_2 = BASE_DIR / "03_output" / "02_output_prompt_2"
OUTPUT_PROMPT_3 = BASE_DIR / "03_output" / "03_output_prompt_3"
OUTPUT_JOIN = BASE_DIR / "03_output" / "04_join_outputs_1_2_3"

OUTPUT_JOIN.mkdir(parents=True, exist_ok=True)

EXPECTED_FILES = 10


def check_files():
    """
    Verifica se os 10 arquivos esperados existem em cada pasta.
    Se faltar algum, encerra o programa.
    """
    for i in range(1, EXPECTED_FILES + 1):

        f1 = OUTPUT_PROMPT_1 / f"{i:02d}_part_{i:02d}_processed_prompt1_deepseekchat_psm_i.xlsx"
        f2 = OUTPUT_PROMPT_2 / f"{i:02d}_part_{i:02d}_processed_prompt2_deepseekchat_psm_i.xlsx"
        f3 = OUTPUT_PROMPT_3 / f"{i:02d}_part_{i:02d}_processed_prompt3_deepseekchat_psm_i.xlsx"

        if not f1.exists() or not f2.exists() or not f3.exists():
            print(f"ERRO: Está faltando pelo menos um arquivo da parte {i:02d}.")
            print("Verifique se todos os 10 arquivos existem em cada pasta.")
            print(f"Prompt 1: {'OK' if f1.exists() else 'FALTANDO'} -> {f1.name}")
            print(f"Prompt 2: {'OK' if f2.exists() else 'FALTANDO'} -> {f2.name}")
            print(f"Prompt 3: {'OK' if f3.exists() else 'FALTANDO'} -> {f3.name}")
            sys.exit(1)


def process_parts():
    """
    Junta as partes e adiciona as colunas de prompt2 e prompt3 ao dataset do prompt1.
    """
    final_datasets = []

    for i in range(1, EXPECTED_FILES + 1):

        f1 = OUTPUT_PROMPT_1 / f"{i:02d}_part_{i:02d}_processed_prompt1_deepseekchat_psm_i.xlsx"
        f2 = OUTPUT_PROMPT_2 / f"{i:02d}_part_{i:02d}_processed_prompt2_deepseekchat_psm_i.xlsx"
        f3 = OUTPUT_PROMPT_3 / f"{i:02d}_part_{i:02d}_processed_prompt3_deepseekchat_psm_i.xlsx"

        print(f"Lendo parte {i:02d}...")

        df1 = pd.read_excel(f1)
        df2 = pd.read_excel(f2)
        df3 = pd.read_excel(f3)

        # Verificações básicas de segurança
        required_cols_df2 = ["time_between_requests_p2", "response2"]
        required_cols_df3 = ["time_between_requests_p3", "response3"]

        for col in required_cols_df2:
            if col not in df2.columns:
                print(f"ERRO: A coluna '{col}' não foi encontrada em {f2.name}")
                sys.exit(1)

        for col in required_cols_df3:
            if col not in df3.columns:
                print(f"ERRO: A coluna '{col}' não foi encontrada em {f3.name}")
                sys.exit(1)

        if not (len(df1) == len(df2) == len(df3)):
            print(f"ERRO: As quantidades de linhas não coincidem na parte {i:02d}.")
            print(f"{f1.name}: {len(df1)} linhas")
            print(f"{f2.name}: {len(df2)} linhas")
            print(f"{f3.name}: {len(df3)} linhas")
            sys.exit(1)

        # Pegando apenas as colunas necessárias
        df2_cols = df2[["time_between_requests_p2", "response2"]]
        df3_cols = df3[["time_between_requests_p3", "response3"]]

        # Dataset base (preserva todas as colunas do prompt1)
        df_joined = pd.concat([df1, df2_cols, df3_cols], axis=1)

        final_datasets.append(df_joined)

    return pd.concat(final_datasets, ignore_index=True)


def main():

    print("Verificando arquivos...")
    check_files()

    print("Processando datasets...")
    final_df = process_parts()

    output_file = OUTPUT_JOIN / "dataset_final_joined_deepseekchat_psm_i.xlsx"

    print("Salvando dataset final...")
    final_df.to_excel(output_file, index=False)

    print("Processo concluído!")
    print(f"Arquivo salvo em: {output_file}")


if __name__ == "__main__":
    main()