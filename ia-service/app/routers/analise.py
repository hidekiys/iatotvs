import logging
from fastapi import APIRouter, Request
from app.schemas import ReuniaoInput, AnaliseResponse, PadraoDetectado
from app.model.classificador import classificador

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analyze", response_model=AnaliseResponse)
async def analisar(request: Request, reuniao: ReuniaoInput):
    logger.info(f"[ANALYZE] Recebido id_meeting={reuniao.id_meeting}, turnos={len(reuniao.transcricao)}")
    # Filtra turnos sem texto
    turnos_validos = [t for t in reuniao.transcricao if t.texto and t.texto.strip()]
    logger.info(f"[ANALYZE] Turnos validos={len(turnos_validos)}")
    turnos = [t.model_dump() for t in turnos_validos]
    padroes_raw = classificador.classificar_reuniao(turnos)

    padroes = [PadraoDetectado(**p) for p in padroes_raw]

    score_compra = _media_score(padroes, "GATILHO_COMPRA")
    score_insatisfacao = _media_score(padroes, "INSATISFACAO")
    score_oportunidade = _media_score(padroes, "OPORTUNIDADE")

    resumo = _gerar_resumo(reuniao, padroes, score_compra, score_insatisfacao, score_oportunidade)
    logger.info(f"[ANALYZE] Concluido: {len(padroes)} padroes detectados")

    return AnaliseResponse(
        versao_modelo=classificador.versao,
        score_gatilho_compra=score_compra,
        score_insatisfacao=score_insatisfacao,
        score_oportunidade=score_oportunidade,
        resumo_executivo=resumo,
        padroes=padroes,
    )


def _media_score(padroes: list, tipo: str) -> float:
    scores = [p.score_confianca for p in padroes if p.tipo_padrao == tipo]
    return round(sum(scores) / len(scores), 4) if scores else 0.0


def _gerar_resumo(reuniao: ReuniaoInput, padroes: list, sc: float, si: float, so: float) -> str:
    n_compra = sum(1 for p in padroes if p.tipo_padrao == "GATILHO_COMPRA")
    n_insat = sum(1 for p in padroes if p.tipo_padrao == "INSATISFACAO")
    n_opor = sum(1 for p in padroes if p.tipo_padrao == "OPORTUNIDADE")

    linhas = [
        f"Reunião {reuniao.id_meeting} | Segmento: {reuniao.segmento or 'N/A'} | UF: {reuniao.uf or 'N/A'}",
        f"NPS: {reuniao.nota_nps or 'N/A'} | Faturamento: {reuniao.faixa_faturamento or 'N/A'}",
        "",
        f"Gatilhos de compra detectados: {n_compra} trechos (score médio: {sc:.2%})",
        f"Sinais de insatisfação detectados: {n_insat} trechos (score médio: {si:.2%})",
        f"Oportunidades identificadas: {n_opor} trechos (score médio: {so:.2%})",
    ]

    if n_compra > 0:
        linhas.append("\nTrechos de compra relevantes:")
        for p in padroes:
            if p.tipo_padrao == "GATILHO_COMPRA":
                linhas.append(f"  [{p.locutor}] \"{p.texto_trecho[:120]}...\"")

    return "\n".join(linhas)
