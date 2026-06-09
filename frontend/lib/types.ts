export interface Turno {
  ordem: number
  locutor: string
  texto: string
}

export interface Padrao {
  tipoPadrao: 'GATILHO_COMPRA' | 'INSATISFACAO' | 'OPORTUNIDADE' | 'NEUTRO'
  textoTrecho: string
  scoreConfianca: number
  locutor: string
  ordemNaConversa: number
}

export interface Analise {
  statusAnalise: 'PENDENTE' | 'PROCESSANDO' | 'CONCLUIDA' | 'ERRO'
  dtAnalise: string
  versaoModelo: string
  scoreGatilhoCompra: number
  scoreInsatisfacao: number
  scoreOportunidade: number
  resumoExecutivo: string
  padroes: Padrao[]
}

export interface Reuniao {
  id: number
  idMeeting: string
  dtMeeting: string
  formatoMeeting: string
  statusMeeting: string
  duracaoMeeting: string
  codt: string
  tpRecurso: string
  flgExterno: boolean
  uf: string
  cnae: string
  nomeUnidade: string
  nomeSegmento: string
  faixaFaturamento: string
  notaNps: number
  dtIngestao: string
  transcricao: Turno[]
  analise?: Analise
}

export interface UploadResponse {
  status: string
  reunioesIngeridas: number
  ids: string[]
}
