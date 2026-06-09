'use client'

import { useState, useEffect, useCallback } from 'react'
import { Upload, LayoutList, RefreshCw, Trash2 } from 'lucide-react'
import UploadZone from '@/components/UploadZone'
import TabelaReunioes from '@/components/TabelaReunioes'
import { Reuniao, UploadResponse } from '@/lib/types'
import { api } from '@/lib/api'

type Aba = 'upload' | 'reunioes'

export default function Home() {
  const [aba, setAba] = useState<Aba>('upload')
  const [reunioes, setReunioes] = useState<Reuniao[]>([])
  const [carregando, setCarregando] = useState(false)
  const [jaCarregou, setJaCarregou] = useState(false)

  const carregarDobanco = useCallback(async () => {
    setCarregando(true)
    try {
      const lista = await api.listarReunioes()
      setReunioes(lista)
      setJaCarregou(true)
    } catch (e) {
      console.error('Erro ao carregar reuniões:', e)
    } finally {
      setCarregando(false)
    }
  }, [])

  // Carrega do banco ao abrir a aba reuniões pela primeira vez
  useEffect(() => {
    if (aba === 'reunioes' && !jaCarregou) {
      carregarDobanco()
    }
  }, [aba, jaCarregou, carregarDobanco])

  async function aoImportar(result: UploadResponse) {
    setCarregando(true)
    const novas = await Promise.allSettled(
      result.ids.map(id => api.buscarReuniao(id))
    )
    const reunioesOk = novas
      .filter((r): r is PromiseFulfilledResult<Reuniao> => r.status === 'fulfilled')
      .map(r => r.value)

    setReunioes(prev => {
      const existentes = new Set(prev.map(r => r.idMeeting))
      return [...prev, ...reunioesOk.filter(r => !existentes.has(r.idMeeting))]
    })
    setCarregando(false)
    if (reunioesOk.length > 0) setAba('reunioes')
  }

  function aoAtualizarAnalise(idMeeting: string, atualizada: Reuniao) {
    setReunioes(prev => prev.map(r => r.idMeeting === idMeeting ? atualizada : r))
  }

  function aoDeletar(ids: string[]) {
    setReunioes(prev => prev.filter(r => !ids.includes(r.idMeeting)))
  }

  function irParaReunioes() {
    setAba('reunioes')
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <span className="text-white text-xs font-bold">IA</span>
            </div>
            <div>
              <span className="font-semibold text-gray-900">TOTVS</span>
              <span className="text-gray-400 ml-2 text-sm">Análise de Reuniões</span>
            </div>
          </div>

          {/* Abas */}
          <nav className="flex items-center gap-1 bg-gray-100 p-1 rounded-xl">
            <button
              onClick={() => setAba('upload')}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all
                ${aba === 'upload' ? 'bg-white shadow-sm text-gray-800' : 'text-gray-500 hover:text-gray-700'}`}
            >
              <Upload className="w-4 h-4" /> Upload
            </button>
            <button
              onClick={irParaReunioes}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all
                ${aba === 'reunioes' ? 'bg-white shadow-sm text-gray-800' : 'text-gray-500 hover:text-gray-700'}`}
            >
              <LayoutList className="w-4 h-4" /> Reuniões
              {reunioes.length > 0 && (
                <span className="bg-blue-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                  {reunioes.length}
                </span>
              )}
            </button>
          </nav>
        </div>
      </header>

      {/* Conteúdo */}
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 py-10">
        {aba === 'upload' && (
          <div className="flex flex-col items-center gap-6">
            <div className="text-center">
              <h1 className="text-2xl font-bold text-gray-900">Importar Transcrições</h1>
              <p className="text-gray-500 mt-1">Envie um CSV ou JSON com reuniões para analisar padrões com IA</p>
            </div>
            <UploadZone onSuccess={aoImportar} />
          </div>
        )}

        {aba === 'reunioes' && (
          <div>
            <div className="mb-6 flex items-center justify-between">
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Reuniões Importadas</h1>
                <p className="text-gray-500 mt-1">Clique em <strong>Analisar</strong> para processar uma reunião com o modelo de IA</p>
              </div>
              <button
                onClick={carregarDobanco}
                disabled={carregando}
                className="flex items-center gap-2 px-4 py-2 rounded-xl border border-gray-200 text-sm text-gray-600 hover:border-blue-400 hover:text-blue-600 transition-colors disabled:opacity-50"
              >
                <RefreshCw className={`w-4 h-4 ${carregando ? 'animate-spin' : ''}`} />
                Atualizar
              </button>
            </div>
            {carregando ? (
              <div className="flex items-center justify-center py-24 text-gray-400">
                <RefreshCw className="w-5 h-5 animate-spin mr-2" /> Carregando reuniões...
              </div>
            ) : (
              <TabelaReunioes
                reunioes={reunioes}
                onAnaliseAtualizada={aoAtualizarAnalise}
                onDeletadas={aoDeletar}
              />
            )}
          </div>
        )}
      </main>
    </div>
  )
}
