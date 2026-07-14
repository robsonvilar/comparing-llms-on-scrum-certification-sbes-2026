from google import genai
from pathlib import Path
import pandas as pd
import time


# ================================
# CONFIGURAÇÃO DA API KEY (ARQUIVO)
# ================================
BASE_DIR = Path(__file__).parent.parent.parent  # Project root
KEY_FILE = BASE_DIR / "api_key.txt"

with open(KEY_FILE, "r", encoding="utf-8") as f:
    API_KEY = f.read().strip()

# Cria o client Gemini
client = genai.Client(api_key=API_KEY)


# ================================
# DIRETÓRIOS
# ================================
QUESTIONS_CERTIFICATION_DIR = BASE_DIR / "01_questions_data_base"
PROMPTS_DIR = BASE_DIR / "02_prompts"
OUTPUT_PROMPT_1 = BASE_DIR / "03_output" / "01_output_prompt_1"


# ================================
# FUNÇÕES
# ================================
def get_template(question: str, alternatives: list[str], type: str, template: str):

    alternatives = "\n".join(
        f"Option {i+1}) {alt.strip()};"
        for i, alt in enumerate(alternatives)
        if isinstance(alt, str) and alt.strip() != ""
    )

    question = f"""
Question ({type}): {question}
Options:
{alternatives}
    """

    template = template + question

    return template


def send_to_gemini(prompt: str):

    response = client.models.generate_content(
        model="gemini-3-flash-preview",  # você pode trocar por outro modelo
        contents=prompt
    )

    return response.text


def get_options(row):
    options = []

    for i in range(1, 16):
        col = f'answer_option_{i}'

        if col in row and row[col] != '':
            options.append(row[col])

    return options

# ================================
# MAIN
# ================================

if __name__ == "__main__":

    # Informa dataset a ser lido entre 0 e 10.
    while True:
        try:
            parte = int(input("Digite o número do dataset (1 a 10): "))

            # ================================
            # VERIFICA SE DATASET ATUAL JÁ FOI PROCESSADO
            # ================================

            parte_formatada = f"{parte:02d}"

            nome_arquivo_atual = (
                f"{parte_formatada}_part_{parte_formatada}"
                f"_processed_prompt1_gemini_3_flash_psm_i.xlsx"
            )

            caminho_arquivo_atual = OUTPUT_PROMPT_1 / nome_arquivo_atual

            if caminho_arquivo_atual.exists():
                print(
                    f"\n⚠️ O dataset {parte_formatada} já foi processado.\n"
                    f"Arquivo existente:\n{nome_arquivo_atual}\n"
                    f"Execução interrompida para evitar sobrescrita."
                )
                exit()

            # ================================
            # VERIFICA SE DATASET ANTERIOR FOI PROCESSADO
            # ================================

            if parte > 1:
                parte_anterior = parte - 1
                parte_anterior_formatada = f"{parte_anterior:02d}"
                
                nome_arquivo_anterior = (
                    f"{parte_anterior_formatada}_part_{parte_anterior_formatada}"
                    f"_processed_prompt1_gemini_3_flash_psm_i.xlsx"
                )
                
                caminho_arquivo_anterior = OUTPUT_PROMPT_1 / nome_arquivo_anterior

                if not caminho_arquivo_anterior.exists():
                    print(
                        f"\n❌ O dataset {parte_formatada} só pode ser executado "
                        f"se o dataset {parte_anterior_formatada} já tiver sido processado.\n"
                        f"Arquivo esperado não encontrado:\n{nome_arquivo_anterior}"
                    )
                    exit()
            if 1 <= parte <= 10:
                break
            else:
                print("Digite um número entre 1 e 10.")
        except ValueError:
            print("Entrada inválida. Digite apenas números.")

    # Formata com dois dígitos (01, 02, ..., 10)
    parte_formatada = f"{parte:02d}"

    # Monta o nome do arquivo
    nome_arquivo = f"{parte_formatada}_part_{parte_formatada}.xlsx"

    # Lê o dataset selecionado
    df = pd.read_excel(QUESTIONS_CERTIFICATION_DIR / nome_arquivo)
    df = df.fillna('')

    # Cria coluna de tempo entre requisições se não existir
    if "time_between_requests_p1" not in df.columns:
        df["time_between_requests_p1"] = 0.0

    # Automatiza processo de definir a primeira e última linha do dataset
    start_row = 0
    end_row = len(df) - 1
    prompt_index = 1

    with open(PROMPTS_DIR / f"prompt{prompt_index}.txt", "r", encoding="utf-8") as file:
        template_content = file.read()

    try:
        start_time = time.time()
        previous_request_time = None  # Armazena o tempo da requisição anterior

        for idx in range(start_row, end_row + 1):

            row_start_time = time.time()
            row = df.iloc[idx]

            question = row['question']
            alternatives = get_options(row)

            template = get_template(
                question,
                alternatives,
                type=row["question_type"],
                template=template_content
            )

            try:
                request_time = time.time()  # Momento antes da requisição

                # Calcula tempo desde a última requisição
                if previous_request_time is not None:
                    time_diff = request_time - previous_request_time
                else:
                    time_diff = 0.0  # Primeira requisição

                # Salva no dataset
                df.at[idx, "time_between_requests_p1"] = round(time_diff, 4)

                # Atualiza tempo anterior
                previous_request_time = request_time

                response = send_to_gemini(template)

                # Cria a coluna de resposta automaticamente se não existir
                col_name = f'response{prompt_index}'
                if col_name not in df.columns:
                    df[col_name] = ''

                df.at[idx, col_name] = response

                print(f'Processed row {idx} in {time.time() - row_start_time:.2f} seconds '
                    f'| Time since last request: {time_diff:.2f}s')

            except Exception as e:
                print(f'Error processing row {idx}: {e}')
                df.at[idx, f'response{prompt_index}'] = 'Error'

            time.sleep(0.5)  # opcional (evitar rate limit)

        print(f'Processed {end_row - start_row + 1} rows in {time.time() - start_time:.2f} seconds')

    except Exception as e:
        print(f"Erro! {e}")

    finally:
        # Nome dinâmico baseado no dataset escolhido
        nome_saida = f"{parte_formatada}_part_{parte_formatada}_processed_prompt{prompt_index}_gemini_3_flash_psm_i.xlsx"

        df.to_excel(
            OUTPUT_PROMPT_1 / nome_saida,
            index=False
        )

    print(f'Saved updated Excel file: {nome_saida}')