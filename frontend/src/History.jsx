import { useEffect, useRef, useState } from 'react'
import Chart from 'chart.js/auto'
import { Badge, Resource, Select } from './components/UI'
import { pages } from './services/environmentService'
import { air, weather } from './Public'
const params = { ...weather, ...air }
export const time = (t) => (t ? new Date(t).toLocaleString() : 'Unavailable')
const date = (days) =>
  new Date(Date.now() - days * 86400000).toISOString().slice(0, 10)
function TrendChart({ records }) {
  const canvas = useRef()
  const valid = records.filter(
    (r) =>
      r.value != null &&
      r.value !== '' &&
      Number.isFinite(+r.value) &&
      r.quality_status !== 'red',
  )
  const first = valid[0],
    last = valid.at(-1)
  const compatible =
    first &&
    first.unit &&
    valid.every(
      (r) =>
        r.unit === first.unit &&
        r.location.id === first.location.id &&
        r.parameter.code === first.parameter.code &&
        r.data_source.slug === first.data_source.slug &&
        r.interval_seconds === first.interval_seconds &&
        r.data_origin === first.data_origin,
    )
  const chartable = compatible && last.recorded_at !== first.recorded_at
  useEffect(() => {
    if (!chartable) return
    const color = first.parameter.code in air ? '#7c3aed' : '#129450'
    const chart = new Chart(canvas.current, {
      type: 'line',
      data: {
        datasets: [
          {
            label: first.parameter.display_name + ' (' + first.unit + ')',
            data: valid.map((r) => ({
              x: Date.parse(r.recorded_at),
              y: +r.value,
            })),
            borderColor: color,
            backgroundColor: color + '18',
            fill: true,
            pointRadius: 2,
            borderWidth: 2,
          },
        ],
      },
      options: {
        animation: false,
        maintainAspectRatio: false,
        scales: {
          x: {
            type: 'linear',
            min: Date.parse(first.recorded_at),
            max: Date.parse(last.recorded_at),
            ticks: {
              maxTicksLimit: 5,
              callback: (v) =>
                new Date(v).toLocaleString(undefined, {
                  day: 'numeric',
                  month: 'short',
                  hour: '2-digit',
                  minute: '2-digit',
                }),
            },
          },
        },
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { title: (items) => time(items[0].parsed.x) } },
        },
      },
    })
    return () => chart.destroy()
  }, [records, chartable])
  if (!compatible)
    return (
      <p>
        No compatible usable readings. Comparisons require matching units,
        sources and intervals.
      </p>
    )
  const values = valid.map((r) => +r.value),
    format = (v) => Number(v.toFixed(3)) + ' ' + first.unit
  return (
    <>
      <p>
        {first.location.display_name} · {first.data_source.name} ·{' '}
        {first.data_origin}
      </p>
      <div className="row stats">
        {Object.entries({
          Average: values.reduce((a, b) => a + b, 0) / values.length,
          Minimum: Math.min(...values),
          Maximum: Math.max(...values),
        }).map(([k, v]) => (
          <div key={k}>
            {k}
            <strong>{format(v)}</strong>
          </div>
        ))}
      </div>
      {chartable ? (
        <>
          <div className="plot">
            <canvas
              ref={canvas}
              aria-label={first.parameter.display_name + ' trend'}
              role="img"
            />
          </div>
          <small>
            Change from {time(first.recorded_at)} to {time(last.recorded_at)} ·{' '}
            {format(last.value - first.value)}
          </small>
        </>
      ) : (
        <p>Two distinct observation times are needed for a trend.</p>
      )}
    </>
  )
}
export function Table({ rows }) {
  const [page, set] = useState(0)
  return (
    <div className="card">
      <div className="overflow-x-auto">
        <table>
          <thead>
            <tr>
              {[
                'Recorded',
                'Parameter',
                'Value',
                'Quality',
                'Source / origin',
                'Retrieved',
              ].map((t) => (
                <th key={t}>{t}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.slice(page * 10, page * 10 + 10).map((r) => (
              <tr key={r.id}>
                <td>{time(r.recorded_at)}</td>
                <td>{r.parameter.display_name}</td>
                <td>
                  {r.value ?? 'Unavailable'} {r.unit}
                </td>
                <td>
                  <Badge status={r.quality_status} />
                </td>
                <td>
                  {r.data_source.name} · {r.data_origin}
                </td>
                <td>{time(r.fetched_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length > 10 && (
        <div className="row">
          <button disabled={!page} onClick={() => set(page - 1)}>
            Previous
          </button>
          {page + 1} / {Math.ceil(rows.length / 10)}
          <button
            disabled={(page + 1) * 10 >= rows.length}
            onClick={() => set(page + 1)}
          >
            Next
          </button>
        </div>
      )}
    </div>
  )
}
export default function History({ location, page }) {
  const detailed = page === 'history'
  const [parameter, choose] = useState('temperature'),
    [quality, setQuality] = useState(''),
    [start, from] = useState(date(6)),
    [end, to] = useState(date(0))
  const codes = detailed
    ? [parameter]
    : page === 'weather'
      ? Object.keys(weather)
      : page === 'air-quality'
        ? Object.keys(air)
        : ['temperature', 'pm2_5']
  return (
    <>
      <div className="row filters">
        {detailed && (
          <>
            <Select
              label="Parameter"
              options={params}
              value={parameter}
              onChange={choose}
            />
            <Select
              label="Quality"
              options={{
                '': 'Green & yellow',
                green: 'Green',
                yellow: 'Yellow',
                red: 'Red (excluded from analysis)',
              }}
              value={quality}
              onChange={setQuality}
            />
          </>
        )}
        <label>
          From (UTC)
          <input
            type="date"
            value={start}
            onChange={(e) => from(e.target.value)}
          />
        </label>
        <label>
          Through (UTC)
          <input type="date" value={end} onChange={(e) => to(e.target.value)} />
        </label>
        {[7, 30].map((n) => (
          <button
            key={n}
            className="outline"
            onClick={() => {
              from(date(n - 1))
              to(date(0))
            }}
          >
            {n} days
          </button>
        ))}
      </div>
      {!start || !end || start > end ? (
        <p role="alert">Select a valid date range.</p>
      ) : (
        <div className={detailed ? 'stack' : 'columns2'}>
          {codes.map((code) => (
            <div
              key={[location, code, start, end, quality].join()}
              className="card"
            >
              <h3>{params[code]} trend</h3>
              <Resource
                load={(signal) =>
                  pages(
                    detailed ? 'readings' : 'readings/history',
                    {
                      location,
                      parameter: code,
                      start_date: start,
                      end_date: end,
                      ...(quality && { quality_status: quality }),
                    },
                    signal,
                  )
                }
              >
                {(rows) => (
                  <>
                    <TrendChart
                      records={detailed ? [...rows].reverse() : rows}
                    />
                    {detailed && <Table rows={rows} />}
                  </>
                )}
              </Resource>
            </div>
          ))}
        </div>
      )}
    </>
  )
}
