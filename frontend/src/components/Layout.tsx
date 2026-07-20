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
  Sun,
  Moon,
  Menu,
  X,
  Pin,
  PinOff,
} from 'lucide-react'
import { useTheme } from '../context/ThemeContext'
import AlertsPanel from './AlertsPanel'

const navItems = [
  { to: '/', label: 'Дашборд', icon: LayoutDashboard },
  { to: '/chat', label: 'Чат AI', icon: MessageSquare },
  { to: '/inventory', label: 'Склад', icon: Package },
  { to: '/logistics', label: 'Логистика', icon: Truck },
  { to: '/pricing', label: 'Цены', icon: DollarSign },
  { to: '/budget', label: 'Бюджет', icon: FileText },
  { to: '/digest', label: 'Дайджест', icon: Newspaper },
  { to: '/world', label: 'Мир', icon: Globe },
]

const SIDEBAR_COLLAPSED = 64
const SIDEBAR_EXPANDED = 240

function SidebarContent({
  collapsed,
  isActive,
  closeMobile,
  theme,
  toggle,
}: {
  collapsed: boolean
  isActive: (to: string) => boolean
  closeMobile: () => void
  theme: string
  toggle: () => void
}) {
  return (
    <>
      {/* Logo */}
      <div className="flex items-center justify-center h-16 border-b border-black/[0.06] dark:border-white/[0.06]">
        <div className="w-9 h-9 rounded-xl bg-blue-600 flex items-center justify-center text-white font-bold text-sm shrink-0">
          G
        </div>
        {!collapsed && (
          <span className="ml-3 text-base font-bold tracking-tight text-slate-800 dark:text-white overflow-hidden whitespace-nowrap">
            GenBI
          </span>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 px-2 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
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
                <Icon size={20} strokeWidth={1.75} className="shrink-0" />
                {!collapsed && (
                  <span className="ml-3 overflow-hidden whitespace-nowrap">
                    {item.label}
                  </span>
                )}
              </div>
            </NavLink>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-black/[0.06] dark:border-white/[0.06] p-2 space-y-1">
        <button
          onClick={toggle}
          className="flex items-center justify-center w-full h-10 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-700 dark:hover:text-slate-200 transition-colors duration-150"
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

        <div className="flex items-center justify-center h-10">
          <div className="w-8 h-8 rounded-full bg-slate-200 dark:bg-slate-700 flex items-center justify-center text-xs font-semibold text-slate-600 dark:text-slate-300 shrink-0">
            АД
          </div>
          {!collapsed && (
            <div className="ml-3 overflow-hidden">
              <p className="text-sm font-medium text-slate-700 dark:text-slate-200 whitespace-nowrap">
                Администратор
              </p>
              <p className="text-xs text-slate-400 whitespace-nowrap">admin@genbi.ru</p>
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
  const [mobileOpen, setMobileOpen] = useState(false)
  const [expanded, setExpanded] = useState(false)
  const [pinned, setPinned] = useState(false)

  const closeMobile = useCallback(() => setMobileOpen(false), [])

  const sidebarExpanded = pinned || expanded

  const isActive = (to: string) =>
    to === '/' ? location.pathname === '/' : location.pathname.startsWith(to)

  return (
    <div className="flex h-screen bg-slate-50 dark:bg-slate-950 transition-colors">
      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden animate-[fadeIn_0.2s_ease-out]"
          onClick={closeMobile}
        />
      )}

      {/* Mobile sidebar */}
      {mobileOpen && (
        <aside
          className={`fixed inset-y-0 left-0 z-50 w-[260px] flex flex-col
            bg-white/80 dark:bg-neutral-900/80 backdrop-blur-xl
            border-r border-black/[0.06] dark:border-white/[0.06]
            shadow-2xl lg:hidden animate-[slideInLeft_0.3s_ease-out]`}
        >
          <div className="flex items-center justify-between h-16 px-4 border-b border-black/[0.06] dark:border-white/[0.06]">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-blue-600 flex items-center justify-center text-white font-bold text-sm">
                G
              </div>
              <span className="text-base font-bold tracking-tight text-slate-800 dark:text-white">
                GenBI
              </span>
            </div>
            <button
              onClick={closeMobile}
              className="p-1.5 rounded-lg text-slate-400 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-600 dark:hover:text-slate-200 transition-colors"
              aria-label="Закрыть меню"
            >
              <X size={18} />
            </button>
          </div>
          <SidebarContent collapsed={false} isActive={isActive} closeMobile={closeMobile} theme={theme} toggle={toggle} />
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
        <SidebarContent collapsed={!sidebarExpanded} isActive={isActive} closeMobile={closeMobile} theme={theme} toggle={toggle} />
        {/* Pin button */}
        <div className="border-t border-black/[0.06] dark:border-white/[0.06] p-2">
          <button
            onClick={() => setPinned((p) => !p)}
            className="flex items-center justify-center w-full h-10 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/[0.06] hover:text-slate-700 dark:hover:text-slate-200 transition-colors duration-150"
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
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-blue-600 flex items-center justify-center text-xs font-bold text-white">
              G
            </div>
            <span className="text-sm font-semibold text-slate-800 dark:text-slate-100">GenBI</span>
          </div>
        </div>

        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
