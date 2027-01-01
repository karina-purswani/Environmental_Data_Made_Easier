import { useState, useEffect } from 'react'
import {
  LayoutDashboard,
  CloudSun,
  Wind,
  MapPin,
  ChartNoAxesCombined,
  ShieldCheck,
  Database,
  Info,
  UserRound,
  Menu,
  ChevronDown,
  X,
} from 'lucide-react'
import Health from './Health'
import { Logo } from './components/UI'
import { Home, About, Sources } from './Public'
import { Auth, auth, Account } from './Auth'
import Environment from './Environment'
const routes = {
  dashboard: ['Dashboard', LayoutDashboard],
  weather: ['Weather', CloudSun],
  'air-quality': ['Air Quality', Wind],
  locations: ['Locations', MapPin],
  history: ['Historical Readings', ChartNoAxesCombined],
  'data-quality': ['Data Quality', ShieldCheck],
  'data-sources': ['Data Sources', Database],
  about: ['About', Info],
  account: ['Account Settings', UserRound],
}
function DashboardLayout({ page, children }) {
  const [collapsed, toggle] = useState(false),
    [drawer, open] = useState(false)
  useEffect(() => {
    function escape(e) {
      if (e.key === 'Escape') open(false)
    }
    window.addEventListener('keydown', escape)
    return () => window.removeEventListener('keydown', escape)
  }, [])
  return (
    <div
      className={
        'shell ' + (collapsed ? 'collapsed ' : '') + (drawer ? 'opened' : '')
      }
    >
      {drawer && (
        <button
          className="veil"
          aria-label="Dismiss menu"
          onClick={() => open(false)}
        />
      )}
      <aside>
        <button
          className="mobile"
          onClick={() => open(false)}
          aria-label="Close navigation"
        >
          <X />
        </button>
        <Logo />
        <nav>
          {Object.entries(routes).map(([path, [title, Icon]]) => (
            <a
              aria-current={page === path ? 'page' : undefined}
              key={path}
              href={'/' + path}
              title={title}
            >
              <Icon />
              <span>{title}</span>
            </a>
          ))}
        </nav>
      </aside>
      <main>
        <header className="row">
          <button
            aria-label="Toggle sidebar"
            className="desktop"
            onClick={() => toggle(!collapsed)}
          >
            <Menu />
          </button>
          <button
            aria-label="Open navigation"
            className="mobile"
            onClick={() => open(true)}
          >
            <Menu />
          </button>
          <div className="crumb">
            <a href="/">Home</a> / {routes[page][0]}
          </div>
          <details>
            <summary>
              <UserRound className="avatar" />
              Guest <ChevronDown />
            </summary>
            <nav className="card">
              <a href="/account">Account Settings</a>
              <a href="/login">Log In</a>
              <a href="/register">Create Account</a>
            </nav>
          </details>
        </header>
        <div className="content stack">
          <h1>
            {page === 'dashboard'
              ? 'Environmental Overview'
              : page === 'about'
                ? 'About the Platform'
                : routes[page][0]}
          </h1>
          {children}
        </div>
      </main>
    </div>
  )
}
export default function App() {
  const page = location.pathname.slice(1).replace(/\/$/, '')
  if (!page) return <Home />
  if (page === 'status')
    return (
      <>
        <a className="btn" href="/">
          Return home
        </a>
        <Health />
      </>
    )
  if (Object.hasOwn(auth, page)) return <Auth mode={page} />
  if (!Object.hasOwn(routes, page))
    return (
      <main className="wrap help">
        <Logo />
        <h1>404 · Page not found</h1>
        <a href="/">Return home</a>
      </main>
    )
  return (
    <DashboardLayout page={page}>
      {{ account: <Account />, about: <About />, 'data-sources': <Sources /> }[
        page
      ] || <Environment page={page} />}
    </DashboardLayout>
  )
}
