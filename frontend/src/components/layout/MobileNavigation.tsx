import { Link, useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard,
  ClipboardList,
  MapPin,
  Camera,
  Mic,
  Eye,
  Bell,
  User,
} from 'lucide-react'

const navigationItems = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'Surveys', href: '/surveys', icon: ClipboardList },
  { name: 'Sites', href: '/sites', icon: MapPin },
  { name: 'Observations', href: '/observations', icon: Eye },
  { name: 'Notifications', href: '/notifications', icon: Bell },
  { name: 'Profile', href: '/settings', icon: User },
]

export function MobileNavigation() {
  const location = useLocation()

  return (
    <nav className="fixed bottom-0 left-0 right-0 h-16 bg-card border-t border-border flex items-center justify-around px-2 z-50">
      {navigationItems.map((item) => {
        const isActive = location.pathname === item.href
        return (
          <Link
            key={item.name}
            to={item.href}
            className={cn(
              'flex flex-col items-center gap-1 px-3 py-2 rounded-lg transition-all duration-200',
              isActive
                ? 'text-primary'
                : 'text-muted-foreground'
            )}
          >
            <item.icon size={20} className={cn(isActive && 'scale-110')} />
            <span className="text-xs font-medium">{item.name}</span>
          </Link>
        )
      })}
    </nav>
  )
}
