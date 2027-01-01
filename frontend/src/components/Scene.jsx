import { useId } from 'react'
import { ShieldCheck, MailCheck, MailOpen, LockKeyhole } from 'lucide-react'

export function SecurityArt({ page }) {
  const Icon =
    page === 'reset-password'
      ? ShieldCheck
      : page === 'verify-email'
        ? MailCheck
        : MailOpen
  return (
    <div className="securityArt">
      <Icon size={170} strokeWidth={1.1} />
      {Icon === MailOpen && <LockKeyhole size={38} />}
    </div>
  )
}

export default function Scene({ wide = false }) {
  const id = useId()
  const paint = (name) => 'url(#' + id + name + ')'
  function tree(x, y, s, i) {
    return (
      <g key={i} transform={'translate(' + x + ' ' + y + ') scale(' + s + ')'}>
        <path
          d="M0 -37C-66 -35 -70 -98 -47 -125Q-53 -159 -28 -173Q0 -263 30 -171Q56 -159 47 -124C74 -88 51 -32 0 -37"
          fill={paint(i % 2 ? 'leaf' : 'pine')}
        />
        <path
          d="M0 0V-156M0 -60L-32 -101M0 -85L30 -120M0 -114L-18 -138"
          fill="none"
          stroke="#114f34"
          strokeWidth="4"
          strokeLinecap="round"
        />
      </g>
    )
  }
  return (
    <svg
      aria-hidden="true"
      className="scene"
      viewBox={wide ? '0 0 1600 680' : '900 0 700 680'}
      preserveAspectRatio={wide ? 'none' : 'xMidYMid slice'}
    >
      <defs>
        {[
          ['sky', '#dcf5ef', '#ffffed'],
          ['sun', '#ffe898', '#ffffea'],
          ['far', '#95d9a5', '#e0f8d2'],
          ['hill', '#a2df74', '#49aa56'],
          ['field', '#d8f990', '#88d64f'],
          ['near', '#78c348', '#188044'],
          ['leaf', '#81ce38', '#148337'],
          ['pine', '#45bd56', '#046134'],
          ['river', '#fff', '#79ded7'],
        ].map(([n, a, b]) => (
          <linearGradient
            key={n}
            id={id + n}
            x2={n === 'near' ? '.7' : '0'}
            y2="1"
          >
            <stop stopColor={a} />
            <stop offset="1" stopColor={b} />
          </linearGradient>
        ))}
        <path
          id={id + 'cloud'}
          d="M0 0Q-6 -27 32 -25C45 -69 114 -77 129 -29Q159 -33 165 -14Q191 -15 188 0Z"
        />
      </defs>
      <rect width="1600" height="680" fill={paint('sky')} />
      <circle cx="1300" cy="196" r="91" fill={paint('sun')} />
      {[
        [78, 112, 0.8],
        [660, 192, 0.65],
        [963, 106, 0.81],
        [1400, 75, 0.9],
      ].map(([x, y, s]) => (
        <use
          key={x}
          href={'#' + id + 'cloud'}
          transform={'translate(' + x + ' ' + y + ') scale(' + s + ')'}
          fill="white"
          opacity=".87"
        />
      ))}
      <path
        d="M0 287Q110 205 330 364T808 309C1050 55 1104 330 1322 260Q1500 190 1600 270V680H0"
        fill={paint('far')}
      />
      <g fill="#83cc99">
        {[58, 92, 71, 120, 38, 90, 147, 102, 58, 86, 43].map((h, i) => (
          <g
            key={i}
            transform={'translate(' + (1140 + i * 27) + ' ' + (394 - h) + ')'}
          >
            <rect width="28" height={h} />
            <path fill="#ade2b7" d="M4 6h5v25H4zM14 6h5v25h-5z" />
          </g>
        ))}
      </g>
      <path
        d="M0 390Q110 285 330 436T803 410Q1000 295 1200 368T1600 290V680H0"
        fill="#77c878"
      />
      {Array.from({ length: 42 }, (_, i) =>
        tree(
          720 + i * 23,
          440 + 25 * Math.sin(i / 4),
          0.16 + 0.23 * Math.cos(i) ** 2,
          i,
        ),
      )}
      <path
        fill={paint('hill')}
        d="M0 332Q112 360 222 439T655 483Q869 350 1060 414T1600 370V680H0"
      />
      <path
        fill={paint('field')}
        d="M0 465Q300 546 600 539C1050 552 1240 455 1600 366V680H0"
      />
      <path
        fill={paint('river')}
        d="M1200 468C1520 516 870 524 1182 680H1460C932 536 1550 520 1200 468"
      />
      {[
        [30, 463, 0.99],
        [93, 468, 0.67],
        [169, 477, 0.32],
        [972, 468, 0.89],
        [1044, 475, 0.59],
        [1476, 444, 0.63],
        [1530, 461, 1.32],
      ].map((v, i) => tree(...v, i))}
      <path
        fill={paint('near')}
        d="M0 423C275 414 498 678 885 542Q1060 499 1240 680H0M1600 485Q1440 523 1260 680H1600"
      />
      {[0, 68, 926, 995, 1510, 1570].map((x) => (
        <g key={x} transform={'translate(' + x + ' 690)'}>
          {[-66, -36, -10, 18, 49, 79].map((a, i) => (
            <ellipse
              key={a}
              cy={-42 - (i % 3) * 8}
              rx="21"
              ry="62"
              fill={i % 2 ? '#09673b' : '#128146'}
              transform={'rotate(' + a + ')'}
            />
          ))}
        </g>
      ))}
    </svg>
  )
}
