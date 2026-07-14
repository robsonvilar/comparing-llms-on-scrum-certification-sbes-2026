import shutil
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent.parent.parent  # Project root

# ================================
# DIRETÓRIOS
# ================================
OUTPUT_PROMPT_1 = BASE_DIR / "03_output" / "01_output_prompt_1"
OUTPUT_PROMPT_2 = BASE_DIR / "03_output" / "02_output_prompt_2"
OUTPUT_PROMPT_3 = BASE_DIR / "03_output" / "03_output_prompt_3"
OUTPUT_JOIN = BASE_DIR / "03_output" / "04_join_outputs_1_2_3"
OUTPUT_FINAL_RESULT = BASE_DIR / "03_output" / "05_final_results"
OUTPUT_WORK_FINISHED = BASE_DIR / "03_output" / "06_work_finished"


def move_contents(src: Path, dst: Path):
    """Move todo o conteúdo de uma pasta para outra sem mover a pasta em si."""
    if not src.exists():
        return

    dst.mkdir(parents=True, exist_ok=True)

    for item in src.iterdir():
        shutil.move(str(item), str(dst / item.name))


def main():

    # ================================
    # CRIA PASTA COM DATA
    # ================================
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    work_folder = OUTPUT_WORK_FINISHED / f"deepseek_chat_3_2_-{timestamp}"
    work_folder.mkdir(parents=True, exist_ok=True)

    # ================================
    # DESTINOS
    # ================================
    prompt1_dst = work_folder / "prompt1"
    prompt2_dst = work_folder / "prompt2"
    prompt3_dst = work_folder / "prompt3"

    join_dst = work_folder / "04_join_outputs_1_2_3"
    final_dst = work_folder / "05_final_results"

    # ================================
    # MOVENDO CONTEÚDOS
    # ================================
    move_contents(OUTPUT_PROMPT_1, prompt1_dst)
    move_contents(OUTPUT_PROMPT_2, prompt2_dst)
    move_contents(OUTPUT_PROMPT_3, prompt3_dst)

    # mover apenas o conteúdo
    move_contents(OUTPUT_JOIN, join_dst)
    move_contents(OUTPUT_FINAL_RESULT, final_dst)

    print(f"Arquivos movidos para: {work_folder}")


if __name__ == "__main__":
    main()