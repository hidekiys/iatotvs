import { UploadResponse, Reuniao, Analise } from './types'

const BASE = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8080/api'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, init)
  if (!res.ok) {
    const msg = await res.text()
    throw new Error(msg || `Erro ${res.status}`)
  }
  return res.json()
}

export const api = {
  uploadTranscricao: (arquivo: File): Promise<UploadResponse> => {
    const form = new FormData()
    form.append('arquivo', arquivo)
    return request('/transcricao', { method: 'POST', body: form })
  },

  listarReunioes: (): Promise<Reuniao[]> =>
    request('/reunioes'),

  buscarReuniao: (idMeeting: string): Promise<Reuniao> =>
    request(`/reuniao/${idMeeting}`),

  analisarReuniao: (idMeeting: string): Promise<Analise> =>
    request(`/analisar/${idMeeting}`, { method: 'GET' }),

  deletarReunioes: async (ids: string[]): Promise<void> => {
    const res = await fetch(`${BASE}/deletar`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(ids),
    })
    if (!res.ok) {
      const msg = await res.text()
      throw new Error(msg || `Erro ${res.status}`)
    }
    // sem body — não chamar .json()
  },
}
