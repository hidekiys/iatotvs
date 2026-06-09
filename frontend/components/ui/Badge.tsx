import { Padrao } from '@/lib/types'

const config: Record<Padrao['tipoPadrao'], { label: string; className: string }> = {
  GATILHO_COMPRA: { label: 'Gatilho de Compra', className: 'bg-green-100 text-green-800 border-green-200' },
  INSATISFACAO:   { label: 'Insatisfação',       className: 'bg-red-100 text-red-800 border-red-200' },
  OPORTUNIDADE:   { label: 'Oportunidade',        className: 'bg-blue-100 text-blue-800 border-blue-200' },
  NEUTRO:         { label: 'Neutro',              className: 'bg-gray-100 text-gray-600 border-gray-200' },
}

export function PadraoBadge({ tipo }: { tipo: Padrao['tipoPadrao'] }) {
  const c = config[tipo] ?? { label: tipo ?? 'Desconhecido', className: 'bg-gray-100 text-gray-600 border-gray-200' }
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${c.className}`}>
      {c.label}
    </span>
  )
}

export function NpsBadge({ nps }: { nps: number }) {
  const color =
    nps >= 9 ? 'bg-green-100 text-green-800 border-green-200' :
    nps >= 7 ? 'bg-yellow-100 text-yellow-800 border-yellow-200' :
               'bg-red-100 text-red-800 border-red-200'
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold border ${color}`}>
      NPS {nps}
    </span>
  )
}

export function StatusBadge({ status }: { status: string }) {
  const color =
    status === 'CONCLUIDA'    ? 'bg-green-100 text-green-800 border-green-200' :
    status === 'PROCESSANDO'  ? 'bg-yellow-100 text-yellow-800 border-yellow-200' :
    status === 'ERRO'         ? 'bg-red-100 text-red-800 border-red-200' :
                                'bg-gray-100 text-gray-600 border-gray-200'
  const label =
    status === 'CONCLUIDA'   ? 'Concluída' :
    status === 'PROCESSANDO' ? 'Processando' :
    status === 'ERRO'        ? 'Erro' : 'Pendente'
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${color}`}>
      {label}
    </span>
  )
}
