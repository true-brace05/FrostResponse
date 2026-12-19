import { useState, useEffect } from 'react'
import { BrowserRouter, Route, Routes, Link, Outlet, useRoutes } from 'react-router-dom'
import { Snowflake, Wind, Droplet, Leaf, ThermometerSnowflake, AlertCircle, Info, Search, Menu } from 'lucide-react'
import './index.css'

// API service client
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

// Mock weather data that clearly identifies itself
const MOCK_WEATHER = {
  temperature: null,
  humidity: null,
  wind_speed: null,
  precipitation: null,
  frost_risk: null,
  source: 'mock',
  note: 'Weather data not yet available - using mock placeholder',
}

// Mock risk assessment data that clearly identifies itself
const MOCK_RISK = {
  risk_level: null,
  frost_danger: null,
  recommendation: null,
  source: 'mock',
  note: 'Risk assessment not yet available - validated thresholds pending',
}

// Mock advisory data
const MOCK_ADVISORY = {
  title: 'Advisory Not Available',
  body: 'Validated agricultural risk advisories will appear here once the risk engine is implemented.',
  source: 'mock',
  note: 'No real advisory data available in Phase 1',
}

// Real weather data structure (type only)
type WeatherData = {
  temperature: number | null
  humidity: number | null
  wind_speed: number | null
  precipitation: number | null
  frost_risk: 'none' | 'low' | 'moderate' | 'high' | null
  source: 'live' | 'mock' | 'historical' | 'unavailable'
}

// Real risk assessment structure (type only)
type RiskAssessment = {
  risk_level: 'low' | 'moderate' | 'high' | 'critical' | null
  frost_danger: boolean | null
  recommendation: string | null
  source: 'engine' | 'mock' | 'unavailable'
}

function APIClient(endpoint: string, options: RequestInit = {}) {
  const url = new URL(`${API_BASE}${endpoint}`)

  const defaultOptions: RequestInit = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  }

  return fetch(url, defaultOptions)
    .then((response) => {
      if (!response.ok) {
        throw new Error(`API error: ${response.status}`)
      }
      return response.json()
    }
    )
    .catch((error) => {
      console.error('API request failed:', error)
      throw error
    })
}

// Navigation component
function PrimaryLink({ to, children, ...props }: { to: string; children: React.ReactNode; }) {
  return (
    <Link to={to} className="inline-flex items-center gap-2 px-4 py-2 border border-accent text-accent rounded hover:bg-accent/10 transition-colors" {...props}>
      {children}
    </Link>
  )
}

// Layout component
function FrostLayout({ children }: { children: React.ReactNode }) {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-background text-foreground">
        <nav className="border-b border-border bg-background/80 backdrop-blur">
          <div className="max-w-7xl mx-auto flex items-center justify-between px-4 py-3">
            <div className="flex items-center gap-2">
              <div className="h-6 w-6 shrink-0">
                <Snowflake className="h-6 w-6" aria-label="FrostResponse logo" />
              </div>
              <span className="text-sm font-semibold">FrostResponse</span>
            </div>
            <div className="hidden sm:flex items-center gap-6">
              <PrimaryLink to="/dashboard">Dashboard</PrimaryLink>
              <PrimaryLink to="/weather">Weather</PrimaryLink>
              <PrimaryLink to="/risk">Risk Assessment</PrimaryLink>
              <PrimaryLink to="/advisory">Advisory</PrimaryLink>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs text-muted-foreground">
                {import.meta.env.VITE_APP_ENV || 'development'}
              </span>
            </div>
          </div>
        </nav>

        <main className="max-w-7xl mx-auto p-4 sm:p-6">
          {children}
        </main>

        <footer className="border-t border-border mt-8 bg-muted/50 text-xs text-muted-foreground">
          <div className="max-w-7xl mx-auto px-4 py-4">
            <p className="text-center">
              FrostResponse · Rajasthan/Bharatpur Mustard Pilot · Phase 1
            </p>
          </div>
        </footer>
      </div>
    </BrowserRouter>
  )
}

// Weather status badge
function WeatherStatusBadge({ source, note }: { source: string; note: string }) {
  const [isMock, setIsMock] = useState(false)

  useEffect(() => {
    setIsMock(source === 'mock')
  }, [source])

  const badgeClass =
    source === 'mock'
      ? 'bg-muted/30 text-muted border-border'
      : 'bg-success/20 text-success border-success'

  return (
    <span className="inline-flex items-center gap-2 px-2 py-1 rounded text-sm">
      <span
        className={isMock ? 'h-3.5 w-3.5' : 'h-3.5 w-3.5'}
        style={{ color: isMock ? 'currentColor' : 'currentColor' }}
        aria-hidden={true}
      >
        {'•'}
      </span>
      <span className={isMock ? 'font-mono text-mono' : ''}>
        {source === 'mock' ? 'Mock' : 'Live'}
      </span>
      <span className="ml-1 capitalize">{note}</span>
    </span>
  )
}

// Empty state component
function EmptyState({
  title,
  description,
  icon: IconComponent,
  buttonText,
  buttonLink,
}: {
  title: string
  description: string
  IconComponent: React.ComponentType<{ className?: string }>
  buttonText?: string
  buttonLink?: string
}) {
  return (
    <div className="col-span-full text-center py-16 sm:py-24">
      <div className="mx-auto w-24 h-24 sm:w-32 sm:h-32 mb-6">
        <IconComponent className="h-full w-full text-muted" />
      </div>
      <h2 className="text-2xl font-semibold text-foreground mb-3">{title}</h2>
      <p className="text-muted-foreground mb-6">{description}</p>
      {buttonLink && (
        <div>
          <PrimaryLink to={buttonLink} className="inline-flex items-center gap-2">
            {buttonText}
          </PrimaryLink>
        </div>
      )}
    </div>
  )
}

// Dashboard page
function DashboardPage() {
  const [weather, setWeather] = useState<WeatherData>(MOCK_WEATHER)
  const [risk, setRisk] = useState<RiskAssessment>(MOCK_RISK)
  const [advisory] = useState<typeof MOCK_ADVISORY>(MOCK_ADVISORY)

  useEffect(() => {
    async function fetchData() {
      try {
        const weatherData = await APIClient('/weather/status')
        setWeather({
          ...weather,
          ...weatherData,
          source: weatherData.source || 'live',
          note: weatherData.note || 'Live data',
        })
      } catch (error) {
        console.warn('Could not fetch weather data, using mock placeholder')
        setWeather(MOCK_WEATHER)
      }

      try {
        const riskData = await APIClient('/risk/assessment')
        setRisk({
          ...risk,
          ...riskData,
          source: riskData.source || 'engine',
          note: riskData.note || 'Engine data',
        })
      } catch (error) {
        console.warn('Could not fetch risk assessment, using mock placeholder')
        setRisk(MOCK_RISK)
      }
    }

    fetchData()
  }, [])

  return (
    <section className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
      {/* Weather Card */}
      <div className="rounded-xl border-border p-4 sm:p-6">
        <h3 className="text-sm font-medium text-foreground mb-4">Weather Data</h3>
        <div className="space-y-3">
          <div>
            <p className="text-2xl font-bold">
              {weather.temperature !== null ? `${weather.temperature}°C` : '—'}
            </p>
            <p className="text-sm text-muted-foreground">Temperature</p>
            {weather.source === 'mock' && (
              <WeatherStatusBadge source={weather.source} note={weather.note} />
            )}
          </div>
          <div>
            <p className="text-2xl font-bold">
              {weather.humidity !== null ? `${weather.humidity}%` : '—'}
            </p>
            <p className="text-sm text-muted-foreground">Humidity</p>
          </div>
          <div>
            <p className="text-2xl font-bold">
              {weather.wind_speed !== null ? `${weather.wind_speed} m/s` : '—'}
            </p>
            <p className="text-sm text-muted-foreground">Wind Speed</p>
          </div>
          <div>
            <p className="text-2xl font-bold">
              {weather.precipitation !== null ? `${weather.precipitation} mm` : '—'}
            </p>
            <p className="text-sm text-muted-foreground">Precipitation</p>
          </div>
        </div>
      </div>

      {/* Risk Assessment Card */}
      <div className="rounded-xl border-border p-4 sm:p-6">
        <h3 className="text-sm font-medium text-foreground mb-4">Frost Risk Assessment</h3>
        <div className="space-y-3">
          <div>
            <p className="text-2xl font-bold">{risk.risk_level || '—'}</p>
            <p className="text-sm text-muted-foreground">Risk Level</p>
            {risk.source === 'mock' && (
              <WeatherStatusBadge source={risk.source} note={risk.note} />
            )}
          </div>
          <div>
            <p className="text-2xl font-bold">
              {risk.frost_danger !== null ? (risk.frost_danger ? 'Yes' : 'No') : '—'}
            </p>
            <p className="text-sm text-muted-foreground">Frost Danger</p>
          </div>
          <div>
            <p className="text-sm text-foreground">
              {risk.recommendation || 'No recommendation available'}
            </p>
            <p className="text-xs text-muted-foreground">Recommendation</p>
          </div>
        </div>
      </div>

      {/* Advisory Card */}
      <div className="rounded-xl border-border p-4 sm:p-6">
        <h3 className="text-sm font-medium text-foreground mb-4">Advisory</h3>
        <div>
          <p className="text-foreground">{advisory.title}</p>
          <p className="text-sm text-muted-foreground">{advisory.body}</p>
        </div>
        {advisory.source === 'mock' && (
          <p className="text-xs text-muted-foreground mt-2">
            {advisory.note}
          </p>
        )}
      </div>
    </section>
  )
}

// Weather page
function WeatherPage() {
  return (
    <section className="p-4 sm:p-6">
      <h1 className="text-2xl font-semibold text-foreground mb-6">Weather Monitoring</h1>
      <div className="space-y-4">
        <WeatherStatusBadge source="mock" note="Weather data not yet available - using mock placeholder" />
        <p className="text-sm text-muted-foreground">
          Real weather data will be integrated via IMD weather API in future phases.
        </p>
      </div>
    </section>
  )
}

// Risk Assessment page
function RiskPage() {
  return (
    <section className="p-4 sm:p-6">
      <h1 className="text-2xl font-semibold text-foreground mb-6">Risk Assessment</h1>
      <p className="text-sm text-muted-foreground mb-4">
        Validated frost-risk thresholds are not yet available. The deterministic risk
        engine will be implemented in a future phase with independently testable
        agricultural risk rules.
      </p>
      <WeatherStatusBadge source="mock" note="Risk assessment not yet available - validated thresholds pending" />
    </section>
  )
}

// Advisory page
function AdvisoryPage() {
  return (
    <section className="p-4 sm:p-6">
      <h1 className="text-2xl font-semibold text-foreground mb-6">Advisory &amp; Evidence</h1>
      <WeatherStatusBadge source="mock" note="No real advisory data available in Phase 1" />
      <p className="text-sm text-muted-foreground mt-4">
        Agricultural research and advisory evidence will be integrated in future phases.
        All advisories will be traceable to documented research and rule versions.
      </p>
    </section>
  )
}

// Routes
const routes = (
  <Routes>
    <Route path="/" element={<FrostLayout><DashboardPage /></FrostLayout>} />
    <Route path="/weather" element={<FrostLayout><WeatherPage /></FrostLayout>} />
    <Route path="/risk" element={<FrostLayout><RiskPage /></FrostLayout>} />
    <Route path="/advisory" element={<FrostLayout><AdvisoryPage /></FrostLayout>} />
  </Routes>
)

export default function App() {
  return routes
}