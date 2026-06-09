"""
Rotulador automático avançado para transcrições reais.

Estratégias combinadas:
  1. Padrões regex por categoria (alta precisão)
  2. Keywords expandidas com variações coloquiais
  3. Contexto da reunião (NPS, segmento)
  4. Janela de contexto entre turnos
  5. Balanceamento automático das classes

Saída: data/rotulados/reais_rotulados_auto.csv
       pronto para ser usado no treino combinado.

Execução:
    py -3.11 treino/rotular_automatico.py --json "caminho/ANON_transcricao.json"
"""

import argparse
import json
import re
import os
import sys
import pandas as pd
import unicodedata

# ── Padrões por categoria ─────────────────────────────────────────────────────

PADROES = {

    "GATILHO_COMPRA": [
        # Perguntas de preço / custo
        r"quanto (custa|fica|seria|vale|cobram|é)",
        r"qual (o|é o) (preço|valor|custo|investimento|mensalidade)",
        r"(tem|qual) (o )?pacote",
        r"(como|quando) (a gente |eu )?(contrata|fecha|assina|começa)",
        r"(pode|consegue|tem como) (enviar|mandar) (uma )?(proposta|cotação|orçamento)",
        r"(quer|quero|queremos|gostaríamos) (ver|conhecer|testar|contratar|assinar)",
        r"(vamos|podemos) (fechar|avançar|seguir|marcar|agendar)",
        r"(trial|teste gratuito|demo|demonstração|poc|piloto)",
        r"(retorno|roi|payback|economia|redução de custo)",
        r"(prazo|tempo) de (implementação|implantação|entrega|contrato)",
        r"(próximos? passos?|next steps?)",
        r"quando (vocês|a gente) (pode|consegue|começa)",
        r"isso (resolve|atende|funciona|serve) (para |pra )?",
        r"(60|30|90) dias",
        r"(interesse|interessei|interessados?|topamos?|topei)",
        r"(apresenta|apresentar|mostrar|ver) (para|pro|pra) (meu|nosso|o)",
    ],

    "INSATISFACAO": [
        # Reclamações diretas
        r"(muito )?(lento|devagar|demora|demorado|travando|trava)",
        r"(não |nao )(funciona|funcionar|integra|atende|resolve|consegue)",
        r"(péssimo|ruim|horrível|terrível|problema|problemas|falha|falhas|bug|bugs)",
        r"(perde[mo]s?|perdendo) (muito )?(tempo|dinheiro|produtividade)",
        r"(retrabalho|trabalho manual|processo manual|manual demais)",
        r"(caro demais|muito caro|sai caro|não compensa|inviável)",
        r"(insatisfeito|frustrado|decepcionado|chateado)",
        r"(não (temos|tem) (controle|visibilidade|integração))",
        r"(difícil|complicado|complexo|trabalhoso) demais",
        r"(suporte|atendimento) (ruim|demora|não responde|péssimo)",
        r"(já tentei|já tentamos|tentei antes) (e )?não (funcionou|deu certo|resolveu)",
        r"(sistema|ferramenta|solução) (atual|que uso|que temos) (é |não |deixa )",
        r"planilha (não |já )(aguenta|funciona|resolve|dá conta)",
        r"(erro|erros|incorreto|inconsistente|divergência)",
        r"não (consigo|conseguimos) (enxergar|ver|acompanhar|controlar)",
        r"(gargalo|gargalos|travamento|bloqueio)",
    ],

    "OPORTUNIDADE": [
        # Expressão de necessidade / desafio
        r"(nosso|meu|principal) (desafio|problema|dor|dificuldade|gargalo)",
        r"(precisamos?|preciso|necessitamos?) (de |ter |de ter )?(uma |um )?",
        r"(falta|nos falta|falta pra gente) (uma |um )?(solução|sistema|ferramenta|controle|visibilidade)",
        r"(queremos?|gostaríamos?) (de )?(automatizar|integrar|centralizar|melhorar|otimizar)",
        r"(não temos|não tem|ainda não temos?) (um |uma )?(sistema|solução|controle|processo)",
        r"(fazemos?|faço) (tudo |isso )?(na|em|por) (mão|planilha|excel|papel|whatsapp)",
        r"(oportunidade|oportunidades) (de |para )?",
        r"(expandir|escalar|crescer|abrir) (o negócio|as operações|para outros|novas)",
        r"(controle de|gestão de|visibilidade de|acompanhamento de) (estoque|inventário|vendas|pedidos|frota|equipe|funcionários)",
        r"(processo|processos) (muito )?(manual|manuais|descentralizado|fragmentado|desorganizado)",
        r"(integrar|conectar|unificar) (os |nossas? )?(sistemas?|lojas?|filiais?|unidades?|dados?)",
        r"(reduzir|diminuir|cortar) (custo|custos|gasto|gastos|despesa|despesas)",
        r"(ganhar|ter mais|melhorar) (tempo|produtividade|eficiência|agilidade)",
        r"(n[oó]s |a gente )?(tem|temos|opera|operamos|atua|atuamos) (em|com|no|na)",
        r"(15|20|30|50|100) (lojas?|unidades?|filiais?|funcionários?|colaboradores?)",
    ],
}

# Keywords simples como complemento
KEYWORDS = {
    "GATILHO_COMPRA": [
        "proposta", "orçamento", "contrato", "assinar", "fechar negócio",
        "investimento", "mensalidade", "licença", "implementar", "implantar",
        "topamos", "topei", "vamos em frente", "seguimos", "avançar",
    ],
    "INSATISFACAO": [
        "não funciona", "muito lento", "perde tempo", "retrabalho",
        "manual demais", "complicado", "difícil", "não integra", "não resolve",
        "falha", "bug", "erro", "problema grave", "insatisfeito",
    ],
    "OPORTUNIDADE": [
        "nosso desafio", "nosso problema", "falta controle", "não temos sistema",
        "fazemos na mão", "planilha", "precisamos automatizar", "precisamos integrar",
        "queremos melhorar", "queremos otimizar", "oportunidade de melhoria",
        "gargalo", "processo manual", "descentralizado",
    ],
}


def normalizar(texto: str) -> str:
    """Remove acentos e lowercases para matching mais robusto."""
    nfkd = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in nfkd if not unicodedata.combining(c))
    return sem_acento.lower()


def classificar_avancado(texto: str, nps: int = None, turnos_vizinhos: list = None) -> tuple:
    """
    Retorna (label, score, razao).
    score: 0.0-1.0
    razao: qual padrão foi ativado
    """
    texto_norm = normalizar(texto)
    scores = {"GATILHO_COMPRA": 0.0, "INSATISFACAO": 0.0, "OPORTUNIDADE": 0.0}
    razoes = {}

    # 1. Padrões regex (peso alto)
    for cat, padroes in PADROES.items():
        for p in padroes:
            if re.search(normalizar(p), texto_norm):
                scores[cat] += 2.0
                razoes[cat] = p[:40]

    # 2. Keywords simples (peso médio)
    for cat, kws in KEYWORDS.items():
        for kw in kws:
            if normalizar(kw) in texto_norm:
                scores[cat] += 1.0
                if cat not in razoes:
                    razoes[cat] = kw

    # 3. Sinal de NPS (contexto da reunião)
    if nps is not None:
        if nps <= 4:
            scores["INSATISFACAO"] += 0.5
        elif nps >= 9:
            scores["GATILHO_COMPRA"] += 0.3

    # 4. Contexto dos turnos vizinhos
    if turnos_vizinhos:
        for vizinho in turnos_vizinhos:
            v_norm = normalizar(vizinho)
            if any(re.search(normalizar(p), v_norm) for p in PADROES["GATILHO_COMPRA"][:5]):
                scores["GATILHO_COMPRA"] += 0.3
            if any(re.search(normalizar(p), v_norm) for p in PADROES["INSATISFACAO"][:5]):
                scores["INSATISFACAO"] += 0.3

    melhor = max(scores, key=lambda k: scores[k])
    total  = sum(scores.values())

    if total == 0:
        return "NEUTRO", 0.95, "sem_padrao"

    score_norm = min(scores[melhor] / (total + 1e-9), 0.99)
    return melhor, round(score_norm, 4), razoes.get(melhor, "keyword")


# ── Parser de transcrição ─────────────────────────────────────────────────────

LOCUTOR_RE = re.compile(r"^\[([^\]]+)\]:\s*(.+)$")
MIN_CHARS  = 15


def parsear_transcricao(raw: str, id_meeting: str, nps: int = None) -> list:
    if not raw or (isinstance(raw, float)):
        return []

    linhas = str(raw).replace("\\n", "\n").split("\n")
    locutor_atual, texto_atual, ordem = None, [], 0
    turnos_brutos = []

    for linha in linhas:
        m = LOCUTOR_RE.match(linha.strip())
        if m:
            if locutor_atual and texto_atual:
                texto = " ".join(texto_atual).strip()
                if len(texto) >= MIN_CHARS:
                    turnos_brutos.append({
                        "id_meeting": id_meeting,
                        "ordem": ordem,
                        "locutor": locutor_atual,
                        "texto": texto,
                        "nps": nps,
                    })
                ordem += 1
            locutor_atual = m.group(1).strip()
            texto_atual = [m.group(2)]
        elif locutor_atual:
            texto_atual.append(linha.strip())

    if locutor_atual and texto_atual:
        texto = " ".join(texto_atual).strip()
        if len(texto) >= MIN_CHARS:
            turnos_brutos.append({
                "id_meeting": id_meeting,
                "ordem": ordem,
                "locutor": locutor_atual,
                "texto": texto,
                "nps": nps,
            })

    # Classifica com janela de contexto ±2 turnos
    textos = [t["texto"] for t in turnos_brutos]
    for i, turno in enumerate(turnos_brutos):
        vizinhos = textos[max(0, i-2):i] + textos[i+1:i+3]
        label, score, razao = classificar_avancado(turno["texto"], nps=nps, turnos_vizinhos=vizinhos)
        turno["label"]          = label
        turno["score"]          = score
        turno["razao"]          = razao

    return turnos_brutos


# ── Carregador de JSON ────────────────────────────────────────────────────────

def carregar_json(path: str) -> list:
    dados = []
    with open(path, encoding="utf-8", errors="replace") as f:
        conteudo = f.read().strip()
    try:
        parsed = json.loads(conteudo)
        return parsed if isinstance(parsed, list) else [parsed]
    except json.JSONDecodeError:
        pass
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
    decoder = json.JSONDecoder()
    pos = 0
    while pos < len(conteudo):
        resto = conteudo[pos:].lstrip()
        if not resto:
            break
        offset = len(conteudo) - len(conteudo[pos:]) + (len(conteudo[pos:]) - len(resto))
        try:
            obj, end = decoder.raw_decode(resto)
            dados.append(obj)
            pos = offset + end
        except json.JSONDecodeError:
            break
    return dados


# ── Main ──────────────────────────────────────────────────────────────────────

OUTPUT = "data/rotulados/reais_rotulados_auto.csv"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", required=True)
    parser.add_argument("--max", type=int, default=None)
    args = parser.parse_args()

    print("Carregando JSON...")
    dados = carregar_json(args.json)
    if args.max:
        dados = dados[:args.max]
    print(f"{len(dados)} reunioes carregadas.")

    todos = []
    for i, reuniao in enumerate(dados):
        id_meeting = str(reuniao.get("ID_MEETING", f"R{i}"))
        raw        = reuniao.get("ANON_TRANSCRICAO", "")
        nps        = reuniao.get("NOTA_NPS")
        try:
            nps = int(nps) if nps is not None else None
        except (ValueError, TypeError):
            nps = None

        turnos = parsear_transcricao(raw, id_meeting, nps=nps)
        todos.extend(turnos)

        if (i + 1) % 50 == 0:
            print(f"  {i+1}/{len(dados)} reunioes processadas...")

    df = pd.DataFrame(todos)
    print(f"\nTotal de trechos extraidos: {len(df)}")
    print("\nDistribuicao ANTES do balanceamento:")
    print(df["label"].value_counts().to_string())

    # ── Balanceamento ──────────────────────────────────────────────────────────
    nao_neutros = df[df["label"] != "NEUTRO"]
    neutros     = df[df["label"] == "NEUTRO"]

    if len(nao_neutros) > 0:
        # Neutro: no máximo 2x a maior classe não-neutra
        max_nao_neutro = nao_neutros["label"].value_counts().max()
        n_neutro = min(len(neutros), max_nao_neutro * 2)
        neutros_bal = neutros.sample(n=n_neutro, random_state=42)

        # Oversampling das classes menores para equilibrar entre si
        frames = [neutros_bal]
        for cat in ["GATILHO_COMPRA", "INSATISFACAO", "OPORTUNIDADE"]:
            sub = nao_neutros[nao_neutros["label"] == cat]
            if len(sub) == 0:
                continue
            if len(sub) < max_nao_neutro:
                # Oversample com repetição
                sub = sub.sample(n=max_nao_neutro, replace=True, random_state=42)
            frames.append(sub)

        df_bal = pd.concat(frames).sample(frac=1, random_state=42).reset_index(drop=True)
    else:
        df_bal = df

    print("\nDistribuicao APOS balanceamento:")
    print(df_bal["label"].value_counts().to_string())

    os.makedirs("data/rotulados", exist_ok=True)
    df_bal[["id_meeting", "ordem", "locutor", "texto", "label", "score", "razao"]].to_csv(
        OUTPUT, index=False, encoding="utf-8-sig"
    )
    print(f"\nArquivo salvo: {OUTPUT} ({len(df_bal)} exemplos)")
    print("Agora rode: py -3.11 treino/treinar_combinado.py")


if __name__ == "__main__":
    main()
