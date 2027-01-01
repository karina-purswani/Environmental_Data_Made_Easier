import {
  ArrowRight,
  CloudSun,
  Wind,
  ChartNoAxesCombined,
  ShieldCheck,
  MapPin,
  LayoutDashboard,
  Layers,
  Target,
  Database,
} from 'lucide-react'
import Scene from './components/Scene'
import { Logo } from './components/UI'
export const weather = {
  temperature: 'Temperature',
  relative_humidity: 'Relative humidity',
  wind_speed: 'Wind speed',
  precipitation: 'Precipitation',
}
export const air = {
  pm2_5: 'PM2.5',
  pm10: 'PM10',
  carbon_monoxide: 'Carbon monoxide',
  nitrogen_dioxide: 'Nitrogen dioxide',
  sulphur_dioxide: 'Sulphur dioxide',
  ozone: 'Ozone',
}
const features = [
  [CloudSun, 'Weather Conditions', 'weather'],
  [Wind, 'Air Quality', 'air-quality'],
  [ChartNoAxesCombined, 'Historical Trends', 'history'],
  [ShieldCheck, 'Data Quality', 'data-quality'],
]
function Preview() {
  return (
    <a className="laptop" href="/dashboard" aria-label="Open dashboard">
      <div className="screen" aria-hidden="true">
        <div className="miniNav">
          <b>◢ Environmental</b>
          {[
            [LayoutDashboard, 'Dashboard'],
            ...features,
            [MapPin, 'Locations'],
            [Database, 'Sources'],
          ].map(([Icon, title]) => (
            <span key={title}>
              <Icon />
              {title}
            </span>
          ))}
        </div>
        <div className="mini">
          <header>
            Environmental Overview <small>Illustrative preview</small>
          </header>
          {features.slice(0, 2).map(([Icon, title], i) => (
            <section key={title}>
              <b>
                <Icon />
                {i ? 'Air Quality' : 'Weather'}
              </b>
              <div className="flex justify-between items-center">
                <strong>
                  <Icon color={i ? '#7759cd' : '#e8a400'} />
                  {i ? 'PM2.5' : '°C'}
                </strong>
                <div>
                  {i ? 'PM10' : 'Humidity'}
                  <hr />
                  {i ? 'Ozone' : 'Wind speed'}
                  <hr />
                  {i ? 'NO₂' : 'Precipitation'}
                </div>
              </div>
            </section>
          ))}
          {['Temperature', 'PM2.5'].map((t, i) => (
            <section key={t}>
              <b>{t} trend</b>
              <svg viewBox="0 0 160 65">
                <defs>
                  <linearGradient id={'fill' + i} x2="0" y2="1">
                    <stop stopColor={i ? '#ddd0ff' : '#b8f2be'} />
                    <stop offset="1" stopColor="white" />
                  </linearGradient>
                </defs>
                <path
                  d="M0 15H160M0 30H160M0 45H160M0 60H160"
                  stroke="#e3e9e7"
                />
                <path
                  d={
                    (i
                      ? 'M0 26L12 21 25 25 37 17 50 29 69 32 87 43 103 39 112 42 134 29 145 35 160 22'
                      : 'M0 38L14 33 27 37 44 28 55 32 71 15 85 18 100 30 110 25 126 33 140 22 160 14') +
                    'V65H0'
                  }
                  stroke={i ? '#7843d7' : '#139441'}
                  strokeWidth="2"
                  fill={'url(#fill' + i + ')'}
                />
              </svg>
            </section>
          ))}
        </div>
      </div>
    </a>
  )
}
export function Home() {
  return (
    <div className="home">
      <header className="wrap top">
        <Logo />
        <nav>
          <a href="/">Home</a>
          <a href="#features">Features</a>
          <a href="/about">About</a>
          <a href="#help">Help</a>
        </nav>
        <div className="row">
          <a className="outline" href="/login">
            Log In
          </a>
          <a className="btn" href="/register">
            Create Account
          </a>
        </div>
      </header>
      <main>
        <div className="hero">
          <Scene wide />
          <div className="wrap heroInner">
            <div className="copy">
              <h1>
                Understand Your
                <br />
                Environment, <em>Better.</em>
              </h1>
              <p>
                Explore weather, air quality and environmental trends with
                reliable, transparent and easy-to-understand data.
              </p>
              <div className="row">
                <a className="btn" href="/dashboard">
                  Get Started <ArrowRight />
                </a>
                <a className="outline" href="#help">
                  Learn More
                </a>
              </div>
            </div>
            <Preview />
          </div>
        </div>
        <div id="features" className="wrap features">
          {features.map(([Icon, title, path]) => (
            <a href={'/' + path} key={path}>
              <Icon />
              {title}
              <small>
                {
                  {
                    weather: 'Temperature, humidity & wind',
                    'air-quality': 'PM2.5, PM10 & gases',
                    history: 'Charts & comparisons',
                    'data-quality': 'Validation & sources',
                  }[path]
                }
              </small>
            </a>
          ))}
        </div>
        <section id="help" className="wrap help">
          <h2>How It Works</h2>
          <div className="grid gap-5 md:grid-cols-3">
            {[
              [
                'Choose a location',
                'Search the list of available cities to see local conditions.',
                'locations',
              ],
              [
                'Explore readings',
                'Check weather and pollutant levels alongside their timestamps.',
                'dashboard',
              ],
              [
                'Compare over time',
                'Choose a parameter and date range to explore saved readings.',
                'history',
              ],
            ].map(([title, body, path], i) => (
              <a key={title} href={'/' + path} className="card">
                <strong>0{i + 1}</strong>
                <h3>{title}</h3>
                <p>{body}</p>
              </a>
            ))}
          </div>
        </section>
      </main>
      <footer>
        <div className="wrap">
          <h3>Where the data comes from</h3>
          <p>
            Open-Meteo provides modeled estimates. Local station measurements
            may differ.
          </p>
          <nav>
            <a href="/data-sources">Data Sources</a>
            <a href="/data-quality">Data Quality</a>
            <a href="/about">About</a>
            <a href="/status">System Status</a>
          </nav>
        </div>
      </footer>
    </div>
  )
}
export function About() {
  return (
    <article className="card about">
      <div className="picture">
        <Scene />
      </div>
      <div>
        <h2>Environmental Data Made Easier</h2>
        <p>
          Explore local weather and air quality in one place. See when each
          reading was recorded, where it came from and how it passed validation.
        </p>
        <div className="grid gap-5 md:grid-cols-3">
          {[
            [
              Target,
              'Our Goal',
              'Make environmental information easy to understand.',
            ],
            [
              Layers,
              'Our Data',
              'Open-Meteo models estimate conditions across a geographic area.',
            ],
            [
              ShieldCheck,
              'Our Commitment',
              'Show sources, flag gaps and explain limits.',
            ],
          ].map(([Icon, title, body]) => (
            <div key={title}>
              <Icon />
              <h3>{title}</h3>
              <p>{body}</p>
            </div>
          ))}
        </div>
        <a href="/data-sources">Explore data sources →</a>
      </div>
    </article>
  )
}
export function Sources() {
  return (
    <>
      <p className="notice">
        Open-Meteo supplies modeled estimates, which can differ from physical
        station measurements. Current requests do not automatically create
        historical records.
      </p>
      <div className="columns2">
        {[weather, air].map((params, i) => (
          <article className="card" key={i}>
            <Database />
            <h2>Open-Meteo {i ? 'Air Quality' : 'Weather'}</h2>
            <p>
              {i
                ? 'Atmospheric composition models estimate pollutant concentrations.'
                : 'Forecast models estimate current weather conditions.'}
            </p>
            <p>
              {Object.values(params).join(' · ')}
              {!i && ' · WMO weather code'}
            </p>
            <a
              href={
                'https://open-meteo.com/en/docs' + (i ? '/air-quality-api' : '')
              }
            >
              Open-Meteo documentation ↗
            </a>
            <p>Data by Open-Meteo.com (CC BY 4.0)</p>
          </article>
        ))}
      </div>
    </>
  )
}
