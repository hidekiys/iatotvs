"""
Extrai trechos do JSON real anonimizado e prepara para rotulação manual.

O script gera dois arquivos:
  1. data/rotulados/reais_para_rotular.csv  — para você abrir no Excel e rotular
  2. data/rotulados/reais_preview.html      — visualização fácil para rotular no navegador

Colunas do CSV gerado:
  id_meeting | ordem | locutor | texto | label | observacao

Como usar:
  1. python treino/preparar_dados_reais.py --json "caminho/ANON_transcricao.json"
  2. Abra reais_para_rotular.csv no Excel
  3. Preencha a coluna 'label' com: NEUTRO | GATILHO_COMPRA | INSATISFACAO | OPORTUNIDADE
  4. Salve e rode: python treino/treinar.py
     (o script de treino aceita tanto o CSV mockado quanto o real)

Execução:
    py -3.11 treino/preparar_dados_reais.py --json "C:/caminho/ANON_transcricao.json"
"""

import argparse
import json
import re
import os
import sys
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.model.classificador import ClassificadorReuniao

OUTPUT_CSV  = "data/rotulados/reais_para_rotular.csv"
OUTPUT_HTML = "data/rotulados/reais_preview.html"
LOCUTOR_RE  = re.compile(r"^\[([^\]]+)\]:\s*(.+)$")

# Trechos muito curtos não valem a pena rotular
MIN_CHARS = 20
# Quantas reuniões processar (None = todas)
MAX_REUNIOES = None


def parsear_transcricao(raw: str, id_meeting: str) -> list:
    if not raw or (isinstance(raw, float)):
        return []
    linhas = str(raw).replace("\\n", "\n").split("\n")
    locutor_atual, texto_atual, ordem = None, [], 0
    turnos = []

    for linha in linhas:
        m = LOCUTOR_RE.match(linha.strip())
        if m:
            if locutor_atual and texto_atual:
                texto = " ".join(texto_atual).strip()
                if len(texto) >= MIN_CHARS:
                    turnos.append({
                        "id_meeting": id_meeting,
                        "ordem": ordem,
                        "locutor": locutor_atual,
                        "texto": texto,
                    })
                ordem += 1
            locutor_atual = m.group(1).strip()
            texto_atual = [m.group(2)]
        elif locutor_atual:
            texto_atual.append(linha.strip())

    if locutor_atual and texto_atual:
        texto = " ".join(texto_atual).strip()
        if len(texto) >= MIN_CHARS:
            turnos.append({
                "id_meeting": id_meeting,
                "ordem": ordem,
                "locutor": locutor_atual,
                "texto": texto,
            })
    return turnos


def carregar_json(path: str) -> list:
    dados = []
    with open(path, encoding="utf-8", errors="replace") as f:
        conteudo = f.read().strip()

    # Tenta como JSON normal (array ou objeto)
    try:
        parsed = json.loads(conteudo)
        if isinstance(parsed, list):
            return parsed
        return [parsed]
    except json.JSONDecodeError:
        pass

    # Tenta como JSONL (uma linha por objeto)
    for linha in conteudo.splitlines():
        linha = linha.strip()
        if not linha:
            continue
        try:
            dados.append(json.loads(linha))
        except json.JSONDecodeError:
            continue

    if dados:
        return dados

    # Tenta extrair múltiplos JSONs concatenados
    decoder = json.JSONDecoder()
    pos = 0
    while pos < len(conteudo):
        conteudo_restante = conteudo[pos:].lstrip()
        if not conteudo_restante:
            break
        pos_offset = len(conteudo) - len(conteudo[pos:]) + (len(conteudo[pos:]) - len(conteudo_restante))
        try:
            obj, end = decoder.raw_decode(conteudo_restante)
            dados.append(obj)
            pos = pos_offset + end
        except json.JSONDecodeError:
            break

    return dados


def gerar_js_linhas(df: pd.DataFrame) -> str:
    linhas = []
    for _, r in df.iterrows():
        mid   = str(r["id_meeting"]).replace('"', '')
        ordem = str(r["ordem"])
        loc   = str(r["locutor"]).replace('"', '').replace("'", '')
        txt   = str(r["texto"])[:100].replace('"', ' ').replace("'", ' ').replace('\n', ' ')
        sug   = str(r.get("sugestao_label", "NEUTRO"))
        linhas.append(f'linhas.push(["{mid}","{ordem}","{loc}","{txt}",(rotulos["{mid}_{ordem}"]||"{sug}")]);')
    return "\n  ".join(linhas)


def gerar_html(df: pd.DataFrame, path: str):
    """Gera página HTML interativa para facilitar a rotulação."""
    labels = ["NEUTRO", "GATILHO_COMPRA", "INSATISFACAO", "OPORTUNIDADE"]
    cores = {
        "NEUTRO":         "#f3f4f6",
        "GATILHO_COMPRA": "#d1fae5",
        "INSATISFACAO":   "#fee2e2",
        "OPORTUNIDADE":   "#dbeafe",
    }

    linhas_html = []
    for meeting_id, grupo in df.groupby("id_meeting"):
        linhas_html.append(f'<div class="meeting"><h3>Reuniao {meeting_id}</h3>')
        for _, row in grupo.iterrows():
            idx = f"{row['id_meeting']}_{row['ordem']}"
            sugestao = row.get("sugestao_label", "NEUTRO")
            cor = cores.get(sugestao, "#f3f4f6")
            botoes = ""
            for l in labels:
                active = "active" if sugestao == l else ""
                botoes += f'<button onclick="rotular(\'{idx}\',\'{l}\')" class="btn-label {active}">{l}</button>'
            linhas_html.append(f'''
            <div class="turno" id="t{idx}" style="background:{cor}">
              <span class="locutor">{row["locutor"]}</span>
              <p class="texto">{row["texto"]}</p>
              <div class="labels">{botoes}</div>
            </div>''')
        linhas_html.append('</div>')

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Rotulacao de Transcricoes</title>
<style>
  body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #f9fafb; }}
  h2 {{ color: #1e40af; }}
  .meeting {{ background: white; border-radius: 12px; padding: 16px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }}
  h3 {{ color: #374151; font-size: 14px; margin: 0 0 12px; }}
  .turno {{ padding: 10px 12px; border-radius: 8px; margin-bottom: 8px; transition: background 0.2s; }}
  .locutor {{ font-size: 11px; font-weight: bold; color: #6b7280; }}
  .texto {{ margin: 4px 0 8px; color: #111827; font-size: 14px; line-height: 1.5; }}
  .labels {{ display: flex; gap: 6px; flex-wrap: wrap; }}
  .btn-label {{ padding: 3px 10px; border-radius: 999px; border: 1px solid #d1d5db; background: white;
               cursor: pointer; font-size: 11px; font-weight: 500; transition: all 0.15s; }}
  .btn-label:hover {{ border-color: #3b82f6; color: #3b82f6; }}
  .btn-label.active {{ background: #1d4ed8; color: white; border-color: #1d4ed8; }}
  #status {{ position: fixed; bottom: 20px; right: 20px; background: #1d4ed8; color: white;
             padding: 10px 16px; border-radius: 12px; font-size: 13px; display: none; }}
  #exportar {{ position: fixed; bottom: 20px; left: 20px; background: #059669; color: white;
               padding: 10px 20px; border-radius: 12px; font-size: 14px; font-weight: bold;
               border: none; cursor: pointer; }}
</style>
</head>
<body>
<h2>Rotulacao de Transcricoes Reais</h2>
<p style="color:#6b7280;font-size:13px">Clique no label correto para cada trecho. Depois clique em <strong>Exportar CSV</strong>.</p>
{''.join(linhas_html)}
<div id="status">Salvo!</div>
<button id="exportar" onclick="exportarCSV()">Exportar CSV</button>
<script>
const rotulos = {{}};
// Inicializa com sugestoes
{"".join(f'rotulos["{r["id_meeting"]}_{r["ordem"]}"] = "{r.get("sugestao_label", "NEUTRO")}";' for _, r in df.iterrows())}

const cores = {{
  NEUTRO: "#f3f4f6", GATILHO_COMPRA: "#d1fae5",
  INSATISFACAO: "#fee2e2", OPORTUNIDADE: "#dbeafe"
}};

function rotular(idx, label) {{
  rotulos[idx] = label;
  const div = document.getElementById("t" + idx);
  div.style.background = cores[label] || "#f3f4f6";
  div.querySelectorAll(".btn-label").forEach(b => b.classList.toggle("active", b.textContent === label));
  const s = document.getElementById("status");
  s.style.display = "block";
  setTimeout(() => s.style.display = "none", 1000);
}}

function exportarCSV() {{
  const linhas = [["id_meeting","ordem","locutor","texto","label"]];
  {gerar_js_linhas(df)}
  const csv = linhas.map(r => r.map(c => `"${{c}}"`).join(",")).join("\\n");
  const blob = new Blob([csv], {{type:"text/csv;charset=utf-8"}});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "reais_rotulados.csv";
  a.click();
}}
</script>
</body>
</html>"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", required=True, help="Caminho do JSON real anonimizado")
    parser.add_argument("--max", type=int, default=None, help="Maximo de reunioes a processar")
    args = parser.parse_args()

    print("Carregando JSON...")
    dados = carregar_json(args.json)
    if args.max:
        dados = dados[:args.max]

    print(f"{len(dados)} reunioes encontradas. Extraindo turnos...")

    clf = ClassificadorReuniao()
    todos = []

    for i, reuniao in enumerate(dados):
        id_meeting = str(reuniao.get("ID_MEETING", f"R{i}"))
        raw = reuniao.get("ANON_TRANSCRICAO", "")
        turnos = parsear_transcricao(raw, id_meeting)

        for t in turnos:
            sugestao, score = clf.classificar_turno(t["texto"])
            t["sugestao_label"] = sugestao
            t["score_sugestao"] = round(score, 4)
            t["label"] = sugestao   # pre-preenchido, voce corrige
            t["observacao"] = ""
        todos.extend(turnos)

        if (i + 1) % 50 == 0:
            print(f"  {i+1}/{len(dados)} reunioes processadas...")

    df = pd.DataFrame(todos)
    os.makedirs("data/rotulados", exist_ok=True)

    # Salva CSV
    df[["id_meeting","ordem","locutor","texto","label","score_sugestao","observacao"]].to_csv(
        OUTPUT_CSV, index=False, encoding="utf-8-sig"  # utf-8-sig abre certo no Excel
    )

    # Salva HTML interativo
    gerar_html(df, OUTPUT_HTML)

    print(f"\nPronto!")
    print(f"  CSV para rotular: {OUTPUT_CSV} ({len(df)} trechos)")
    print(f"  Preview HTML:     {OUTPUT_HTML}")
    print(f"\nDistribuicao das sugestoes automaticas:")
    print(df["sugestao_label"].value_counts().to_string())
    print(f"\nAbra o HTML no navegador para rotular de forma visual,")
    print(f"ou edite diretamente o CSV no Excel (coluna 'label').")
    print(f"Depois rode: py -3.11 treino/treinar_combinado.py")


if __name__ == "__main__":
    main()
