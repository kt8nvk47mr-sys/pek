export async function exportTable(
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
  const res = await fetch(url)
  const contentType = res.headers.get('content-type') || ''
  if (!res.ok || contentType.includes('application/json')) {
    const text = await res.text()
    console.error(`Export error: ${text}`)
    return
  }
  const blob = await res.blob()
  const ext = format === 'xlsx' ? '.xlsx' : '.csv'
  const objectUrl = URL.createObjectURL(blob)
  try {
    const a = document.createElement('a')
    a.href = objectUrl
    a.download = `${tableName}${ext}`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
  } finally {
    URL.revokeObjectURL(objectUrl)
  }
}
