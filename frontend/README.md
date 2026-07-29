# Wildlife Population Intelligence System - Frontend

Production-ready frontend foundation for the Wildlife Population Intelligence System, built with React 19, TypeScript, and modern tooling.

## Tech Stack

- **React 19** - Latest React with concurrent features
- **TypeScript** - Type-safe development
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **React Router v7** - Client-side routing
- **Axios** - HTTP client
- **TanStack Query** - Data fetching and caching
- **React Hook Form** - Form management
- **Zod** - Schema validation
- **Framer Motion** - Animation library
- **Lucide React** - Icon library
- **React Leaflet** - Map components
- **Chart.js** - Charting library
- **TanStack Table** - Headless table component
- **Sonner** - Toast notifications
- **date-fns** - Date utilities
- **shadcn/ui** - UI component primitives

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── layout/         # Layout components (Sidebar, TopNav, etc.)
│   │   ├── ui/             # shadcn/ui components
│   │   ├── LoadingScreen.tsx
│   │   └── ErrorBoundary.tsx
│   ├── context/            # React context providers
│   │   └── ThemeProvider.tsx
│   ├── hooks/              # Custom React hooks
│   │   ├── useBreakpoint.ts
│   │   ├── useLocalStorage.ts
│   │   └── useDebounce.ts
│   ├── lib/                # Utility functions
│   │   ├── utils.ts
│   │   └── api.ts
│   ├── pages/              # Page components
│   │   └── NotFound.tsx
│   ├── router/             # Routing configuration
│   │   └── index.tsx
│   ├── constants/          # Application constants
│   │   ├── roles.ts
│   │   ├── status.ts
│   │   └── api.ts
│   ├── types/              # TypeScript type definitions
│   │   └── index.ts
│   ├── assets/             # Static assets (images, fonts)
│   ├── App.tsx             # Root component
│   ├── main.tsx            # Application entry point
│   └── index.css           # Global styles
├── public/                 # Public assets
├── .env.example           # Environment variables template
├── .gitignore
├── index.html
├── package.json
├── tsconfig.json
├── tsconfig.node.json
├── vite.config.ts
├── tailwind.config.ts
├── postcss.config.js
└── README.md
```

## Setup Instructions

### Prerequisites

- Node.js 18+ and npm

### Installation

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start development server**
   ```bash
   npm run dev
   ```

The application will be available at `http://localhost:3000`

### Build for Production

```bash
npm run build
```

The optimized production build will be in the `dist` directory.

### Preview Production Build

```bash
npm run preview
```

## Architecture

The frontend follows a component-based architecture with clear separation of concerns:

### Layer Structure

1. **Presentation Layer** (`src/components/`) - UI components and layouts
2. **State Management** (`src/context/`) - Global state with React Context
3. **Data Layer** (`src/lib/api.ts`) - API client with Axios
4. **Routing** (`src/router/`) - Application routing with React Router
5. **Utilities** (`src/lib/utils.ts`) - Helper functions
6. **Hooks** (`src/hooks/`) - Custom React hooks for common patterns

### Key Features

- **Theme System**: Light and dark mode with system preference detection
- **Responsive Layout**: Mobile-first design with breakpoint-based components
- **Error Handling**: Global error boundary with user-friendly error screens
- **Loading States**: Loading screen and skeleton components
- **API Integration**: Configured Axios client with interceptors and error handling
- **Data Fetching**: TanStack Query for server state management
- **Animations**: Framer Motion for smooth transitions
- **Type Safety**: Full TypeScript coverage
- **Accessibility**: WCAG 2.1 AA compliant design

## Design System

### Color Palette

Nature-inspired color palette reflecting the wildlife conservation theme:

- **Primary**: Forest Green (#22c55e) - Represents nature and environment
- **Secondary**: Ocean Blue (#3b82f6) - Represents water and sky
- **Accent**: Amber (#f97316) - For alerts and warnings
- **Earth**: Neutral grays for backgrounds and text

### Typography

- **Font Family**: Inter (system-ui fallback)
- **Font Sizes**: Modular scale from 12px to 32px
- **Font Weights**: Regular (400), Medium (500), Semibold (600), Bold (700)

### Spacing

- **Base Unit**: 4px
- **Scale**: 4px, 8px, 16px, 24px, 32px, 48px, 64px

### Components

The foundation includes base UI components structure ready for shadcn/ui integration.

## API Integration

The API client (`src/lib/api.ts`) provides:

- Axios instance with base URL configuration
- Request/response interceptors
- Automatic error handling with toast notifications
- Authentication token management (for future use)
- Type-safe API methods (get, post, put, patch, delete)

## State Management

- **Theme Context**: Manages light/dark mode preference
- **React Query**: Manages server state (API data)
- **Local Storage Hooks**: Persist user preferences

## Routing

React Router v7 configuration with:
- Protected routes (to be implemented with authentication)
- Public routes (login, register, forgot password)
- 404 page for unmatched routes
- Nested routes with layout components

## Development Tools

### Code Quality

```bash
# Linting
npm run lint

# Type checking
npm run type-check
```

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript type checking

## Future Implementation

The foundation is ready for implementing:

1. **Authentication Module** - Login, register, logout, password reset
2. **Dashboard** - Role-specific dashboards with charts and statistics
3. **Survey Management** - CRUD operations for wildlife surveys
4. **Monitoring Sites** - Site management with map integration
5. **Device Management** - Camera traps and audio sensors
6. **Observations** - Wildlife observation recording
7. **Media Management** - Image gallery and audio library
8. **Notifications** - Real-time notification system
9. **Settings** - User preferences and account management

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

[Your License Here]
