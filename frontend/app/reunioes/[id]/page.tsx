'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { ArrowLeft, Loader2, Bot, AlertCircle, Trash2 } from 'lucide-react'
import { Reuniao } from '@/lib/types'
import { api } from '@/lib/api'
import { ScoreBar } from '@/components/ui/ScoreBar'
import { PadraoBadge, NpsBadge, StatusBadge } from '@/components/ui/Badge'

export default function DetalheReuniao() {
  const { id } = useParams<{ id: string }>()
  const router = useRouter()
  const [reuniao, setReuniao] = useState<Reuniao | null>(null)
  const [carregando, setCarregando] = useState(true)
  const [analisando, setAnalisando] = useState(false)
  const [deletando, setDeletando] = useState(false)
  const [erro, setErro] = useState('')

  useEffect(() => {
    api.buscarReuniao(id)
      .then(setReuniao)
      .catch(() => setErro('Reunião não encontrada.'))
      .finally(() => setCarregando(false))
  }, [id])

  async function deletar() {
    if (!reuniao) return
    const confirmar = window.confirm(`Deletar a reunião ${reuniao.idMeeting}? Esta ação não pode ser desfeita.`)
    if (!confirmar) return
    setDeletando(true)
    try {
      await api.deletarReunioes([reuniao.idMeeting])
      router.back()
    } catch {
      setErro('Erro ao deletar a reunião.')
      setDeletando(false)
    }
  }

  async function analisar() {
    if (!reuniao) return
    setAnalisando(true)
    try {
      await api.analisarReuniao(reuniao.idMeeting)
      const atualizada = await api.buscarReuniao(reuniao.idMeeting)
      setReuniao(atualizada)
    } catch {
      setErro('Erro ao analisar a reunião.')
    } finally {
      setAnalisando(false)
    }
  }

  if (carregando) return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
    </div>
  )

  if (erro || !reuniao) return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-4 bg-gray-50">
      <AlertCircle className="w-10 h-10 text-red-400" />
      <p className="text-gray-600">{erro || 'Reunião não encontrada.'}</p>
      <button onClick={() => router.back()} className="text-blue-600 hover:underline text-sm">Voltar</button>
    </div>
  )

  const a = reuniao.analise

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <button
            onClick={() => router.back()}
            className="flex items-center gap-2 text-gray-500 hover:text-gray-800 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" /> Voltar
          </button>
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <span className="text-white text-xs font-bold">IA</span>
            </div>
            <span className="font-semibold text-gray-900">TOTVS</span>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8 space-y-6">

        {/* Cabeçalho da reunião */}
        <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <p className="text-xs font-mono text-gray-400 mb-1">{reuniao.idMeeting}</p>
              <h1 className="text-xl font-bold text-gray-900">
                {reuniao.nomeUnidade ?? 'Reunião'} — {reuniao.nomeSegmento ?? ''}
              </h1>
              <div className="flex flex-wrap gap-2 mt-2">
                {reuniao.notaNps != null && <NpsBadge nps={reuniao.notaNps} />}
                <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full border border-gray-200">{reuniao.uf}</span>
                <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full border border-gray-200">{reuniao.formatoMeeting}</span>
                <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full border border-gray-200">{reuniao.tpRecurso}</span>
                <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full border border-gray-200">{reuniao.duracaoMeeting}</span>
              </div>
            </div>
            <div className="flex items-center gap-3">
              {a && <StatusBadge status={a.statusAnalise} />}
              {(!a || a.statusAnalise === 'ERRO') && (
                <button
                  onClick={analisar}
                  disabled={analisando}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-60 transition-colors"
                >
                  {analisando
                    ? <><Loader2 className="w-4 h-4 animate-spin" /> Analisando...</>
                    : <><Bot className="w-4 h-4" /> Analisar com IA</>}
                </button>
              )}
              <button
                onClick={deletar}
                disabled={deletando}
                className="flex items-center gap-2 px-4 py-2 rounded-xl border border-red-500 text-red-500 text-sm font-medium hover:bg-red-100 hover:cursor-pointer disabled:opacity-60 transition-colors"
              >
                {deletando
                  ? <><Loader2 className="w-4 h-4 animate-spin" /> Deletando...</>
                  : <><Trash2 className="w-4 h-4" /> Deletar</>}
              </button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Coluna esquerda: scores + padrões */}
          <div className="lg:col-span-1 space-y-6">

            {/* Scores */}
            {a && a.statusAnalise === 'CONCLUIDA' && (
              <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm space-y-4">
                <h2 className="font-semibold text-gray-800">Scores da Análise</h2>
                <ScoreBar label="Gatilho de Compra" score={a.scoreGatilhoCompra} color="bg-green-500" />
                <ScoreBar label="Insatisfação"       score={a.scoreInsatisfacao}  color="bg-red-500" />
                <ScoreBar label="Oportunidade"       score={a.scoreOportunidade}  color="bg-blue-500" />
                <p className="text-xs text-gray-400 pt-1">Modelo: {a.versaoModelo}</p>
              </div>
            )}

            {/* Resumo executivo */}
            {a?.resumoExecutivo && (
              <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
                <h2 className="font-semibold text-gray-800 mb-3">Resumo Executivo</h2>
                <p className="text-sm text-gray-600 whitespace-pre-line leading-relaxed">{a.resumoExecutivo}</p>
              </div>
            )}

            {/* Metadados */}
            <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
              <h2 className="font-semibold text-gray-800 mb-3">Metadados</h2>
              <dl className="space-y-2 text-sm">
                {[
                  ['Data', new Date(reuniao.dtMeeting).toLocaleString('pt-BR')],
                  ['CNAE', reuniao.cnae],
                  ['Faturamento', reuniao.faixaFaturamento],
                  ['Consultor', reuniao.codt],
                  ['Externo', reuniao.flgExterno ? 'Sim' : 'Não'],
                ].map(([k, v]) => v && (
                  <div key={k} className="flex justify-between gap-2">
                    <dt className="text-gray-400">{k}</dt>
                    <dd className="text-gray-700 font-medium text-right">{v}</dd>
                  </div>
                ))}
              </dl>
            </div>
          </div>

          {/* Coluna direita: transcrição + padrões */}
          <div className="lg:col-span-2 space-y-6">

            {/* Padrões detectados */}
            {a?.padroes && a.padroes.filter(p => p.tipoPadrao !== 'NEUTRO').length > 0 && (
              <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
                <h2 className="font-semibold text-gray-800 mb-4">Padrões Detectados</h2>
                <div className="space-y-3">
                  {a.padroes
                    .filter(p => p.tipoPadrao !== 'NEUTRO')
                    .sort((a, b) => b.scoreConfianca - a.scoreConfianca)
                    .map((p, i) => (
                      <div key={i} className="flex items-start gap-3 p-3 rounded-xl bg-gray-50 border border-gray-100">
                        <div className="mt-0.5">
                          <PadraoBadge tipo={p.tipoPadrao} />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm text-gray-700 leading-relaxed">"{p.textoTrecho}"</p>
                          <div className="flex items-center gap-3 mt-1.5">
                            <span className="text-xs text-gray-400">{p.locutor}</span>
                            <span className="text-xs text-gray-400">Confiança: {Math.round(p.scoreConfianca * 100)}%</span>
                          </div>
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            )}

            {/* Transcrição completa */}
            <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
              <h2 className="font-semibold text-gray-800 mb-4">
                Transcrição <span className="text-gray-400 font-normal text-sm">({reuniao.transcricao?.length ?? 0} turnos)</span>
              </h2>
              <div className="space-y-3 max-h-[600px] overflow-y-auto pr-2">
                {(reuniao.transcricao ?? []).map((t, i) => {
                  const padrao = a?.padroes?.find(p => p.ordemNaConversa === t.ordem && p.tipoPadrao !== 'NEUTRO')
                  return (
                    <div
                      key={i}
                      className={`flex gap-3 p-3 rounded-xl transition-colors
                        ${padrao ? 'bg-blue-50 border border-blue-100' : 'hover:bg-gray-50'}`}
                    >
                      <div className="shrink-0 w-20 text-right">
                        <span className="text-xs font-mono text-gray-400">{t.locutor}</span>
                      </div>
                      <div className="flex-1">
                        <p className="text-sm text-gray-700 leading-relaxed">{t.texto}</p>
                        {padrao && (
                          <div className="mt-1.5">
                            <PadraoBadge tipo={padrao.tipoPadrao} />
                          </div>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>

          </div>
        </div>
      </main>
    </div>
  )
}
