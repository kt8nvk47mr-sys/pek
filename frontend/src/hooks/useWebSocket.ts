import { useEffect, useRef, useState, useCallback } from 'react'

type WebSocketChannel = 'kpi' | 'alerts' | 'logistics'

interface UseWebSocketOptions {
  channel: WebSocketChannel
  onMessage?: (data: unknown) => void
  reconnectInterval?: number
}

interface UseWebSocketReturn<T> {
  data: T | null
  connected: boolean
  error: string | null
}

export function useWebSocket<T = unknown>({
  channel,
  onMessage,
  reconnectInterval = 5000,
}: UseWebSocketOptions): UseWebSocketReturn<T> {
  const [data, setData] = useState<T | null>(null)
  const [connected, setConnected] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null)

  const connect = useCallback(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    const url = `${protocol}//${host}/ws/${channel}`

    const ws = new WebSocket(url)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      setError(null)
    }

    ws.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data) as T
        if (parsed && typeof parsed === 'object' && 'type' in (parsed as Record<string, unknown>)) {
          const msg = parsed as unknown as { type: string }
          if (msg.type === 'pong') return
        }
        setData(parsed)
        onMessage?.(parsed)
      } catch {
        // ignore parse errors
      }
    }

    ws.onclose = () => {
      setConnected(false)
      wsRef.current = null
      reconnectTimer.current = setTimeout(connect, reconnectInterval)
    }

    ws.onerror = () => {
      setError('WebSocket connection error')
    }
  }, [channel, onMessage, reconnectInterval])

  useEffect(() => {
    connect()
    return () => {
      if (reconnectTimer.current) clearTimeout(reconnectTimer.current)
      wsRef.current?.close()
    }
  }, [connect])

  return { data, connected, error }
}
