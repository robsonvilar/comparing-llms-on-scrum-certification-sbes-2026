from openai import OpenAI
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

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com"
)


# ================================
# DIRETÓRIOS
# ================================
QUESTIONS_CERTIFICATION_DIR = BASE_DIR / "01_questions_data_base"
PROMPTS_DIR = BASE_DIR / "02_prompts"
OUTPUT_PROMPT_2 = BASE_DIR / "03_output" / "02_output_prompt_2"


# ================================
# FUNÇÕES
# ================================
def get_template(question: str, alternatives: list[str], type: str, template: str):

    alternatives_text = "\n".join(
        f"Option {i+1}) {alt.strip()};"
        for i, alt in enumerate(alternatives)
        if isinstance(alt, str) and alt.strip() != ""
    )

    question_text = f"""
Question ({type}): {question}
Options:
{alternatives_text}
    """

    return template + question_text


def send_to_deepseek(prompt: str):

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "user", "content": prompt}
        ],
        stream=False
    )

    return response.choices[0].message.content


def get_options(row):

    options = []

    for i in range(1, 16):
        col = f"answer_option_{i}"

        if col in row and str(row[col]).strip() != "":
            options.append(row[col])

    return options


# ================================
# MAIN
# ================================
if __name__ == "__main__":

    while True:

        try:
            parte = int(input("Digite o número do dataset (1 a 10): "))
            parte_formatada = f"{parte:02d}"

            # ================================
            # VERIFICA SE DATASET ATUAL JÁ FOI PROCESSADO
            # ================================
            nome_arquivo_atual = (
                f"{parte_formatada}_part_{parte_formatada}"
                f"_processed_prompt2_deepseekchat_psm_i.xlsx"
            )

            caminho_arquivo_atual = OUTPUT_PROMPT_2 / nome_arquivo_atual

            if caminho_arquivo_atual.exists():
                print(
                    f"\n⚠️ O dataset {parte_formatada} já foi processado.\n"
                    f"Arquivo existente:\n{nome_arquivo_atual}\n"
                    f"Execução interrompida para evitar sobrescrita."
                )
                raise SystemExit

            # ================================
            # VERIFICA DATASET ANTERIOR
            # ================================
            if parte > 1:
                parte_anterior = parte - 1
                parte_anterior_formatada = f"{parte_anterior:02d}"

                nome_arquivo_anterior = (
                    f"{parte_anterior_formatada}_part_{parte_anterior_formatada}"
                    f"_processed_prompt2_deepseekchat_psm_i.xlsx"
                )

                caminho_arquivo_anterior = OUTPUT_PROMPT_2 / nome_arquivo_anterior

                if not caminho_arquivo_anterior.exists():
                    print(
                        f"\n❌ O dataset {parte_formatada} só pode ser executado "
                        f"se o dataset {parte_anterior_formatada} já tiver sido processado.\n"
                        f"Arquivo esperado não encontrado:\n{nome_arquivo_anterior}"
                    )
                    raise SystemExit

            if 1 <= parte <= 10:
                break
            else:
                print("Digite um número entre 1 e 10.")

        except ValueError:
            print("Entrada inválida. Digite apenas números.")

    # ================================
    # LEITURA DO DATASET
    # ================================
    parte_formatada = f"{parte:02d}"
    nome_arquivo = f"{parte_formatada}_part_{parte_formatada}.xlsx"

    df = pd.read_excel(QUESTIONS_CERTIFICATION_DIR / nome_arquivo)
    df = df.fillna("")

    if "time_between_requests_p2" not in df.columns:
        df["time_between_requests_p2"] = 0.0

    start_row = 0
    end_row = len(df) - 1
    prompt_index = 2

    with open(PROMPTS_DIR / f"prompt{prompt_index}.txt", "r", encoding="utf-8") as file:
        template_content = file.read()

    try:
        start_time = time.time()
        previous_request_time = None

        for idx in range(start_row, end_row + 1):

            row_start_time = time.time()
            row = df.iloc[idx]

            question = row["question"]
            alternatives = get_options(row)

            template = get_template(
                question,
                alternatives,
                type=row["question_type"],
                template=template_content
            )

            try:
                request_time = time.time()

                if previous_request_time is not None:
                    time_diff = request_time - previous_request_time
                else:
                    time_diff = 0.0

                df.at[idx, "time_between_requests_p2"] = round(time_diff, 4)
                previous_request_time = request_time

                response = send_to_deepseek(template)

                col_name = f"response{prompt_index}"

                if col_name not in df.columns:
                    df[col_name] = ""

                df.at[idx, col_name] = response

                print(
                    f"Processed row {idx} in {time.time() - row_start_time:.2f} seconds "
                    f"| Time since last request: {time_diff:.2f}s"
                )

            except Exception as e:
                print(f"Error processing row {idx}: {e}")
                df.at[idx, f"response{prompt_index}"] = "Error"

            time.sleep(0.5)

        print(
            f"Processed {end_row - start_row + 1} rows in "
            f"{time.time() - start_time:.2f} seconds"
        )

    except Exception as e:
        print(f"Erro! {e}")

    finally:
        nome_saida = (
            f"{parte_formatada}_part_{parte_formatada}"
            f"_processed_prompt{prompt_index}_deepseekchat_psm_i.xlsx"
        )

        df.to_excel(
            OUTPUT_PROMPT_2 / nome_saida,
            index=False
        )

    print(f"Saved updated Excel file: {nome_saida}")