# Project Rules and AI Coding Instructions
## Environmental Awareness Web App

These rules apply to all team members and to Antigravity when it assists with this repository.

---

## 1. Project authority

1. Treat `PRD.md` as the source of product requirements.
2. Treat `Architecture.md` as the source of technical architecture.
3. Treat `phases.md` as the delivery and branching plan.
4. Treat `design.md` as the visual design direction.
5. If documents conflict, do not silently choose. Report the conflict and ask the project team to resolve it.
6. Do not add major features that are not in the agreed scope.

## 2. Development approach

- Build the application module by module.
- Before coding a module, inspect the existing repository and current branch.
- Read the relevant requirements and report a short implementation plan.
- Implement the smallest complete, testable increment.
- Do not rewrite unrelated working code.
- Do not generate the entire application in one step.
- Ask before adding a new major dependency or changing the selected stack.
- Prefer understandable student-level code over unnecessary complexity.

## 3. Technology rules

- Frontend: React + Vite + Tailwind CSS.
- Backend: Python + Django + Django REST Framework.
- Database: PostgreSQL through Django ORM.
- Charts: Chart.js or an agreed React integration.
- Maps: Leaflet or an agreed React integration.
- Version control: Git and GitHub.
- Main development environment: Antigravity on Windows 10.

Do not replace PostgreSQL with MongoDB or change the backend framework without team approval.

## 4. Code quality

- Use clear, descriptive names.
- Keep components and functions focused.
- Separate API calls from presentation components.
- Keep backend business logic out of Django views where practical.
- Use Django models, serializers, views/viewsets and URL routing consistently.
- Add comments where logic is not self-explanatory; avoid excessive comments.
- Handle loading, empty, success and error states in the UI.
- Validate input on both frontend and backend, with backend validation authoritative.
- Avoid duplicated logic and hard-coded repeated values.
- Keep dependencies limited and explain why a new dependency is needed.

## 5. Environmental data rules

- Always preserve parameter, unit, location, timestamp and source.
- Identify whether data is measured, modeled/reanalysis, forecast, public dataset or citizen-submitted.
- Display the observation time and retrieval/update time where relevant.
- Do not call delayed data “live”.
- Do not compare different locations, parameters, units or incompatible time windows.
- Do not fabricate missing values or historical data.
- Keep environmental condition separate from data quality.
- Green/yellow/red refer to data quality, not environmental goodness/badness.
- Explain the scale/rule behind environmental labels.
- Do not turn AQI or pollutant values into unexplained percentages.

## 6. Safety and wording

- The app provides environmental awareness information, not medical, emergency or official government advice.
- Recommendations must be general, realistic and responsible.
- Do not claim that an individual action will directly change a city-wide measurement.
- The chatbot, if implemented, must stay within basic environmental awareness information and state its limitations.

## 7. Git and branch rules

- `main` must remain stable and demonstration-ready.
- `develop` is the integration branch.
- Work on the current phase branch or a short-lived task branch created from the appropriate phase branch.
- Never push unfinished work directly to `main`.
- Do not force-push shared branches.
- Pull the latest target branch before beginning integration.
- Use meaningful commit messages, for example:
  - `feat(observations): add citizen submission form`
  - `fix(readings): handle missing timestamps`
  - `docs(phase-02): document data source integration`
- Use Pull Requests for merges.
- Test before merging.
- Tag guide-ready milestones with release tags (for example `v0.1-project-setup`).
- Do not commit `.env`, secrets, local databases, virtual environments, `node_modules`, build output or personal IDE files.

## 8. Windows 10 team rules

- Prefer commands that work in PowerShell.
- Use `py -m venv .venv` for the backend virtual environment.
- Activate with `.venv\Scripts\Activate.ps1` in PowerShell.
- If PowerShell blocks activation, use the documented process in the setup instructions; do not weaken machine-wide security settings.
- Use `python -m pip` or `py -m pip` to avoid pip path confusion.
- Keep frontend and backend dependencies in their respective folders.
- Do not assume absolute paths are identical on every team member's computer.

## 9. Antigravity instructions

When asked to work on this project:
1. Read `PRD.md`, `Architecture.md`, `rules.md`, `phases.md` and `design.md` before substantial implementation.
2. Inspect the current Git branch and working tree before editing.
3. Confirm which phase/module is being implemented.
4. Summarize the plan and files expected to change.
5. Make changes only for the requested phase.
6. Do not overwrite existing work without explaining the impact.
7. Run relevant tests, linting or build checks where available.
8. Report changed files, commands run, test results and remaining work.
9. Do not claim a feature works unless it has been run or tested.
10. If a requirement is ambiguous, ask instead of inventing a product decision.

## 10. Definition of done for a module

A module is complete only when:
- Its agreed requirements are implemented.
- Backend and frontend paths work together where applicable.
- Validation and error states are handled.
- Relevant tests or manual test steps pass.
- No secrets are committed.
- Documentation and screenshots are updated where appropriate.
- A Pull Request is reviewed and merged into `develop`.
- The guide demonstration version is merged/tagged according to `phases.md`.
