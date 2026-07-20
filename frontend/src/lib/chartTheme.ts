export const CHART_THEME = {
  dark: {
    tooltip: { backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)', color: '#e2e8f0' },
    tick: '#94a3b8',
    grid: '#334155',
  },
  light: {
    tooltip: { backgroundColor: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)', color: '#1e293b' },
    tick: '#64748b',
    grid: '#e2e8f0',
  },
} as const

export const tooltipStyle = (dark: boolean) => CHART_THEME[dark ? 'dark' : 'light'].tooltip
export const tickColor = (dark: boolean) => CHART_THEME[dark ? 'dark' : 'light'].tick
export const gridColor = (dark: boolean) => CHART_THEME[dark ? 'dark' : 'light'].grid
