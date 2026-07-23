import { useState, useEffect, useRef, useCallback } from 'react'
import type { MascotState } from './MascotAvatar'

interface UseMascotStateOptions {
  isPending: boolean
  hasMessages: boolean
  hasError: boolean
  inputLength: number
}

export function useMascotState({ isPending, hasMessages, hasError, inputLength }: UseMascotStateOptions) {
  const [state, setState] = useState<MascotState>('idle')
  const [isSleeping, setIsSleeping] = useState(false)
  const sleepTimer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined)
  const wakeTimer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined)

  const resetSleepTimer = useCallback(() => {
    clearTimeout(sleepTimer.current)
    if (isSleeping) {
      setIsSleeping(false)
      setState('idle')
    }
    sleepTimer.current = setTimeout(() => {
      setIsSleeping(true)
      setState('sleep')
    }, 45000)
  }, [isSleeping])

  useEffect(() => {
    const handler = () => resetSleepTimer()
    window.addEventListener('mousemove', handler)
    window.addEventListener('keydown', handler)
    resetSleepTimer()
    return () => {
      window.removeEventListener('mousemove', handler)
      window.removeEventListener('keydown', handler)
      clearTimeout(sleepTimer.current)
    }
  }, [resetSleepTimer])

  useEffect(() => {
    if (isSleeping) {
      setState('sleep')
      return
    }

    if (hasError) {
      setState('error')
      clearTimeout(wakeTimer.current)
      wakeTimer.current = setTimeout(() => setState('idle'), 3000)
      return
    }

    if (isPending) {
      setState('thinking')
      return
    }

    if (inputLength > 0) {
      setState('listening')
      return
    }

    if (hasMessages) {
      setState('speaking')
      const t = setTimeout(() => setState('idle'), 2000)
      return () => clearTimeout(t)
    }

    setState('idle')
  }, [isPending, hasMessages, hasError, inputLength, isSleeping])

  return state
}
