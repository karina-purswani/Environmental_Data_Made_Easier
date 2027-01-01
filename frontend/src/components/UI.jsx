import { useEffect, useState } from 'react'
import { Eye, EyeOff, Mail, UserRound, LockKeyhole } from 'lucide-react'
export function Logo() {
  return (
    <a href="/" className="logo">
      <svg width="43" height="46" viewBox="0 0 44 46" aria-hidden="true">
        <path
          fill="currentColor"
          d="M5 44C-6 5 22 11 41 1Q44 38 11 38Q17 26 32 14Q11 25 5 44"
        />
      </svg>
      <span>
        Environmental
        <br />
        <strong>Data Made Easier</strong>
      </span>
    </a>
  )
}
export function Input({ label, type = 'text', ...props }) {
  const [show, toggle] = useState(false),
    password = type === 'password',
    Icon = password ? LockKeyhole : type === 'email' ? Mail : UserRound
  return (
    <label>
      {label}
      <span className="field">
        <Icon />
        <input required type={show ? 'text' : type} {...props} />
        {password && (
          <button
            type="button"
            aria-label={show ? 'Hide password' : 'Show password'}
            onClick={() => toggle(!show)}
          >
            {show ? <EyeOff /> : <Eye />}
          </button>
        )}
      </span>
    </label>
  )
}
export function Select({ label, options, value, onChange }) {
  return (
    <label>
      {label}
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {Object.entries(options).map(([v, l]) => (
          <option key={v} value={v}>
            {l}
          </option>
        ))}
      </select>
    </label>
  )
}
export function Badge({ status }) {
  return (
    <span className={'badge ' + status}>
      {{
        green: 'Green · Usable',
        yellow: 'Yellow · Use with caution',
        red: 'Red · Not for use',
      }[status] || 'Quality unavailable'}
    </span>
  )
}
function Toast({ error }) {
  const [visible, show] = useState(true)
  useEffect(() => {
    const timer = setTimeout(() => show(false), 3500)
    return () => clearTimeout(timer)
  }, [])
  return (
    visible && (
      <div className="toast" role={error ? 'alert' : 'status'}>
        {error ? 'Request failed. Please retry.' : 'Connection restored.'}
      </div>
    )
  )
}
export function Resource({
  load,
  children,
  empty = 'No saved readings for this selection.',
}) {
  const [state, set] = useState({}),
    [attempt, retry] = useState(0)
  useEffect(() => {
    const c = new AbortController()
    load(c.signal)
      .then((data) => {
        if (!c.signal.aborted) set({ data })
      })
      .catch((error) => {
        if (!c.signal.aborted) set({ error })
      })
    return () => c.abort()
  }, [attempt, load])
  if (state.error)
    return (
      <div className="notice" role="alert">
        {attempt > 0 && <Toast error />}
        {[401, 403].includes(state.error.status)
          ? 'Access denied.'
          : state.error.message}{' '}
        <button
          className="outline"
          onClick={() => {
            set({})
            retry(attempt + 1)
          }}
        >
          Retry
        </button>
      </div>
    )
  if (state.data === undefined)
    return (
      <div className="skeleton animate-pulse" role="status">
        Loading…
      </div>
    )
  return (
    <>
      {attempt > 0 && <Toast />}
      {!state.data || state.data.length === 0 ? (
        <div className="notice">{empty}</div>
      ) : (
        children(state.data)
      )}
    </>
  )
}
