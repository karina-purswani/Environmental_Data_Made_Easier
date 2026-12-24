# Development Phases and GitHub Delivery Plan
## Environmental Awareness Web App

This plan supports module-wise implementation, review and demonstration to the project guide. Branches are created as work begins; they do not all need to exist on day one.

---

## 1. Branch strategy

- `main`: stable, tested, guide-demo-ready releases only.
- `develop`: integration branch for completed phase work.
- `phase-XX-*`: phase/module branches created from `develop`.
- Optional short-lived task branches may be created from the relevant phase branch for parallel work.

**Typical flow:**

```text
main
  └── develop
        ├── phase-01-project-setup
        ├── phase-02-data-collection
        ├── phase-03-data-validation
        ├── phase-04-database
        ├── phase-05-dashboard
        ├── phase-06-interactive-map
        ├── phase-07-citizen-observations
        ├── phase-08-admin-panel
        ├── phase-09-explanations-recommendations
        └── phase-10-campaigns-chatbot-final-integration
```

For each phase:
1. Update local `develop`.
2. Create the phase branch from `develop`.
3. Implement only the agreed phase scope.
4. Test and update its report/screenshots.
5. Push the phase branch.
6. Open a Pull Request into `develop`.
7. Review and test the integrated result.
8. Merge into `develop`.
9. When a guide-ready milestone is approved, merge the tested `develop` state into `main` and create a GitHub release/tag.

Do not merge every phase directly into `main` if integration is not yet tested. If the guide needs a demonstration between phases, create a release from the latest stable `main` and clearly document which modules are included.

## 2. Proposed phases

### Phase 01 — Project setup and foundation
**Branch:** `phase-01-project-setup`

Deliverables:
- GitHub repository and branch protection/team permissions as appropriate.
- Frontend React/Vite skeleton.
- Backend Django/DRF skeleton.
- PostgreSQL installed and local database connection configured.
- Environment variable examples and `.gitignore`.
- Basic frontend-to-backend health check.
- Initial README and architecture documentation.

Guide demo: application skeleton and successful backend/database connection.

### Phase 02 — Environmental data collection
**Branch:** `phase-02-data-collection`

Deliverables:
- Research and select the first environmental API/dataset.
- Record provider attribution, terms, coverage, units and update frequency.
- Backend service to fetch and normalize selected data.
- Handle provider errors, missing fields and delayed data.
- Clearly identify modeled, forecast or measured data.

Guide demo: fetch and display a sample of source data through the backend.

### Phase 03 — Data validation and quality checking
**Branch:** `phase-03-data-validation`

Deliverables:
- Required-field checks.
- Data type, unit and reasonable-range checks.
- Location and timestamp checks.
- Green/yellow/red data-quality status.
- Validation notes/reasons.
- Tests for valid and invalid records.

Guide demo: show accepted, review-needed and rejected examples.

### Phase 04 — Database and storage
**Branch:** `phase-04-database`

Deliverables:
- PostgreSQL schema through Django models.
- Migrations.
- Store locations, parameters, sources and environmental readings.
- Store timestamps, units, origin and quality status.
- Basic query/filter support.
- Safe sample/seed data where useful.

Guide demo: show records saved and retrieved from PostgreSQL.

### Phase 05 — Environmental dashboard and comparison
**Branch:** `phase-05-dashboard`

Deliverables:
- Location selection.
- Dashboard cards for available readings.
- Units, source and timestamps.
- Charts for stored historical records.
- Same-location/same-parameter comparison when compatible historical data exists.
- Useful empty/loading/error states.

Guide demo: view a location's readings and an available trend/comparison.

### Phase 06 — Interactive environmental map
**Branch:** `phase-06-interactive-map`

Deliverables:
- Leaflet map.
- Markers for geographically tagged records.
- Marker details with parameter, value, time, source and quality status.
- Clear legend.
- Filters if required by the agreed MVP.

Guide demo: select a marker and inspect its reading details.

### Phase 07 — Citizen observations
**Branch:** `phase-07-citizen-observations`

Deliverables:
- Observation form: parameter, value, location, comment and optional photograph.
- Backend validation.
- Citizen-submitted source label.
- Submission status and basic listing.
- Clear distinction from API/official measurements.

Guide demo: submit an observation and view its review/quality status.

### Phase 08 — Admin panel and moderation
**Branch:** `phase-08-admin-panel`

Deliverables:
- Admin access and permissions.
- Review citizen submissions.
- Approve, reject or flag submissions according to agreed workflow.
- Manage relevant data-source/configuration records where appropriate.
- Basic audit-friendly status information.

Guide demo: admin reviews a submitted observation.

### Phase 09 — Explanations and action recommendations
**Branch:** `phase-09-explanations-recommendations`

Deliverables:
- Documented rules/scales for supported parameters.
- Short plain-language explanations.
- General environmental tips.
- Clear source/scale limitations.
- No medical, emergency or unsupported scientific advice.

Guide demo: show a reading with its explanation and responsible tip.

### Phase 10 — Campaigns, basic chatbot and final integration
**Branch:** `phase-10-campaigns-chatbot-final-integration`

Deliverables:
- Admin creates a simple data-collection campaign.
- Campaign responses summarized as basic statistics and map entries.
- Basic environmental-awareness chatbot if feasible within the approved scope.
- Integration and regression testing.
- Final documentation, screenshots and demonstration script.
- Deployment preparation.

Guide demo: demonstrate the integrated application and campaign workflow; show chatbot only if completed and tested.

## 3. Version and release naming

Suggested guide-ready tags:
- `v0.1-project-setup`
- `v0.2-data-collection`
- `v0.3-data-validation`
- `v0.4-database`
- `v0.5-dashboard`
- `v0.6-interactive-map`
- `v0.7-citizen-observations`
- `v0.8-admin-panel`
- `v0.9-explanations-recommendations`
- `v1.0-final-project`

A tag should point to a tested commit. The tag name does not mean all later modules are complete.

## 4. Module delivery report template

Create one report per phase under `docs/module-reports/`.

```md
# Phase XX — Module Name

## Objective
## Features completed
## Screenshots
## API endpoints / database changes
## Testing performed and results
## Known limitations
## Guide demonstration steps
## GitHub branch and Pull Request
## Release/tag (if applicable)
```

## 5. Team collaboration

- Assign one integration lead to coordinate branch merges and resolve conflicts.
- Agree on API request/response formats before frontend and backend work proceed in parallel.
- Each contributor commits to their assigned branch.
- Review Pull Requests before merging.
- Avoid editing the same files concurrently where possible.
- Keep `develop` runnable at the end of each integration cycle.
- Keep `main` suitable for the next guide demonstration.

## 6. Phase status tracker

Update this table as work progresses.

| Phase | Status | Branch |
|---|---|---|
| 01 Project setup | Not started | `phase-01-project-setup` |
| 02 Data collection | Not started | `phase-02-data-collection` |
| 03 Data validation | Not started | `phase-03-data-validation` |
| 04 Database | Not started | `phase-04-database` |
| 05 Dashboard | Not started | `phase-05-dashboard` |
| 06 Interactive map | Not started | `phase-06-interactive-map` |
| 07 Citizen observations | Not started | `phase-07-citizen-observations` |
| 08 Admin panel | Not started | `phase-08-admin-panel` |
| 09 Explanations and recommendations | Not started | `phase-09-explanations-recommendations` |
| 10 Campaigns/chatbot/final integration | Not started | `phase-10-campaigns-chatbot-final-integration` |
