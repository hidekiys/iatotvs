from pydantic import BaseModel
from typing import Optional, List


class TurnoInput(BaseModel):
    ordem: Optional[int] = 0
    locutor: Optional[str] = None
    texto: Optional[str] = ""


class ReuniaoInput(BaseModel):
    id_meeting: str
    formato: Optional[str] = None
    segmento: Optional[str] = None
    uf: Optional[str] = None
    nota_nps: Optional[int] = None
    faixa_faturamento: Optional[str] = None
    transcricao: List[TurnoInput]


class PadraoDetectado(BaseModel):
    tipo_padrao: str          # GATILHO_COMPRA | INSATISFACAO | OPORTUNIDADE | NEUTRO
    texto_trecho: str
    score_confianca: float
    locutor: Optional[str] = None
    ordem_na_conversa: int


class AnaliseResponse(BaseModel):
    status_analise: str = "CONCLUIDA"
    versao_modelo: str
    score_gatilho_compra: float
    score_insatisfacao: float
    score_oportunidade: float
    resumo_executivo: str
    padroes: List[PadraoDetectado]
