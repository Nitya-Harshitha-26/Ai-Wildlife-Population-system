import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { TopNavigation } from './TopNavigation'
import { MobileNavigation } from './MobileNavigation'
import { useBreakpoint } from '@/hooks/useBreakpoint'

export function AppShell() {
  const isMobile = useBreakpoint('md')

  return (
    <div className="min-h-screen bg-background">
      {!isMobile && <Sidebar />}
      <div className={!isMobile ? 'ml-64' : ''}>
        <TopNavigation />
        <main className="min-h-[calc(100vh-64px)]">
          <Outlet />
        </main>
      </div>
      {isMobile && <MobileNavigation />}
    </div>
  )
}
