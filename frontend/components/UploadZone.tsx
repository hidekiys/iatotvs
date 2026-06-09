'use client'

import { useRef, useState, DragEvent } from 'react'
import { Upload, FileText, X, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { api } from '@/lib/api'
import { UploadResponse } from '@/lib/types'

interface Props {
  onSuccess: (result: UploadResponse) => void
}

type Estado = 'idle' | 'dragover' | 'uploading' | 'success' | 'error'

export default function UploadZone({ onSuccess }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [arquivo, setArquivo] = useState<File | null>(null)
  const [estado, setEstado] = useState<Estado>('idle')
  const [erro, setErro] = useState('')
  const [resultado, setResultado] = useState<UploadResponse | null>(null)

  function selecionarArquivo(file: File) {
    if (!file.name.endsWith('.csv') && !file.name.endsWith('.json')) {
      setErro('Apenas arquivos CSV ou JSON são aceitos.')
      return
    }
    setArquivo(file)
    setEstado('idle')
    setErro('')
    setResultado(null)
  }

  function onDrop(e: DragEvent) {
    e.preventDefault()
    setEstado('idle')
    const file = e.dataTransfer.files[0]
    if (file) selecionarArquivo(file)
  }

  async function enviar() {
    if (!arquivo) return
    setEstado('uploading')
    setErro('')
    try {
      const res = await api.uploadTranscricao(arquivo)
      setResultado(res)
      setEstado('success')
      onSuccess(res)
    } catch (e: unknown) {
      setErro(e instanceof Error ? e.message : 'Erro ao enviar arquivo.')
      setEstado('error')
    }
  }

  return (
    <div className="w-full max-w-xl mx-auto space-y-4">
      {/* Drop zone */}
      <div
        onDragOver={(e) => { e.preventDefault(); setEstado('dragover') }}
        onDragLeave={() => setEstado('idle')}
        onDrop={onDrop}
        onClick={() => !arquivo && inputRef.current?.click()}
        className={`
          relative flex flex-col items-center justify-center gap-3
          border-2 border-dashed rounded-2xl p-10 transition-all cursor-pointer
          ${estado === 'dragover'
            ? 'border-blue-500 bg-blue-50'
            : arquivo
            ? 'border-gray-300 bg-gray-50 cursor-default'
            : 'border-gray-300 bg-white hover:border-blue-400 hover:bg-blue-50'}
        `}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".csv,.json"
          className="hidden"
          onChange={(e) => e.target.files?.[0] && selecionarArquivo(e.target.files[0])}
        />

        {arquivo ? (
          <>
            <FileText className="w-10 h-10 text-blue-500" />
            <div className="text-center">
              <p className="font-medium text-gray-800">{arquivo.name}</p>
              <p className="text-sm text-gray-500">{(arquivo.size / 1024).toFixed(1)} KB</p>
            </div>
            <button
              onClick={(e) => { e.stopPropagation(); setArquivo(null); setEstado('idle'); setResultado(null) }}
              className="absolute top-3 right-3 text-gray-400 hover:text-red-500 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </>
        ) : (
          <>
            <Upload className="w-10 h-10 text-gray-400" />
            <div className="text-center">
              <p className="font-medium text-gray-700">Arraste o arquivo aqui ou <span className="text-blue-600">clique para selecionar</span></p>
              <p className="text-sm text-gray-400 mt-1">CSV ou JSON · até 50 MB</p>
            </div>
          </>
        )}
      </div>

      {/* Botão de envio */}
      <button
        onClick={enviar}
        disabled={!arquivo || estado === 'uploading'}
        className="w-full flex items-center justify-center gap-2 py-3 px-6 rounded-xl font-semibold text-white
          bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
      >
        {estado === 'uploading' ? (
          <><Loader2 className="w-5 h-5 animate-spin" /> Importando...</>
        ) : (
          <><Upload className="w-5 h-5" /> Importar</>
        )}
      </button>

      {/* Feedback */}
      {estado === 'success' && resultado && (
        <div className="flex items-start gap-3 p-4 bg-green-50 border border-green-200 rounded-xl">
          <CheckCircle className="w-5 h-5 text-green-600 mt-0.5 shrink-0" />
          <div>
            <p className="font-medium text-green-800">
              {resultado.reunioesIngeridas} reunião(ões) importada(s) com sucesso!
            </p>
            <p className="text-sm text-green-700 mt-1">
              IDs: {resultado.ids.join(', ')}
            </p>
          </div>
        </div>
      )}

      {estado === 'error' && (
        <div className="flex items-start gap-3 p-4 bg-red-50 border border-red-200 rounded-xl">
          <AlertCircle className="w-5 h-5 text-red-600 mt-0.5 shrink-0" />
          <p className="text-sm text-red-700">{erro}</p>
        </div>
      )}

      {erro && estado === 'idle' && (
        <p className="text-sm text-red-600 text-center">{erro}</p>
      )}
    </div>
  )
}
