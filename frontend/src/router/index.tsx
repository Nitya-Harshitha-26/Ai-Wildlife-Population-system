import { createBrowserRouter, RouterProvider, Navigate } from 'react-router-dom'
import { AppShell } from '@/components/layout/AppShell'
import { NotFound } from '@/pages/NotFound'

// Placeholder routes for future implementation
const Placeholder = () => (
  <div className="flex items-center justify-center h-full">
    <p className="text-muted-foreground">Coming Soon</p>
  </div>
)

export const router = createBrowserRouter([
  {
    path: '/',
    element: <AppShell />,
    children: [
      {
        index: true,
        element: <Navigate to="/dashboard" replace />,
      },
      {
        path: 'dashboard',
        element: <Placeholder />,
      },
      {
        path: 'surveys',
        element: <Placeholder />,
      },
      {
        path: 'sites',
        element: <Placeholder />,
      },
      {
        path: 'devices',
        element: <Placeholder />,
      },
      {
        path: 'observations',
        element: <Placeholder />,
      },
      {
        path: 'media',
        element: <Placeholder />,
      },
      {
        path: 'notifications',
        element: <Placeholder />,
      },
      {
        path: 'settings',
        element: <Placeholder />,
      },
    ],
  },
  {
    path: '/login',
    element: <Placeholder />,
  },
  {
    path: '/register',
    element: <Placeholder />,
  },
  {
    path: '/forgot-password',
    element: <Placeholder />,
  },
  {
    path: '*',
    element: <NotFound />,
  },
])

export const AppRouter = () => {
  return <RouterProvider router={router} />
}
