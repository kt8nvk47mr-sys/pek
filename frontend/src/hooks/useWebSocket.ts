import { useEffect, useRef, useState, useCallback } from 'react'

type WebSocketChannel = 'kpi' | 'alerts' | 'logistics'

interface UseWebSocketOptions {
  channel: WebSocketChannel
  onMessage?: (data: unknown) => void
  reconnectInterval?: number
  maxReconnectAttempts?: number
}

interface UseWebSocketReturn<T> {
  data: T | null
  connected: boolean
  error: string | null
}

const DEFAULT_MAX_RECONNECT_ATTEMPTS = 5
const DEFAULT_BASE_INTERVAL = 1000

export function useWebSocket<T = unknown>({
  channel,
  onMessage,
  reconnectInterval = DEFAULT_BASE_INTERVAL,
  maxReconnectAttempts = DEFAULT_MAX_RECONNECT_ATTEMPTS,
}: UseWebSocketOptions): UseWebSocketReturn<T> {
  const [data, setData] = useState<T | null>(null)
  const [connected, setConnected] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const attemptRef = useRef(0)
  const onMessageRef = useRef(onMessage)

  onMessageRef.current = onMessage

  const connect = useCallback(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    const url = `${protocol}//${host}/ws/${channel}`

    const ws = new WebSocket(url)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      setError(null)
      attemptRef.current = 0
    }

    ws.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data) as T
        if (parsed && typeof parsed === 'object' && 'type' in (parsed as Record<string, unknown>)) {
          const msg = parsed as unknown as { type: string }
          if (msg.type === 'pong') return
        }
        setData(parsed)
        onMessageRef.current?.(parsed)
      } catch {
        // ignore parse errors
      }
    }

    ws.onclose = () => {
      setConnected(false)
      wsRef.current = null

      if (attemptRef.current < maxReconnectAttempts) {
        const delay = reconnectInterval * Math.pow(2, attemptRef.current)
        attemptRef.current += 1
        console.warn(
          `[useWebSocket] Reconnect attempt ${attemptRef.current}/${maxReconnectAttempts} for channel "${channel}" in ${delay}ms`
        )
        reconnectTimer.current = setTimeout(connect, delay)
      } else {
        console.warn(
          `[useWebSocket] Max reconnect attempts (${maxReconnectAttempts}) reached for channel "${channel}". Giving up.`
        )
        setError('WebSocket reconnect limit reached')
      }
    }

    ws.onerror = () => {
      setError('WebSocket connection error')
    }
  }, [channel, reconnectInterval, maxReconnectAttempts])

  useEffect(() => {
    connect()
    return () => {
      if (reconnectTimer.current) clearTimeout(reconnectTimer.current)
      wsRef.current?.close()
    }
  }, [connect])

  return { data, connected, error }
}
