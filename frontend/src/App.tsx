import { lazy, Suspense } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import ErrorBoundary from './components/shared/ErrorBoundary'
import { AuthProvider } from './context/AuthContext'
import { RoleProvider } from './context/RoleContext'
import ProtectedRoute from './components/ProtectedRoute'

const Dashboard = lazy(() => import('./pages/Dashboard'))
const Chat = lazy(() => import('./pages/Chat'))
const Inventory = lazy(() => import('./pages/Inventory'))
const Logistics = lazy(() => import('./pages/Logistics'))
const Pricing = lazy(() => import('./pages/Pricing'))
const Budget = lazy(() => import('./pages/Budget'))
const WorldMap = lazy(() => import('./pages/WorldMap'))
const Digest = lazy(() => import('./pages/Digest'))
const Reports = lazy(() => import('./pages/Reports'))
const DataQuality = lazy(() => import('./pages/DataQuality'))
const CsvImport = lazy(() => import('./pages/CsvImport'))
const Monitoring = lazy(() => import('./pages/Monitoring'))
const Negotiations = lazy(() => import('./pages/Negotiations'))
const OpponentDetail = lazy(() => import('./pages/OpponentDetail'))
const Training = lazy(() => import('./pages/Training'))
const TrainingHistory = lazy(() => import('./pages/TrainingHistory'))
const TrainingHistoryDetail = lazy(() => import('./pages/TrainingHistoryDetail'))
const Login = lazy(() => import('./pages/Login'))
const NotFound = lazy(() => import('./pages/NotFound'))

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
    <AuthProvider>
      <RoleProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Page><Login /></Page>} />
            <Route path="/" element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }>
              <Route index element={<Page><Dashboard /></Page>} />
              <Route path="chat" element={<Page><Chat /></Page>} />
              <Route path="inventory" element={<Page><Inventory /></Page>} />
              <Route path="logistics" element={<Page><Logistics /></Page>} />
              <Route path="pricing" element={<Page><Pricing /></Page>} />
              <Route path="budget" element={<Page><Budget /></Page>} />
              <Route path="world" element={<Page><WorldMap /></Page>} />
              <Route path="digest" element={<Page><Digest /></Page>} />
              <Route path="reports" element={<Page><Reports /></Page>} />
              <Route path="quality-check" element={<Page><DataQuality /></Page>} />
              <Route path="import" element={<Page><CsvImport /></Page>} />
              <Route path="monitoring" element={<Page><Monitoring /></Page>} />
              <Route path="negotiations" element={<Page><Negotiations /></Page>} />
              <Route path="negotiations/:id" element={<Page><OpponentDetail /></Page>} />
              <Route path="training" element={<Page><Training /></Page>} />
              <Route path="training/history" element={<Page><TrainingHistory /></Page>} />
              <Route path="training/history/:id" element={<Page><TrainingHistoryDetail /></Page>} />
              <Route path="*" element={<Page><NotFound /></Page>} />
            </Route>
          </Routes>
        </BrowserRouter>
      </RoleProvider>
    </AuthProvider>
  )
}
