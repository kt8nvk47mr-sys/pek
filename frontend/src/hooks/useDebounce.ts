import { useState, useRef, useCallback, useEffect } from 'react'

export function useDebounce(onChange: (value: string) => void, debounceMs = 300) {
  const [local, setLocal] = useState('')
  const timerRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined)
  const onChangeRef = useRef(onChange)
  onChangeRef.current = onChange

  useEffect(() => {
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current)
    }
  }, [])

  const handleChange = useCallback((v: string) => {
    setLocal(v)
    if (timerRef.current) clearTimeout(timerRef.current)
    timerRef.current = setTimeout(() => onChangeRef.current(v), debounceMs)
  }, [debounceMs])

  const reset = useCallback(() => {
    setLocal('')
    onChangeRef.current('')
  }, [])

  return { local, handleChange, reset }
}
