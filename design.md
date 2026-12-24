# UI/UX Design Direction
## Environmental Awareness Web App

**Design goal:** Make environmental information clear, calm, trustworthy and understandable to non-technical users.

---

## 1. Design principles

1. Clarity before decoration.
2. Show the value, unit, location, timestamp and source together.
3. Use plain language alongside technical readings.
4. Use colour consistently and always pair colour with text/icon labels.
5. Make the map and dashboard easy to use on laptop and mobile.
6. Clearly distinguish environmental condition from data quality.
7. Do not use alarming language or imply medical/emergency authority.

## 2. Visual direction

Use a clean environmental/public-information visual identity.

Suggested starting palette (may be refined during the first frontend phase):
- Deep forest green: `#14532D` — primary actions and navigation accents.
- Leaf green: `#16A34A` — positive/usable states where semantically appropriate.
- Soft background: `#F8FAF7`.
- White surface: `#FFFFFF`.
- Main text: `#17211B`.
- Muted text: `#647067`.
- Amber: `#D97706` — caution or needs-attention states.
- Red: `#DC2626` — invalid/should-not-use states or carefully defined poor-condition indicators.

Do not rely on colour alone. Include labels such as “Usable”, “Needs attention” and “Not for use”.

## 3. Suggested application layout

### Public navigation
- Logo / application name.
- Dashboard.
- Environmental Map.
- Submit Observation.
- Campaigns (when implemented).
- About / Data Sources.
- Sign in / Admin entry as appropriate.

### Dashboard page
1. Selected location and location search.
2. Last-updated / observation-time information.
3. Summary cards for supported parameters.
4. Plain-language explanation.
5. Historical chart and comparison, when data exists.
6. General environmental tip.
7. Data source and quality details.

### Map page
- Map with markers.
- Marker legend.
- Filters for parameter and time period where supported.
- Marker detail panel with value, unit, time, source, origin and quality.

### Citizen observation page
- Parameter selector.
- Value and unit.
- Location selection/confirmation.
- Observation date/time.
- Comment.
- Optional photograph.
- Submission confirmation and status.

### Admin area
- Pending/reviewed submissions.
- Observation detail and validation/review notes.
- Campaign creation and summary.
- Data-source management only if required.

## 4. Reading card content

Each environmental reading card should show:
- Parameter name.
- Value and unit.
- Location.
- Observation timestamp.
- Source/origin label.
- Data-quality label.
- Short explanation or link to details.

Do not display a number without its unit. Do not label data “real-time” unless the provider's update behaviour supports that claim.

## 5. Charts

- Use clear titles and axis labels.
- Include units on axes or in the chart description.
- Use consistent parameter colours across the app.
- Show the time range.
- Provide a useful empty state when there are not enough historical readings.
- Avoid misleading truncated axes or unsupported percentage comparisons.
- Provide accessible text summaries where practical.

## 6. Map design

- Use a clear basemap with readable markers.
- Include a visible legend.
- Marker details should show the same metadata as dashboard cards.
- Do not use marker colour to represent both environmental condition and data quality.
- If both concepts are shown, use separate labels or visual encodings.
- Make map controls usable on small screens.

## 7. Responsive behaviour

- Desktop: full navigation, dashboard grid and map/detail panel.
- Tablet: reduced grid columns and collapsible navigation if needed.
- Mobile: stacked cards, compact navigation and map controls that remain usable.
- Forms should have readable labels, touch-friendly controls and clear validation messages.

## 8. Accessibility and usability

- Maintain readable contrast.
- Use semantic headings and form labels.
- Support keyboard navigation for interactive controls.
- Provide text labels in addition to icons and colours.
- Use clear validation and error messages.
- Avoid unnecessary animation and visual clutter.

## 9. Design implementation rules

- Build reusable React components for navigation, cards, status labels, charts, map panels and forms.
- Use Tailwind utility classes consistently.
- Keep design tokens/colour values centralized where practical.
- Do not add a UI component library without team approval.
- Keep visual changes aligned with the project purpose and the agreed design system.
