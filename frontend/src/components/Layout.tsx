import { useState, useCallback } from 'react'
import { Outlet, NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard,
  MessageSquare,
  Package,
  Truck,
  DollarSign,
  FileText,
  Newspaper,
  Globe,
  BarChart3,
  Shield,
  Upload,
  Activity,
  Sun,
  Moon,
  Menu,
  X,
  Pin,
  PinOff,
  Users,
  Swords,
} from 'lucide-react'
import { useTheme } from '../context/ThemeContext'
import { useWebSocket } from '../hooks'
import { useAuth } from '../context/AuthContext'
import AlertsPanel from './AlertsPanel'
import RoleSelector from './RoleSelector'

interface NavItem {
  to: string
  label: string
  icon: typeof LayoutDashboard
}

const navSections: { title: string; items: NavItem[] }[] = [
  {
    title: 'Работа',
    items: [
      { to: '/', label: 'Дашборд', icon: LayoutDashboard },
      { to: '/chat', label: 'Чат AI', icon: MessageSquare },
      { to: '/inventory', label: 'Склад', icon: Package },
      { to: '/logistics', label: 'Логистика', icon: Truck },
      { to: '/pricing', label: 'Цены', icon: DollarSign },
      { to: '/budget', label: 'Бюджет', icon: FileText },
    ],
  },
  {
    title: 'Аналитика',
    items: [
      { to: '/digest', label: 'Дайджест', icon: Newspaper },
      { to: '/world', label: 'Мир', icon: Globe },
      { to: '/reports', label: 'Отчёты', icon: BarChart3 },
      { to: '/negotiations', label: 'Оппоненты', icon: Users },
      { to: '/training', label: 'Тренировка', icon: Swords },
    ],
  },
  {
    title: 'Система',
    items: [
      { to: '/quality-check', label: 'Качество данных', icon: Shield },
      { to: '/import', label: 'Импорт CSV', icon: Upload },
      { to: '/monitoring', label: 'Мониторинг', icon: Activity },
    ],
  },
]

const navItems: NavItem[] = navSections.flatMap((s) => s.items)

const SIDEBAR_COLLAPSED = 64
const SIDEBAR_EXPANDED = 240

function SidebarContent({
  collapsed,
  isActive,
  closeMobile,
  theme,
  toggle,
  user,
}: {
  collapsed: boolean
  isActive: (to: string) => boolean
  closeMobile: () => void
  theme: string
  toggle: () => void
  user: { display_name: string; role: string } | null
}) {
  return (
    <>
      {/* Logo */}
      <div className="flex items-center justify-center h-16 border-b border-black/[0.06] dark:border-white/[0.06] px-3">
        <span className={`text-base font-bold tracking-tight text-slate-800 dark:text-white ${collapsed ? 'hidden' : ''}`}>
          GenBI
        </span>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-3 px-2 space-y-3 overflow-y-auto">
        {navSections.map((section) => (
          <div key={section.title}>
            {!collapsed && (
              <p className="px-3 mb-1 text-[10px] font-semibold uppercase tracking-wider text-slate-400 dark:text-slate-500">
                {section.title}
              </p>
            )}
            <div className="space-y-0.5">
              {section.items.map((item) => {
                const Icon = item.icon
                const active = isActive(item.to)
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    onClick={closeMobile}
                    aria-current={active ? 'page' : undefined}
                    className="relative flex items-center h-10 rounded-lg text-sm font-medium transition-colors duration-150 group"
                  >
                    {active && (
                      <div className="absolute left-0 top-1.5 bottom-1.5 w-0.5 rounded-r bg-blue-600" />
                    )}
                    <div
                      className={`flex items-center justify-center w-full h-full rounded-lg transition-colors duration-150 ${
                        active
                          ? 'bg-blue-600/10 text-blue-600 dark:text-blue-400'
                          : 'text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-700 dark:hover:text-slate-200'
                      }`}
                    >
                      <Icon size={18} strokeWidth={1.75} className="shrink-0" />
                      {!collapsed && (
                        <span className="ml-3 overflow-hidden whitespace-nowrap text-[13px]">
                          {item.label}
                        </span>
                      )}
                    </div>
                  </NavLink>
                )
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* Footer */}
      <div className="border-t border-black/[0.06] dark:border-white/[0.06] p-2 space-y-1">
        <button
          onClick={toggle}
          className="flex items-center justify-center w-full h-11 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-700 dark:hover:text-slate-200 transition-colors duration-150"
          aria-label={theme === 'dark' ? 'Переключить на светлую тему' : 'Переключить на тёмную тему'}
        >
          {theme === 'dark' ? <Sun size={20} strokeWidth={1.75} /> : <Moon size={20} strokeWidth={1.75} />}
          {!collapsed && (
            <span className="ml-3 overflow-hidden whitespace-nowrap text-sm">
              {theme === 'dark' ? 'Светлая' : 'Тёмная'}
            </span>
          )}
        </button>

        <div className="flex items-center justify-center">
          <AlertsPanel />
        </div>

        <div className="flex items-center justify-center h-11">
          <div className="w-8 h-8 rounded-full bg-slate-200 dark:bg-slate-700 flex items-center justify-center text-xs font-semibold text-slate-600 dark:text-slate-300 shrink-0">
            {user?.display_name?.charAt(0) ?? '?'}
          </div>
          {!collapsed && (
            <div className="ml-3 overflow-hidden">
              <p className="text-sm font-medium text-slate-700 dark:text-slate-200 whitespace-nowrap">
                {user?.display_name ?? 'Гость'}
              </p>
              <p className="text-xs text-slate-400 whitespace-nowrap">{user?.role ?? ''}</p>
            </div>
          )}
        </div>
      </div>
    </>
  )
}

export default function Layout() {
  const location = useLocation()
  const { theme, toggle } = useTheme()
  const { user } = useAuth()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [expanded, setExpanded] = useState(false)
  const [pinned, setPinned] = useState(false)

  // WebSocket connection status (lightweight heartbeat on kpi channel)
  const { connected } = useWebSocket({ channel: 'kpi' })

  const closeMobile = useCallback(() => setMobileOpen(false), [])

  const sidebarExpanded = pinned || expanded

  const isActive = (to: string) =>
    to === '/' ? location.pathname === '/' : location.pathname.startsWith(to)

  return (
    <div className="flex h-screen bg-slate-50 dark:bg-slate-950 transition-colors">
      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden animate-fade-in"
          onClick={closeMobile}
        />
      )}

      {/* Mobile sidebar */}
      {mobileOpen && (
        <aside
          className={`fixed inset-y-0 left-0 z-50 w-[260px] flex flex-col
            bg-white/80 dark:bg-neutral-900/80 backdrop-blur-xl
            border-r border-black/[0.06] dark:border-white/[0.06]
            shadow-2xl lg:hidden animate-slide-in-left`}
        >
          <div className="flex items-center justify-between h-16 px-4 border-b border-black/[0.06] dark:border-white/[0.06]">
            <span className="text-base font-bold tracking-tight text-slate-800 dark:text-white">GenBI</span>
            <button
              onClick={closeMobile}
              className="p-1.5 rounded-lg text-slate-400 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-600 dark:hover:text-slate-200 transition-colors"
              aria-label="Закрыть меню"
            >
              <X size={18} />
            </button>
          </div>
          <SidebarContent collapsed={false} isActive={isActive} closeMobile={closeMobile} theme={theme} toggle={toggle} user={user} />
        </aside>
      )}

      {/* Desktop sidebar */}
      <aside
        onMouseEnter={() => !pinned && setExpanded(true)}
        onMouseLeave={() => !pinned && setExpanded(false)}
        style={{ width: sidebarExpanded ? SIDEBAR_EXPANDED : SIDEBAR_COLLAPSED }}
        className="hidden lg:flex flex-col fixed inset-y-0 left-0 z-30
          bg-white/80 dark:bg-neutral-900/80 backdrop-blur-xl
          border-r border-black/[0.06] dark:border-white/[0.06]
          transition-[width] duration-300 ease-[cubic-bezier(0.16,1,0.3,1)]"
      >
        <SidebarContent collapsed={!sidebarExpanded} isActive={isActive} closeMobile={closeMobile} theme={theme} toggle={toggle} user={user} />
        {/* Pin button */}
        <div className="border-t border-black/[0.06] dark:border-white/[0.06] p-2">
          <button
            onClick={() => setPinned((p) => !p)}
            className="flex items-center justify-center w-full h-11 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-700 dark:hover:text-slate-200 transition-colors duration-150"
            aria-label={pinned ? 'Открепить сайдбар' : 'Закрепить сайдбар'}
            title={pinned ? 'Открепить сайдбар' : 'Закрепить сайдбар'}
          >
            {pinned ? <PinOff size={20} strokeWidth={1.75} /> : <Pin size={20} strokeWidth={1.75} />}
            {sidebarExpanded && (
              <span className="ml-3 overflow-hidden whitespace-nowrap text-sm">
                {pinned ? 'Открепить' : 'Закрепить'}
              </span>
            )}
          </button>
        </div>
      </aside>

      {/* Spacer for desktop sidebar */}
      <div
        style={{ width: sidebarExpanded ? SIDEBAR_EXPANDED : SIDEBAR_COLLAPSED }}
        className="hidden lg:block shrink-0 transition-[width] duration-300 ease-[cubic-bezier(0.16,1,0.3,1)]"
      />

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Mobile header */}
        <div className="lg:hidden flex items-center gap-3 px-4 h-14 bg-white/80 dark:bg-neutral-900/80 backdrop-blur-xl border-b border-black/[0.06] dark:border-white/[0.06]">
          <button
            onClick={() => setMobileOpen(true)}
            className="p-2 rounded-lg text-slate-500 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-700 dark:hover:text-slate-200 transition-colors"
            aria-label="Открыть меню навигации"
          >
            <Menu size={20} strokeWidth={1.75} />
          </button>
          <span className="text-base font-bold tracking-tight text-slate-800 dark:text-white">GenBI</span>
          <div className="ml-auto flex items-center gap-2">
            <span
              className={`w-2 h-2 rounded-full ${connected ? 'bg-emerald-500' : 'bg-zinc-400'}`}
              title={connected ? 'WebSocket подключён' : 'WebSocket отключён'}
              aria-label={connected ? 'WebSocket подключён' : 'WebSocket отключён'}
            />
            <RoleSelector />
          </div>
        </div>

        <main className="flex-1 overflow-auto pb-16 lg:pb-0">
          <Outlet />
        </main>

        {/* Bottom nav for mobile */}
        <nav className="lg:hidden fixed bottom-0 inset-x-0 z-30 bg-white/90 dark:bg-neutral-900/90 backdrop-blur-xl border-t border-black/[0.06] dark:border-white/[0.06]">
          <div className="flex items-center justify-around h-16 px-1">
            {navSections[0].items.slice(0, 4).map((item) => {
              const Icon = item.icon
              const active = isActive(item.to)
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  aria-current={active ? 'page' : undefined}
                  className={`flex flex-col items-center justify-center min-w-[48px] h-11 rounded-lg text-[10px] font-medium transition-colors duration-150 ${
                    active
                      ? 'text-blue-600 dark:text-blue-400'
                      : 'text-slate-400 dark:text-slate-500'
                  }`}
                >
                  <Icon size={20} strokeWidth={active ? 2 : 1.75} />
                  <span className="mt-0.5 leading-tight">{item.label}</span>
                </NavLink>
              )
            })}
            <button
              onClick={() => setMobileOpen(true)}
              className="flex flex-col items-center justify-center min-w-[48px] h-11 rounded-lg text-[10px] font-medium text-slate-400 dark:text-slate-500 transition-colors duration-150"
              aria-label="Ещё разделы"
            >
              <Menu size={20} strokeWidth={1.75} />
              <span className="mt-0.5 leading-tight">Ещё ({navItems.length - 4})</span>
            </button>
          </div>
        </nav>
      </div>
    </div>
  )
}
