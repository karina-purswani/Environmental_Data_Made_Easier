import { useState, useRef } from 'react'
import Scene, { SecurityArt } from './components/Scene'
import { Logo, Input, Select, Resource } from './components/UI'
import { locations } from './services/environmentService'
import { UserRound, Settings2, LockKeyhole, Bell, Trash2 } from 'lucide-react'
export const auth = {
  login: 'Welcome Back',
  register: 'Create Your Account',
  'forgot-password': 'Forgot Your Password?',
  'reset-password': 'Reset Your Password',
  'verify-email': 'Verify Your Email',
}
const pending =
  'Account services are not connected. Nothing will be sent or saved.'
function Form({ mode }) {
  const [pass, set] = useState(''),
    [message, alert] = useState('')
  const login = mode === 'login',
    register = mode === 'register',
    verify = mode === 'verify-email',
    change = register || mode === 'reset-password' || mode === 'Security'
  const checks = [
    ['At least 8 characters', pass.length >= 8],
    ['One uppercase letter', /[A-Z]/.test(pass)],
    ['One lowercase letter', /[a-z]/.test(pass)],
    ['One number', /\d/.test(pass)],
  ]
  const score = checks.filter((c) => c[1]).length
  function submit(e) {
    e.preventDefault()
    const fields = new FormData(e.currentTarget)
    alert(
      change && score < 4
        ? 'Meet all password requirements.'
        : change && fields.get('confirm') !== pass
          ? 'Passwords do not match.'
          : pending,
    )
  }
  return (
    <form
      className={register ? 'register' : ''}
      onSubmit={submit}
      onChange={() => alert('')}
    >
      {(register || mode === 'Profile') && (
        <Input label="Full name" pattern=".*\S.*" autoComplete="name" />
      )}
      {!['reset-password', 'Security'].includes(mode) && (
        <Input
          type="email"
          label={verify ? 'Email address to verify' : 'Email address'}
          autoComplete="email"
        />
      )}
      {(login || mode === 'Security') && (
        <Input
          label={login ? 'Password' : 'Current password'}
          type="password"
          autoComplete="current-password"
        />
      )}
      {change && (
        <>
          <Input
            label={register ? 'Password' : 'New password'}
            type="password"
            autoComplete="new-password"
            onChange={(e) => set(e.target.value)}
          />
          <Input
            label="Confirm password"
            type="password"
            autoComplete="new-password"
            name="confirm"
          />
          <div className="full">
            <meter aria-label="Password strength" max="4" value={score} />{' '}
            {pass && ['Weak', 'Weak', 'Fair', 'Good', 'Strong'][score]}
            <div className="row">
              {checks.map(([title, ok]) => (
                <small key={title} className={ok ? 'met' : ''}>
                  {ok ? '✓' : '○'} {title}
                </small>
              ))}
            </div>
          </div>
        </>
      )}
      {login && (
        <div className="row justify-between">
          <label>
            <input type="checkbox" /> Remember me
          </label>
          <a href="/forgot-password">Forgot password?</a>
        </div>
      )}
      {register && (
        <label className="full">
          <input type="checkbox" required /> I agree to the Terms of Use and
          Privacy Policy (pending publication)
        </label>
      )}
      <button className="full">
        {
          {
            login: 'Log In',
            register: 'Create Account',
            'forgot-password': 'Send Reset Link',
            'reset-password': 'Reset Password',
            'verify-email': 'Resend Email',
            Security: 'Change Password',
            Profile: 'Save Changes',
          }[mode]
        }
      </button>
      <small className="full notice" role={message ? 'alert' : 'status'}>
        {message || pending}
      </small>
    </form>
  )
}
export function Auth({ mode }) {
  const split = ['login', 'register'].includes(mode)
  return (
    <main className={'auth ' + mode}>
      <section>
        <div>
          <Logo />
          <h1>{auth[mode]}</h1>
          <p>
            {
              {
                login: 'Log in to access your dashboard and saved preferences.',
                register: 'Save locations and customize your dashboard.',
                'forgot-password':
                  'Enter your email address to request a password reset link.',
                'reset-password':
                  'Create a new, strong password for your account.',
                'verify-email':
                  'Verification pending. Once email service is connected, follow the link in your inbox to verify your address.',
              }[mode]
            }
          </p>
          <Form mode={mode} />
          <p>
            {mode === 'login' ? (
              <>
                New here? <a href="/register">Create an account</a>
              </>
            ) : (
              <a href="/login">← Back to Log In</a>
            )}
          </p>
        </div>
      </section>
      <aside>{split ? <Scene /> : <SecurityArt page={mode} />}</aside>
    </main>
  )
}
export function Account() {
  const [tab, select] = useState('Profile'),
    dialog = useRef()
  return (
    <div className="card settings">
      <nav>
        {Object.entries({
          Profile: UserRound,
          Preferences: Settings2,
          Security: LockKeyhole,
          Notifications: Bell,
          'Delete Account': Trash2,
        }).map(([name, Icon]) => (
          <button
            key={name}
            className={tab === name ? 'active' : ''}
            onClick={() => select(name)}
          >
            <Icon />
            {name}
          </button>
        ))}
      </nav>
      <section>
        <h2>{tab}</h2>
        {tab === 'Profile' && <UserRound className="avatar" />}
        {['Security', 'Profile'].includes(tab) ? (
          <Form key={tab} mode={tab} />
        ) : (
          <p>{pending}</p>
        )}
        {tab === 'Security' && <button disabled>Log Out</button>}
        {tab === 'Preferences' && (
          <>
            <Resource load={locations} empty="No locations available.">
              {(list) => (
                <Preference
                  label="Preferred location"
                  options={Object.fromEntries(
                    list.map((l) => [l.id, l.display_name]),
                  )}
                />
              )}
            </Resource>
            <Preference
              label="Temperature unit"
              options={{ C: 'Celsius', F: 'Fahrenheit' }}
            />
            <button disabled>Save Preferences</button>
          </>
        )}
        {tab === 'Notifications' && (
          <label>
            <input type="checkbox" disabled /> Email updates unavailable
          </label>
        )}
        {tab === 'Delete Account' && (
          <>
            <p>
              Deleting your account would permanently remove your profile and
              saved preferences.
            </p>
            <button
              className="danger"
              onClick={() => dialog.current.showModal()}
            >
              Delete Account
            </button>
            <dialog ref={dialog} aria-label="Delete account">
              <h2>Delete account permanently?</h2>
              <p>{pending}</p>
              <div className="row">
                <button onClick={() => dialog.current.close()}>Cancel</button>
                <button disabled>Confirm deletion</button>
              </div>
            </dialog>
          </>
        )}
      </section>
    </div>
  )
}
function Preference({ label, options }) {
  const [value, set] = useState(Object.keys(options)[0])
  return <Select {...{ label, options, value }} onChange={set} />
}
