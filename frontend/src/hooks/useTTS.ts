import { useState, useCallback } from 'react'

export function useTTS() {
  const [voice, setVoice] = useState<'male' | 'female'>('male')
  const [autoPlay, setAutoPlay] = useState(false)
  const [speakingIdx, setSpeakingIdx] = useState<number | null>(null)

  const speak = useCallback(async (text: string, idx: number) => {
    if (speakingIdx !== null) return
    setSpeakingIdx(idx)
    try {
      const params = new URLSearchParams({ text, voice })
      const res = await fetch(`/api/negotiations/tts/synthesize?${params}`, { method: 'POST' })
      const data = await res.json()
      if (data.error) { alert('Озвучка недоступна: ' + data.error); return }
      const audio = new Audio(`/api/negotiations/tts/audio?path=${encodeURIComponent(data.audio_path)}`)
      audio.onended = () => setSpeakingIdx(null)
      audio.onerror = () => setSpeakingIdx(null)
      await audio.play()
    } catch {
      setSpeakingIdx(null)
    }
  }, [voice, speakingIdx])

  return { voice, setVoice, autoPlay, setAutoPlay, speakingIdx, speak }
}
