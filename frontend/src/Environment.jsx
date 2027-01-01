import { useState } from 'react'
import { CloudSun, Wind, RefreshCw } from 'lucide-react'
import { Badge, Resource, Select } from './components/UI'
import {
  locations,
  latest,
  fetchCurrentWeather,
  fetchCurrentAirQuality,
} from './services/environmentService'
import { air, weather } from './Public'
import History, { Table, time } from './History'
import Scene from './components/Scene'
function Current({ place, pollution }) {
  const Icon = pollution ? Wind : CloudSun,
    request = pollution ? fetchCurrentAirQuality : fetchCurrentWeather
  return (
    <section className="card">
      <h2>
        <Icon />
        {pollution ? 'Air Quality' : 'Weather'}
      </h2>
      <Resource
        load={(signal) => request(place.latitude, place.longitude, { signal })}
        empty="Current readings unavailable."
      >
        {(data) => (
          <>
            <div className="row justify-between">
              <strong>{place.display_name}</strong>
              <Badge status={data.data_quality?.status} />
            </div>
            {data.data_quality?.status === 'red' ? (
              <p>These readings failed validation and cannot be used.</p>
            ) : (
              <div className="metrics">
                {Object.entries(pollution ? air : weather).map(
                  ([key, name]) => {
                    const reading = data.readings?.[key]
                    return (
                      <article key={key}>
                        {name}
                        <strong>
                          {reading?.value == null || !reading.unit
                            ? 'Unavailable'
                            : reading.value + ' ' + reading.unit}
                        </strong>
                      </article>
                    )
                  },
                )}
              </div>
            )}
            {pollution && (
              <small>AQI and health categories are unavailable.</small>
            )}
            <p>
              {data.source} · {data.data_origin_note}
            </p>
            <small>
              Observed {time(data.observed_at)}
              <br />
              Retrieved {time(data.fetched_at)} · {data.attribution}
            </small>
          </>
        )}
      </Resource>
    </section>
  )
}
function Explorer({ list, place, choose }) {
  const [query, set] = useState('')
  const matches = list.filter((l) =>
    l.display_name.toLowerCase().includes(query.toLowerCase().trim()),
  )
  return (
    <section className="card">
      <label>
        Search locations
        <input
          type="search"
          value={query}
          onChange={(e) => set(e.target.value)}
        />
      </label>
      <div className="row my-4 max-h-48 overflow-auto">
        {matches.map((l) => (
          <button
            className={l === place ? '' : 'outline'}
            key={l.id}
            onClick={() => choose(String(l.id))}
          >
            {l.display_name}
          </button>
        ))}
        {!matches.length && 'No matching locations.'}
      </div>
      <h3>{place.display_name}</h3>Latitude {place.latitude} · Longitude{' '}
      {place.longitude}
    </section>
  )
}
function Quality() {
  return (
    <>
      <p>
        Quality describes the reliability of a record. A green label can
        accompany high pollution. The backend checks freshness, completeness and
        validity together and does not publish individual scores.
      </p>
      <div className="grid md:grid-cols-3 gap-4">
        {Object.entries({
          green: 'Passed all implemented checks.',
          yellow:
            'Warnings such as missing optional values or uncertain timestamps.',
          red: 'Failed validation or could not be verified. Excluded from comparisons.',
        }).map(([key, text]) => (
          <div key={key} className="card">
            <Badge status={key} />
            <p>{text}</p>
          </div>
        ))}
      </div>
    </>
  )
}
function Readings({ list, page }) {
  const [id, set] = useState(() => sessionStorage.getItem('place')),
    [version, refresh] = useState(0)
  const place = list.find((l) => String(l.id) === id) || list[0]
  function choose(v) {
    sessionStorage.setItem('place', v)
    set(v)
  }
  return (
    <>
      <div className="row filters">
        <Select
          label="Location"
          value={place.id}
          options={Object.fromEntries(list.map((l) => [l.id, l.display_name]))}
          onChange={choose}
        />
        <button onClick={() => refresh(version + 1)}>
          <RefreshCw />
          Refresh
        </button>
      </div>
      {page === 'locations' && <Explorer {...{ list, place, choose }} />}
      <div className="stack" key={place.id + '-' + version}>
        {page !== 'history' && (
          <div
            className={
              ['weather', 'air-quality'].includes(page) ? 'stack' : 'columns2'
            }
          >
            {page !== 'air-quality' && <Current place={place} />}
            {page !== 'weather' && <Current place={place} pollution />}
          </div>
        )}
        {page === 'data-quality' ? (
          <>
            <h2>Latest saved readings · Green and yellow</h2>
            <Resource load={(signal) => latest(place.id, signal)}>
              {(rows) => <Table rows={rows} />}
            </Resource>
          </>
        ) : (
          page !== 'locations' && (
            <>
              <h2>Stored readings</h2>
              <History location={place.id} page={page} />
            </>
          )
        )}
      </div>
    </>
  )
}
export default function Environment({ page }) {
  return (
    <>
      {page === 'data-quality' && <Quality />}
      <Resource
        load={locations}
        empty={
          <div className="card about">
            <div className="picture">
              <Scene />
            </div>
            <div>
              <h2>No active locations yet</h2>
              <p>
                Readings will appear here once a location is added and marked
                active in Django Admin.
              </p>
              <div className="row">
                <button onClick={() => window.location.reload()}>
                  <RefreshCw />
                  Check again
                </button>
                <a href="/data-sources">Explore data sources →</a>
              </div>
            </div>
          </div>
        }
      >
        {(list) => <Readings {...{ list, page }} />}
      </Resource>
      <p>
        Open-Meteo provides modeled estimates. Conditions at individual stations
        may differ. <a href="/data-sources">Data sources</a>
      </p>
    </>
  )
}
