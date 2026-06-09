'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Search, ArrowUpDown, Loader2, Trash2 } from 'lucide-react'
import { Reuniao } from '@/lib/types'
import { NpsBadge, StatusBadge } from './ui/Badge'
import { api } from '@/lib/api'

interface Props {
  reunioes: Reuniao[]
  onAnaliseAtualizada: (idMeeting: string, reuniao: Reuniao) => void
  onDeletadas: (ids: string[]) => void
}

const FORMATO_ICON: Record<string, string> = {
  VIDEO: '🎥', AUDIO: '🎙️', ÁUDIO: '🎙️', PRESENCIAL: '🤝',
}

export default function TabelaReunioes({ reunioes, onAnaliseAtualizada, onDeletadas }: Props) {
  const router = useRouter()
  const [busca, setBusca] = useState('')
  const [ordenacao, setOrdenacao] = useState<{ campo: keyof Reuniao; asc: boolean }>({
    campo: 'dtMeeting', asc: false,
  })
  const [analisando, setAnalisando] = useState<string | null>(null)
  const [selecionados, setSelecionados] = useState<Set<string>>(new Set())
  const [deletando, setDeletando] = useState(false)

  function ordenar(campo: keyof Reuniao) {
    setOrdenacao(prev => ({ campo, asc: prev.campo === campo ? !prev.asc : true }))
  }

  const filtradas = reunioes
    .filter(r => {
      const q = busca.toLowerCase()
      return (
        r.idMeeting?.toLowerCase().includes(q) ||
        r.nomeSegmento?.toLowerCase().includes(q) ||
        r.uf?.toLowerCase().includes(q) ||
        r.codt?.toLowerCase().includes(q) ||
        r.nomeUnidade?.toLowerCase().includes(q)
      )
    })
    .sort((a, b) => {
      const va = a[ordenacao.campo] ?? ''
      const vb = b[ordenacao.campo] ?? ''
      return ordenacao.asc
        ? String(va).localeCompare(String(vb))
        : String(vb).localeCompare(String(va))
    })

  const todasSelecionadas = filtradas.length > 0 && filtradas.every(r => selecionados.has(r.idMeeting))
  const algumasSelecionadas = filtradas.some(r => selecionados.has(r.idMeeting))

  function toggleTodas() {
    if (todasSelecionadas) {
      setSelecionados(prev => {
        const novo = new Set(prev)
        filtradas.forEach(r => novo.delete(r.idMeeting))
        return novo
      })
    } else {
      setSelecionados(prev => {
        const novo = new Set(prev)
        filtradas.forEach(r => novo.add(r.idMeeting))
        return novo
      })
    }
  }

  function toggleUm(id: string) {
    setSelecionados(prev => {
      const novo = new Set(prev)
      novo.has(id) ? novo.delete(id) : novo.add(id)
      return novo
    })
  }

  async function deletarSelecionados() {
    const ids = [...selecionados]
    if (ids.length === 0) return
    const confirmar = window.confirm(`Deletar ${ids.length} reunião(ões)? Esta ação não pode ser desfeita.`)
    if (!confirmar) return

    setDeletando(true)
    try {
      await api.deletarReunioes(ids)
      setSelecionados(new Set())
      onDeletadas(ids)
    } catch (e) {
      console.error('Erro ao deletar:', e)
      alert('Erro ao deletar reuniões. Tente novamente.')
    } finally {
      setDeletando(false)
    }
  }

  async function disparar(idMeeting: string) {
    setAnalisando(idMeeting)
    try {
      await api.analisarReuniao(idMeeting)
      const atualizada = await api.buscarReuniao(idMeeting)
      onAnaliseAtualizada(idMeeting, atualizada)
    } catch (e) {
      console.error(e)
    } finally {
      setAnalisando(null)
    }
  }

  function Th({ campo, children }: { campo: keyof Reuniao; children: React.ReactNode }) {
    return (
      <th
        onClick={() => ordenar(campo)}
        className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide cursor-pointer hover:text-gray-800 select-none"
      >
        <span className="inline-flex items-center gap-1">
          {children}
          <ArrowUpDown className="w-3 h-3 opacity-50" />
        </span>
      </th>
    )
  }

  return (
    <div className="space-y-4">
      {/* Barra de busca + ações */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 min-w-[220px] max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            value={busca}
            onChange={e => setBusca(e.target.value)}
            placeholder="Buscar por ID, segmento, UF..."
            className="w-full pl-9 pr-4 py-2 rounded-xl border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {(
          <button
            onClick={deletarSelecionados}
            disabled={deletando || !algumasSelecionadas}
            className="flex items-center gap-2 px-4 py-2 rounded-xl border border-red-500 text-red-500 text-sm font-medium hover:bg-red-100 hover:cursor-pointer disabled:hover:cursor-default disabled:hover:bg-white disabled:opacity-60 transition-colors"
          >
            {deletando
              ? <><Loader2 className="w-4 h-4 animate-spin" /> Deletando...</>
              : <><Trash2 className="w-4 h-4" /> Deletar ({selecionados.size})</>}
          </button>
        )}
      </div>

      {/* Tabela */}
      <div className="overflow-x-auto rounded-2xl border border-gray-200 bg-white shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              {/* Checkbox selecionar tudo */}
              <th className="px-4 py-3 w-10">
                <input
                  type="checkbox"
                  checked={todasSelecionadas}
                  ref={el => { if (el) el.indeterminate = algumasSelecionadas && !todasSelecionadas }}
                  onChange={toggleTodas}
                  className="w-4 h-4 rounded border-gray-300 text-blue-600 cursor-pointer"
                />
              </th>
              <Th campo="idMeeting">ID</Th>
              <Th campo="dtMeeting">Data</Th>
              <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Formato</th>
              <Th campo="nomeSegmento">Segmento</Th>
              <Th campo="uf">UF</Th>
              <Th campo="notaNps">NPS</Th>
              <Th campo="tpRecurso">Recurso</Th>
              <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Análise IA</th>
              <th className="px-4 py-3" />
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {filtradas.length === 0 ? (
              <tr>
                <td colSpan={10} className="text-center py-12 text-gray-400">
                  Nenhuma reunião encontrada.
                </td>
              </tr>
            ) : (
              filtradas.map(r => (
                <tr
                  key={r.idMeeting}
                  className={`hover:bg-gray-50 transition-colors ${selecionados.has(r.idMeeting) ? 'bg-blue-50' : ''}`}
                >
                  <td className="px-4 py-3">
                    <input
                      type="checkbox"
                      checked={selecionados.has(r.idMeeting)}
                      onChange={() => toggleUm(r.idMeeting)}
                      className="w-4 h-4 rounded border-gray-300 text-blue-600 cursor-pointer"
                    />
                  </td>
                  <td className="px-4 py-3 font-mono text-xs text-gray-600">{r.idMeeting}</td>
                  <td className="px-4 py-3 text-gray-700 whitespace-nowrap">
                    {new Date(r.dtMeeting).toLocaleDateString('pt-BR')}
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span title={r.formatoMeeting}>{FORMATO_ICON[r.formatoMeeting] ?? '📋'}</span>
                  </td>
                  <td className="px-4 py-3 text-gray-700">{r.nomeSegmento ?? '—'}</td>
                  <td className="px-4 py-3 text-gray-700">{r.uf ?? '—'}</td>
                  <td className="px-4 py-3">
                    {r.notaNps != null ? <NpsBadge nps={r.notaNps} /> : '—'}
                  </td>
                  <td className="px-4 py-3 text-gray-600">{r.tpRecurso ?? '—'}</td>
                  <td className="px-4 py-3">
                    {r.analise ? (
                      <StatusBadge status={r.analise.statusAnalise} />
                    ) : (
                      <span className="text-gray-400 text-xs">Não analisada</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <button
                        onClick={() => router.push(`/reunioes/${r.idMeeting}`)}
                        className="text-xs px-3 py-1.5 rounded-lg border border-gray-200 text-gray-600 hover:border-blue-400 hover:text-blue-600 transition-colors"
                      >
                        Ver
                      </button>
                      {(!r.analise || r.analise.statusAnalise === 'ERRO') && (
                        <button
                          onClick={() => disparar(r.idMeeting)}
                          disabled={analisando === r.idMeeting}
                          className="text-xs px-3 py-1.5 rounded-lg bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-60 transition-colors flex items-center gap-1"
                        >
                          {analisando === r.idMeeting
                            ? <><Loader2 className="w-3 h-3 animate-spin" /> Analisando</>
                            : 'Analisar'}
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <p className="text-xs text-gray-400 text-right">{filtradas.length} reunião(ões)</p>
    </div>
  )
}
