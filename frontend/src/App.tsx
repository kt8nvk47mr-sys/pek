import { lazy, Suspense } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import ErrorBoundary from './components/shared/ErrorBoundary'

const Dashboard = lazy(() => import('./components/Dashboard'))
const Chat = lazy(() => import('./components/Chat'))
const Inventory = lazy(() => import('./components/Inventory'))
const Logistics = lazy(() => import('./components/Logistics'))
const Pricing = lazy(() => import('./components/Pricing'))
const Budget = lazy(() => import('./components/Budget'))
const WorldMap = lazy(() => import('./components/WorldMap'))
const Digest = lazy(() => import('./components/Digest'))
const NotFound = lazy(() => import('./components/NotFound'))

function PageLoader() {
  return (
    <div className="flex items-center justify-center h-64">
      <div className="w-6 h-6 border-2 border-neutral-300 dark:border-neutral-600 border-t-neutral-900 dark:border-t-white rounded-full animate-spin" />
    </div>
  )
}

function Page({ children }: { children: React.ReactNode }) {
  return (
    <ErrorBoundary>
      <Suspense fallback={<PageLoader />}>{children}</Suspense>
    </ErrorBoundary>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Page><Dashboard /></Page>} />
          <Route path="chat" element={<Page><Chat /></Page>} />
          <Route path="inventory" element={<Page><Inventory /></Page>} />
          <Route path="logistics" element={<Page><Logistics /></Page>} />
          <Route path="pricing" element={<Page><Pricing /></Page>} />
          <Route path="budget" element={<Page><Budget /></Page>} />
          <Route path="world" element={<Page><WorldMap /></Page>} />
          <Route path="digest" element={<Page><Digest /></Page>} />
          <Route path="*" element={<Page><NotFound /></Page>} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
