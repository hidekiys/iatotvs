"""
Gera um CSV de dados rotulados a partir do CSV mockado de reuniões.
Usa as heurísticas de palavras-chave como rótulo inicial — você deve
revisar e corrigir os rótulos antes de treinar o modelo.

Saída: data/rotulados/dados_rotulados.csv  (texto, label, id_meeting, revisar)
       A coluna 'revisar=1' marca os trechos com baixa confiança para revisão manual.

Execução:
    python treino/gerar_rotulos.py --csv caminho/do/arquivo.csv
"""

import argparse
import re
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.model.classificador import ClassificadorReuniao

LOCUTOR_RE = re.compile(r"^\[([^\]]+)\]:\s*(.+)$")
OUTPUT = "data/rotulados/dados_rotulados.csv"


def parsear_transcricao(raw: str, id_meeting: str):
    if not raw or pd.isna(raw):
        return []
    linhas = str(raw).replace("\\n", "\n").split("\n")
    locutor_atual, texto_atual, ordem = None, [], 0
    turnos = []

    for linha in linhas:
        m = LOCUTOR_RE.match(linha.strip())
        if m:
            if locutor_atual and texto_atual:
                turnos.append({
                    "id_meeting": id_meeting,
                    "ordem": ordem,
                    "locutor": locutor_atual,
                    "texto": " ".join(texto_atual).strip(),
                })
                ordem += 1
            locutor_atual = m.group(1).strip()
            texto_atual = [m.group(2)]
        elif locutor_atual:
            texto_atual.append(linha.strip())

    if locutor_atual and texto_atual:
        turnos.append({
            "id_meeting": id_meeting,
            "ordem": ordem,
            "locutor": locutor_atual,
            "texto": " ".join(texto_atual).strip(),
        })
    return turnos


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Caminho do CSV de reuniões")
    args = parser.parse_args()

    df = pd.read_csv(args.csv)
    clf = ClassificadorReuniao()

    todos_turnos = []
    for _, row in df.iterrows():
        turnos = parsear_transcricao(row.get("ANON_TRANSCRICAO"), str(row.get("ID_MEETING", "")))
        for t in turnos:
            label, score = clf.classificar_turno(t["texto"])
            t["label"] = label
            t["score_heuristica"] = score
            t["revisar"] = 1 if score < 0.7 else 0
        todos_turnos.extend(turnos)

    resultado = pd.DataFrame(todos_turnos)

    # Balanceia: limita NEUTRO ao dobro da maior classe minoritária
    contagens = resultado[resultado["label"] != "NEUTRO"]["label"].value_counts()
    if len(contagens) > 0:
        max_minoritaria = contagens.max()
        limite_neutro = max_minoritaria * 2
        neutros = resultado[resultado["label"] == "NEUTRO"].sample(
            n=min(limite_neutro, len(resultado[resultado["label"] == "NEUTRO"])),
            random_state=42
        )
        nao_neutros = resultado[resultado["label"] != "NEUTRO"]
        resultado = pd.concat([neutros, nao_neutros]).sample(frac=1, random_state=42).reset_index(drop=True)

    os.makedirs("data/rotulados", exist_ok=True)
    resultado.to_csv(OUTPUT, index=False, encoding="utf-8")

    print(f"Gerados {len(resultado)} trechos em {OUTPUT}")
    print(resultado["label"].value_counts())
    print(f"\nTrechos para revisão manual: {resultado['revisar'].sum()}")


if __name__ == "__main__":
    main()
