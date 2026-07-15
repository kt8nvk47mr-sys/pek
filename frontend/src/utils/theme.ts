export const tooltipStyle = (dark: boolean) => ({
  backgroundColor: dark ? '#1e293b' : 'white',
  border: `1px solid ${dark ? '#334155' : '#e2e8f0'}`,
  borderRadius: '12px',
  boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
  color: dark ? '#e2e8f0' : '#1e293b',
})

export const tickColor = (dark: boolean) => dark ? '#94a3b8' : '#64748b'
export const gridColor = (dark: boolean) => dark ? '#334155' : '#e2e8f0'
