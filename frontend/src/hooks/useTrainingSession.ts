import { useState, useCallback } from 'react'

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface Evaluation {
  tactic_score: number
  argument_score: number
  goal_achievement: number
  overall_score: number
  strengths: string
  improvements: string
  recommendations: string
}

export interface NewBadge {
  achievement_type: string
  name: string
  description: string
}

export function useTrainingSession() {
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null)
  const [newBadges, setNewBadges] = useState<NewBadge[]>([])
  const [hint, setHint] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [hintLoading, setHintLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const startSession = useCallback(async (opponentId: number, scenario: string) => {
    setLoading(true)
    try {
      const params = new URLSearchParams({
        opponent_id: String(opponentId),
        scenario: scenario.trim(),
      })
      const res = await fetch(`/api/negotiations/training/start?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.error) { setError(data.error); return }
      setSessionId(data.session_id)
      setMessages(data.messages.filter((m: { role: string }) => m.role !== 'system'))
      setEvaluation(null)
      setHint(null)
    } finally {
      setLoading(false)
    }
  }, [])

  const sendMessage = useCallback(async (text: string) => {
    if (!sessionId || loading) return
    setMessages((prev) => [...prev, { role: 'user', content: text }])
    setLoading(true)
    try {
      const params = new URLSearchParams({ session_id: sessionId, user_message: text })
      const res = await fetch(`/api/negotiations/training/continue/stream?${params}`, { method: 'POST' })

      if (!res.ok || !res.body) {
        // Fallback to non-streaming
        const params2 = new URLSearchParams({ session_id: sessionId, user_message: text })
        const res2 = await fetch(`/api/negotiations/training/continue?${params2}`, { method: 'POST' })
        const data = await res2.json()
        if (data.error) { setError(data.error); return }
        setMessages((prev) => [...prev, { role: 'assistant', content: data.reply }])
        return
      }

      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let fullContent = ''

      // Add empty assistant message placeholder
      setMessages((prev) => [...prev, { role: 'assistant', content: '' }])

      let buffer = ''
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })

        const lines = buffer.split('\n')
        buffer = lines.pop() ?? ''

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue
          const jsonStr = line.slice(6)
          if (!jsonStr.trim()) continue
          try {
            const event = JSON.parse(jsonStr)
            if (event.type === 'token') {
              fullContent += event.content
              setMessages((prev) => {
                const updated = [...prev]
                updated[updated.length - 1] = { role: 'assistant', content: fullContent }
                return updated
              })
            } else if (event.type === 'error') {
              setError(event.message)
            }
          } catch { /* skip malformed */ }
        }
      }
    } finally {
      setLoading(false)
    }
  }, [sessionId, loading])

  const evaluate = useCallback(async () => {
    if (!sessionId || loading) return null
    setLoading(true)
    try {
      const params = new URLSearchParams({ session_id: sessionId })
      const res = await fetch(`/api/negotiations/training/evaluate?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.error) { setError(data.error); return null }
      setEvaluation(data.evaluation)
      const badges = data.evaluation?.new_badges ?? []
      setNewBadges(badges)
      return badges as NewBadge[]
    } finally {
      setLoading(false)
    }
  }, [sessionId, loading])

  const getHint = useCallback(async (opponentId: number) => {
    if (!sessionId || hintLoading) return
    setHintLoading(true)
    try {
      const params = new URLSearchParams({
        session_id: sessionId,
        opponent_id: String(opponentId),
      })
      const res = await fetch(`/api/negotiations/training/hint?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.hint) setHint(data.hint)
    } finally {
      setHintLoading(false)
    }
  }, [sessionId, hintLoading])

  const clearError = useCallback(() => setError(null), [])

  const reset = useCallback(() => {
    setSessionId(null)
    setMessages([])
    setEvaluation(null)
    setNewBadges([])
    setHint(null)
    setError(null)
  }, [])

  return {
    sessionId,
    messages,
    evaluation,
    newBadges,
    hint,
    loading,
    hintLoading,
    error,
    clearError,
    startSession,
    sendMessage,
    evaluate,
    getHint,
    reset,
  }
}
