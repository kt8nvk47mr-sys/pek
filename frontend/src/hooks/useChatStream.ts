import { useState, useCallback, useRef } from 'react'
import { sendChatStream, addChatMessage } from '../api/client'

interface StreamMessage {
  role: 'user' | 'assistant'
  content: string
  sql?: string
  data?: Record<string, unknown>[]
  navigation?: { path: string; label: string }[]
}

interface UseChatStreamReturn {
  messages: StreamMessage[]
  isStreaming: boolean
  error: string | null
  sendMessage: (question: string) => Promise<void>
  clearMessages: () => void
  setMessages: React.Dispatch<React.SetStateAction<StreamMessage[]>>
  sessionId: string | null
  setSessionId: (id: string | null) => void
}

export function useChatStream(initialMessages: StreamMessage[] = []): UseChatStreamReturn {
  const [messages, setMessages] = useState<StreamMessage[]>(initialMessages)
  const [isStreaming, setIsStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const abortRef = useRef<AbortController | null>(null)

  const saveMessage = useCallback(async (msg: StreamMessage) => {
    if (!sessionId) return
    try {
      await addChatMessage(sessionId, {
        role: msg.role,
        content: msg.content,
        sql: msg.sql,
        data: msg.data,
        navigation: msg.navigation,
      })
    } catch { /* ignore save errors */ }
  }, [sessionId])

  const sendMessage = useCallback(async (question: string) => {
    if (!question.trim() || isStreaming) return

    abortRef.current?.abort()
    abortRef.current = new AbortController()

    setError(null)
    setIsStreaming(true)

    const userMsg: StreamMessage = { role: 'user', content: question }
    setMessages((prev) => [...prev, userMsg])
    saveMessage(userMsg)

    const assistantIndex = messages.length + 1
    setMessages((prev) => [...prev, { role: 'assistant', content: '' }])

    try {
      let fullContent = ''

      for await (const event of sendChatStream(question)) {
        if (abortRef.current?.signal.aborted) break

        switch (event.type) {
          case 'token':
            fullContent += event.content ?? ''
            setMessages((prev) => {
              const updated = [...prev]
              updated[assistantIndex] = { ...updated[assistantIndex], content: fullContent }
              return updated
            })
            break

          case 'sql':
            setMessages((prev) => {
              const updated = [...prev]
              updated[assistantIndex] = { ...updated[assistantIndex], sql: event.sql }
              return updated
            })
            break

          case 'data':
            setMessages((prev) => {
              const updated = [...prev]
              updated[assistantIndex] = { ...updated[assistantIndex], data: event.data }
              return updated
            })
            break

          case 'navigation':
            setMessages((prev) => {
              const updated = [...prev]
              updated[assistantIndex] = { ...updated[assistantIndex], navigation: event.navigation }
              return updated
            })
            break

          case 'error':
            setError(event.message ?? 'Unknown error')
            setMessages((prev) => {
              const updated = [...prev]
              updated[assistantIndex] = { ...updated[assistantIndex], content: event.message ?? 'Ошибка' }
              return updated
            })
            break

          case 'done':
            break
        }
      }

      // Save assistant message after streaming completes
      if (fullContent) {
        const assistantMsg: StreamMessage = { role: 'assistant', content: fullContent }
        setMessages((prev) => {
          const updated = [...prev]
          const sql = updated[assistantIndex]?.sql
          const data = updated[assistantIndex]?.data
          const navigation = updated[assistantIndex]?.navigation
          assistantMsg.sql = sql
          assistantMsg.data = data
          assistantMsg.navigation = navigation
          saveMessage(assistantMsg)
          return updated
        })
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') return
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setIsStreaming(false)
    }
  }, [isStreaming, messages.length, sessionId, saveMessage])

  const clearMessages = useCallback(() => {
    abortRef.current?.abort()
    setMessages([])
    setError(null)
    setIsStreaming(false)
  }, [])

  return { messages, isStreaming, error, sendMessage, clearMessages, setMessages, sessionId, setSessionId }
}
