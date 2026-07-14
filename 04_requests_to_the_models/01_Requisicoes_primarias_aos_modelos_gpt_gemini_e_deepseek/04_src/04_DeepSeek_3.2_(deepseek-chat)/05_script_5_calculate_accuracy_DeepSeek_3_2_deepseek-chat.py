import pandas as pd
import json
import re
from pathlib import Path

# ================================
# DIRETÓRIO BASE
# ================================
BASE_DIR = Path(__file__).parent.parent.parent

# ================================
# DIRETÓRIOS
# ================================
OUTPUT_JOIN = BASE_DIR / "03_output" / "04_join_outputs_1_2_3"
OUTPUT_FINAL_RESULT = BASE_DIR / "03_output" / "05_final_results"

INPUT_FILE = OUTPUT_JOIN / "dataset_final_joined_deepseekchat_psm_i.xlsx"
OUTPUT_FILE = OUTPUT_FINAL_RESULT / "final_result_deepseekchat_psm_i_certification.xlsx"

# Regex para validar respostas tipo "1" ou "1,2,3"
valid_pattern = re.compile(r'^\d+(,\d+)*$')


# ================================
# FUNÇÃO DE CÁLCULO DE ACURÁCIA
# ================================
def calculate_accuracy(row, prompt_index):

    response = row.get(f"response{prompt_index}", "")
    correct_answer = row.get("correct_answers", "")

    if not response:
        return "Error"

    try:
        resp_json = json.loads(response)

        predicted = (
            resp_json.get("CorrectOption")
            or resp_json.get("CorrectOptions")
        )

        if predicted is None:
            return "Error"

    except (json.JSONDecodeError, TypeError):
        return "Error"

    # Normaliza predicted para string
    if isinstance(predicted, list):
        predicted_str = ",".join(str(x) for x in predicted)
    else:
        predicted_str = str(predicted).strip()

    # Valida formato
    if not valid_pattern.match(predicted_str):
        return "Error"

    predicted_list = [x.strip() for x in predicted_str.split(",")]

    # Trata respostas corretas
    if isinstance(correct_answer, str):
        correct_list = [x.strip() for x in correct_answer.split(",")]
    else:
        correct_list = [str(correct_answer).strip()]

    if len(correct_list) == 0:
        return "Error"

    correct_count = sum(1 for ans in predicted_list if ans in correct_list)

    return int(correct_count / len(correct_list) * 100)


# ================================
# PROCESSAMENTO PRINCIPAL
# ================================
def main():

    print("Loading dataset...")

    df = pd.read_excel(INPUT_FILE)
    df = df.fillna("")

    print("Calculating accuracy for prompt 1, 2, 3...")

    df["accuracy1"] = df.apply(lambda row: calculate_accuracy(row, "1"), axis=1)
    df["accuracy2"] = df.apply(lambda row: calculate_accuracy(row, "2"), axis=1)
    df["accuracy3"] = df.apply(lambda row: calculate_accuracy(row, "3"), axis=1)

    print("Saving final file...")

    OUTPUT_FINAL_RESULT.mkdir(parents=True, exist_ok=True)

    df.to_excel(OUTPUT_FILE, index=False)

    print(f"Arquivo salvo em: {OUTPUT_FILE}")


# ================================
# RUN
# ================================
if __name__ == "__main__":
    main()