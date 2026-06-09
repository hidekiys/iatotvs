"""
Classificador de padrões em transcrições de reuniões.

Pipeline:
  1. Carrega BERTimbau fine-tunado (se existir em models/bertimbau_finetuned/)
  2. Fallback: modelo base sem fine-tuning com features heurísticas
  3. Classifica cada turno em: GATILHO_COMPRA | INSATISFACAO | OPORTUNIDADE | NEUTRO
"""

import os
import re
import torch
import numpy as np
from typing import List, Tuple
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_DIR = os.path.join(os.path.dirname(__file__), "../../models/bertimbau_finetuned")
BASE_MODEL = "neuralmind/bert-base-portuguese-cased"
VERSAO = "1.0.0-heuristica"

LABELS = ["NEUTRO", "GATILHO_COMPRA", "INSATISFACAO", "OPORTUNIDADE"]

# Palavras-chave para fallback heurístico (usadas também para gerar dados de treino)
KEYWORDS = {
    "GATILHO_COMPRA": [
        "quanto custa", "qual o preço", "como contratar", "quero comprar",
        "vamos fechar", "pode enviar proposta", "interessei", "muda bastante",
        "isso resolve", "quando podemos começar", "trial", "demonstração",
        "fechar negócio", "assinar", "contratar", "proposta", "investimento",
        "retorno", "roi", "60 dias", "pacote", "plano", "mensalidade",
        "valor", "custo", "orçamento", "teste gratuito", "free", "licença"
    ],
    "INSATISFACAO": [
        "não funciona", "problema", "demora", "lento", "caro demais",
        "não atende", "decepcionado", "péssimo", "ruim", "não gostei",
        "manual", "perde muito tempo", "difícil", "complicado", "não integra",
        "perda", "retrabalho", "inconsistente", "falha", "erro", "bug",
        "insatisfeito", "frustrado", "não resolve", "limitado", "travando",
        "suporte ruim", "demora para responder", "não conseguimos", "não dá"
    ],
    "OPORTUNIDADE": [
        "poderia ajudar", "seria interessante", "falta uma solução",
        "precisamos de", "nosso desafio", "gargalo", "oportunidade",
        "melhorar", "automatizar", "integrar", "escalar", "expandir",
        "controle de", "gestão de", "visibilidade", "rastrear", "monitorar",
        "otimizar", "reduzir custo", "ganhar tempo", "produtividade",
        "processo manual", "não temos sistema", "fazemos na mão", "planilha",
        "dificuldade", "desafio", "dor", "necessidade", "queremos resolver"
    ],
}


class ClassificadorReuniao:

    def __init__(self):
        self.modelo_treinado = False
        self.tokenizer = None
        self.model = None
        self._carregar_modelo()

    def _carregar_modelo(self):
        if os.path.exists(MODEL_DIR):
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
                self.model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
                self.device = torch.device("cpu")
                self.model.to(self.device)
                self.model.eval()
                self.modelo_treinado = True
                global VERSAO
                VERSAO = "1.0.0-finetuned"
            except Exception:
                self.modelo_treinado = False

    def classificar_turno(self, texto: str) -> Tuple[str, float]:
        """Retorna (label, score_confianca)."""
        if self.modelo_treinado:
            return self._inferir_bert(texto)
        return self._heuristica(texto)

    def _inferir_bert(self, texto: str) -> Tuple[str, float]:
        inputs = self.tokenizer(
            texto, return_tensors="pt",
            max_length=256, truncation=True, padding=True
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        with torch.no_grad():
            logits = self.model(**inputs).logits
        probs = torch.softmax(logits, dim=-1).squeeze().cpu().numpy()
        idx = int(np.argmax(probs))
        return LABELS[idx], float(probs[idx])

    def _heuristica(self, texto: str) -> Tuple[str, float]:
        texto_lower = texto.lower()
        scores = {label: 0.0 for label in LABELS}

        for label, palavras in KEYWORDS.items():
            for palavra in palavras:
                if palavra in texto_lower:
                    scores[label] += 1.0

        melhor = max(scores, key=lambda k: scores[k])
        total = sum(scores.values())
        if total == 0:
            return "NEUTRO", 0.95

        confianca = scores[melhor] / total
        return melhor, round(min(confianca, 0.99), 4)

    def classificar_reuniao(self, turnos: List[dict]) -> List[dict]:
        resultados = []
        for turno in turnos:
            texto = turno.get("texto", "")
            if not texto or len(texto.strip()) < 5:
                continue
            label, score = self.classificar_turno(texto)
            resultados.append({
                "tipo_padrao": label,
                "texto_trecho": texto,
                "score_confianca": score,
                "locutor": turno.get("locutor"),
                "ordem_na_conversa": turno.get("ordem", 0),
            })
        return resultados

    @property
    def versao(self) -> str:
        return VERSAO


# Singleton — carregado uma vez na inicialização do servidor
classificador = ClassificadorReuniao()
