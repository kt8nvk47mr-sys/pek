import { useRef, useState, useMemo, useEffect } from 'react'
import { useTheme } from '../context/ThemeContext'

export type MascotState = 'idle' | 'listening' | 'thinking' | 'speaking' | 'error' | 'sleep'

interface MascotProps {
  size?: number
  state?: MascotState
  className?: string
  force2D?: boolean
}

function lerp(a: number, b: number, t: number) {
  return a + (b - a) * t
}

function useSmoothMouse(speed = 0.06) {
  const [pos, setPos] = useState({ x: 0, y: 0 })
  const target = useRef({ x: 0, y: 0 })
  const current = useRef({ x: 0, y: 0 })
  const raf = useRef(0)

  useEffect(() => {
    const handleMove = (e: MouseEvent) => {
      target.current = {
        x: (e.clientX / window.innerWidth - 0.5) * 2,
        y: -(e.clientY / window.innerHeight - 0.5) * 2,
      }
    }
    window.addEventListener('mousemove', handleMove)

    const animate = () => {
      current.current.x = lerp(current.current.x, target.current.x, speed)
      current.current.y = lerp(current.current.y, target.current.y, speed)
      setPos({ x: current.current.x, y: current.current.y })
      raf.current = requestAnimationFrame(animate)
    }
    raf.current = requestAnimationFrame(animate)

    return () => {
      window.removeEventListener('mousemove', handleMove)
      cancelAnimationFrame(raf.current)
    }
  }, [speed])

  return pos
}

// 3D-looking hexagonal mascot using CSS transforms
export function MascotAvatar({ size = 28, state = 'idle', className = '', force2D = false }: MascotProps) {
  const { theme } = useTheme()
  const dark = theme === 'dark'
  const mouse = useSmoothMouse(state === 'sleep' ? 0.01 : 0.04)
  const containerRef = useRef<HTMLDivElement>(null)

  const colors = useMemo(() => {
    const base = {
      core: dark ? '#60A5FA' : '#3B82F6',
      body: dark ? '#475569' : '#CBD5E1',
      stroke: dark ? '#64748B' : '#94A3B8',
      accent: dark ? '#22D3EE' : '#06B6D4',
      particle: dark ? '#60A5FA' : '#3B82F6',
    }
    switch (state) {
      case 'error': return { ...base, core: '#EF4444', particle: '#EF4444' }
      case 'sleep': return { ...base, core: dark ? '#475569' : '#94A3B8', particle: dark ? '#475569' : '#94A3B8' }
      default: return base
    }
  }, [state, dark])

  const animClass = useMemo(() => {
    switch (state) {
      case 'thinking': return 'mascot-thinking'
      case 'listening': return 'mascot-listening'
      case 'speaking': return 'mascot-speaking'
      case 'error': return 'mascot-error'
      case 'sleep': return 'mascot-sleep'
      default: return 'mascot-idle'
    }
  }, [state])

  const rotX = force2D ? 0 : mouse.y * 12
  const rotY = force2D ? 0 : mouse.x * 12

  return (
    <div
      ref={containerRef}
      className={`relative inline-flex items-center justify-center ${className}`}
      style={{ width: size, height: size, perspective: '400px' }}
    >
      <div
        className={`mascot-body ${animClass}`}
        style={{
          width: '100%',
          height: '100%',
          transformStyle: 'preserve-3d',
          transform: `rotateX(${rotX}deg) rotateY(${rotY}deg)`,
          transition: 'transform 0.1s ease-out',
        }}
      >
        <svg
          viewBox="0 0 96 96"
          width="100%"
          height="100%"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          role="img"
          aria-label="GenBI маскот"
        >
          <defs>
            <radialGradient id={`cg-${state}-${size}`} cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor={colors.core} stopOpacity="0.95" />
              <stop offset="50%" stopColor={colors.core} stopOpacity="0.5" />
              <stop offset="100%" stopColor={colors.core} stopOpacity="0" />
            </radialGradient>
            <linearGradient id={`hg-${state}-${size}`} x1="48" y1="8" x2="48" y2="88" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor={colors.body} stopOpacity="0.95" />
              <stop offset="100%" stopColor={colors.stroke} stopOpacity="0.75" />
            </linearGradient>
            <filter id={`gw-${state}-${size}`}>
              <feGaussianBlur stdDeviation="2.5" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
            <filter id={`inner-${state}-${size}`}>
              <feGaussianBlur stdDeviation="1" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {/* Outer glow */}
          <circle cx="48" cy="48" r="42" fill={`url(#cg-${state}-${size})`} opacity="0.25">
            <animate attributeName="r" values="40;44;40" dur="3s" repeatCount="indefinite" />
          </circle>

          {/* Listening ring */}
          {state === 'listening' && (
            <circle cx="48" cy="48" r="44" fill="none" stroke={colors.core} strokeWidth="1" opacity="0.3">
              <animate attributeName="r" values="42;47;42" dur="1.5s" repeatCount="indefinite" />
              <animate attributeName="opacity" values="0.1;0.4;0.1" dur="1.5s" repeatCount="indefinite" />
            </circle>
          )}

          {/* Hex body - front face */}
          <polygon
            points="48,8 80,24 80,60 48,76 16,60 16,24"
            fill={`url(#hg-${state}-${size})`}
            stroke={colors.stroke}
            strokeWidth="1.5"
            strokeLinejoin="round"
          />

          {/* Hex body - 3D side left */}
          <polygon
            points="16,24 16,60 12,62 12,26"
            fill={colors.stroke}
            opacity="0.4"
          />

          {/* Hex body - 3D side bottom-left */}
          <polygon
            points="16,60 48,76 44,78 12,62"
            fill={colors.stroke}
            opacity="0.3"
          />

          {/* Inner hex facets */}
          <polygon
            points="48,18 70,30 70,54 48,66 26,54 26,30"
            fill="none"
            stroke={colors.stroke}
            strokeWidth="0.75"
            strokeOpacity="0.4"
            strokeLinejoin="round"
          />

          {/* Inner hex highlight */}
          <polygon
            points="48,22 64,32 64,50 48,60 32,50 32,32"
            fill="none"
            stroke="white"
            strokeWidth="0.5"
            strokeOpacity="0.15"
            strokeLinejoin="round"
          />

          {/* Core glow */}
          <circle cx="48" cy="42" r="14" fill={colors.core} opacity="0.15" filter={`url(#inner-${state}-${size})`}>
            <animate attributeName="r" values="12;16;12" dur="2s" repeatCount="indefinite" />
          </circle>

          {/* Core - octahedron shape (3D look) */}
          <g filter={`url(#gw-${state}-${size})`}>
            {/* Top diamond */}
            <polygon
              points={`48,32 ${52 + mouse.x * 1.5},${42 + mouse.y} 48,52 44,42`}
              fill={colors.core}
              opacity="0.9"
            >
              <animate attributeName="opacity" values="0.8;1;0.8" dur="2s" repeatCount="indefinite" />
            </polygon>
            {/* Right facet */}
            <polygon
              points={`${52 + mouse.x * 1.5},${42 + mouse.y} 48,52 56,46`}
              fill={colors.core}
              opacity="0.7"
            />
            {/* Left facet */}
            <polygon
              points="44,42 48,52 40,46"
              fill={colors.core}
              opacity="0.6"
            />
          </g>

          {/* Core highlight */}
          <circle
            cx={46 + mouse.x * 0.5}
            cy={39 + mouse.y * 0.5}
            r="2.5"
            fill="white"
            opacity="0.5"
          />

          {/* Data lines */}
          {[
            [48, 30, 48, 18],
            [57, 36, 70, 30],
            [57, 48, 70, 54],
            [48, 54, 48, 66],
            [39, 48, 26, 54],
            [39, 36, 26, 30],
          ].map(([x1, y1, x2, y2], i) => (
            <line
              key={i}
              x1={x1} y1={y1} x2={x2} y2={y2}
              stroke={colors.core}
              strokeWidth="0.8"
              opacity={state === 'sleep' ? 0.1 : 0.4}
            >
              <animate
                attributeName="opacity"
                values={state === 'sleep' ? '0.05;0.15;0.05' : '0.2;0.6;0.2'}
                dur={state === 'thinking' ? '0.8s' : '2.5s'}
                begin={`${i * 0.12}s`}
                repeatCount="indefinite"
              />
            </line>
          ))}

          {/* Particles */}
          {state !== 'sleep' && [
            { cx: 28, cy: 18, r: 1.8, color: colors.particle, dur: '3.5s', delay: '0s' },
            { cx: 68, cy: 20, r: 1.2, color: colors.accent, dur: '3s', delay: '0.4s' },
            { cx: 72, cy: 52, r: 1.5, color: colors.particle, dur: '3.8s', delay: '0.8s' },
            { cx: 24, cy: 54, r: 1, color: colors.accent, dur: '4s', delay: '1.2s' },
            { cx: 48, cy: 12, r: 1.3, color: colors.particle, dur: '3.2s', delay: '0.6s' },
          ].map((p, i) => (
            <circle key={i} cx={p.cx} cy={p.cy} r={p.r} fill={p.color} opacity="0.5">
              <animate attributeName="cy" values={`${p.cy};${p.cy - 4};${p.cy}`} dur={p.dur} begin={p.delay} repeatCount="indefinite" />
              <animate attributeName="opacity" values="0.3;0.7;0.3" dur={p.dur} begin={p.delay} repeatCount="indefinite" />
            </circle>
          ))}

          {/* Speaking wave */}
          {state === 'speaking' && (
            <g>
              <rect x="40" y="72" width="16" height="2" rx="1" fill={colors.core} opacity="0.5">
                <animate attributeName="width" values="8;16;10;16;8" dur="1.2s" repeatCount="indefinite" />
                <animate attributeName="x" values="44;40;43;40;44" dur="1.2s" repeatCount="indefinite" />
              </rect>
            </g>
          )}

          {/* Error X */}
          {state === 'error' && (
            <g opacity="0.6">
              <line x1="42" y1="38" x2="54" y2="48" stroke="#EF4444" strokeWidth="2.5" strokeLinecap="round" />
              <line x1="54" y1="38" x2="42" y2="48" stroke="#EF4444" strokeWidth="2.5" strokeLinecap="round" />
            </g>
          )}

          {/* Sleep Zzz */}
          {state === 'sleep' && (
            <g opacity="0.35">
              <text x="62" y="22" fontSize="9" fill={colors.core} fontFamily="system-ui" fontWeight="bold">z</text>
              <text x="68" y="16" fontSize="7" fill={colors.core} fontFamily="system-ui" fontWeight="bold">z</text>
              <text x="72" y="11" fontSize="5" fill={colors.core} fontFamily="system-ui" fontWeight="bold">z</text>
            </g>
          )}

          {/* Base shadow */}
          <ellipse cx="48" cy="84" rx="26" ry="4" fill={colors.stroke} opacity="0.12" />
        </svg>
      </div>

      <style>{`
        .mascot-idle {
          animation: mascotFloat 4s ease-in-out infinite;
        }
        .mascot-thinking {
          animation: mascotThink 0.3s ease-in-out infinite, mascotPulse 1s ease-in-out infinite;
        }
        .mascot-listening {
          animation: mascotFloat 3s ease-in-out infinite, mascotGlow 1.5s ease-in-out infinite;
        }
        .mascot-speaking {
          animation: mascotFloat 2.5s ease-in-out infinite, mascotSpeak 1s ease-in-out infinite;
        }
        .mascot-error {
          animation: mascotShake 0.5s ease-in-out infinite;
        }
        .mascot-sleep {
          animation: mascotSleep 6s ease-in-out infinite;
        }
        @keyframes mascotFloat {
          0%, 100% { transform: translateY(0) rotateX(var(--rx, 0deg)) rotateY(var(--ry, 0deg)); }
          50% { transform: translateY(-3px) rotateX(var(--rx, 0deg)) rotateY(var(--ry, 0deg)); }
        }
        @keyframes mascotThink {
          0%, 100% { transform: translate(0, 0); }
          25% { transform: translate(0.5px, -0.3px); }
          50% { transform: translate(-0.3px, 0.5px); }
          75% { transform: translate(0.3px, 0.2px); }
        }
        @keyframes mascotPulse {
          0%, 100% { filter: drop-shadow(0 0 2px rgba(59,130,246,0.3)); }
          50% { filter: drop-shadow(0 0 8px rgba(59,130,246,0.7)); }
        }
        @keyframes mascotGlow {
          0%, 100% { filter: drop-shadow(0 0 3px rgba(59,130,246,0.4)); }
          50% { filter: drop-shadow(0 0 10px rgba(59,130,246,0.8)); }
        }
        @keyframes mascotSpeak {
          0%, 100% { filter: drop-shadow(0 0 2px rgba(59,130,246,0.3)); }
          50% { filter: drop-shadow(0 0 6px rgba(59,130,246,0.6)); }
        }
        @keyframes mascotShake {
          0%, 100% { transform: translateX(0); }
          25% { transform: translateX(-2px); }
          75% { transform: translateX(2px); }
        }
        @keyframes mascotSleep {
          0%, 100% { transform: translateY(0) scale(1); opacity: 0.8; }
          50% { transform: translateY(2px) scale(0.98); opacity: 0.6; }
        }
      `}</style>
    </div>
  )
}

export function MascotLogo({ collapsed }: { collapsed: boolean }) {
  return (
    <div className="flex items-center justify-center gap-2.5">
      <MascotAvatar size={collapsed ? 36 : 44} state="idle" />
      {!collapsed && (
        <span className="text-base font-bold tracking-tight text-slate-800 dark:text-white">
          GenBI
        </span>
      )}
    </div>
  )
}

export function MascotEmpty({ message = 'Нет данных' }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 gap-4">
      <MascotAvatar size={120} state="idle" />
      <p className="text-sm font-medium text-slate-500">{message}</p>
    </div>
  )
}
