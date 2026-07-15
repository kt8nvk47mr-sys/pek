export function exportTable(
  tableName: string,
  format: 'csv' | 'xlsx' = 'csv',
  params?: Record<string, string>
) {
  const searchParams = new URLSearchParams({ format })
  if (params) {
    Object.entries(params).forEach(([k, v]) => {
      if (v) searchParams.set(k, v)
    })
  }
  const url = `/api/export/${tableName}?${searchParams.toString()}`
  const a = document.createElement('a')
  a.href = url
  a.download = ''
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
}
