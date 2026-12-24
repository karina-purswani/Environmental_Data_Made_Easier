# Product Requirements Document (PRD)
## Environmental Awareness Web App

**Project type:** Student group web application  
**Primary purpose:** Make environmental data understandable and actionable for ordinary citizens.  
**Status:** Initial development specification  
**Technology direction:** React, Tailwind CSS, Django REST Framework, PostgreSQL

---

## 1. Product vision

The Environmental Awareness Web App is a responsive website that brings together available environmental information and citizen-submitted observations. It presents readings through dashboard cards, charts and an interactive map, compares readings over time where historical data exists, explains technical values in simple language, and provides short, responsible environmental suggestions.

**Core concept:** Data → Understanding → Action.

The application is an environmental awareness and information tool. It does not replace official environmental, meteorological, medical or emergency authorities.

## 2. Problem statement

Environmental information is available from public datasets, weather services and environmental APIs, but ordinary users may find technical values difficult to interpret. Information may be spread across multiple sources, and users may not know whether a reading has changed compared with an earlier reading or what a number means.

Citizen observations can add local context, but should be checked and clearly identified before being displayed.

## 3. Goals

1. Collect environmental information from selected APIs/public datasets and citizen observations.
2. Validate submitted and externally collected records.
3. Store measurements with location, timestamp, source and quality information.
4. Present readings through a dashboard, charts and a map.
5. Compare current readings with earlier readings for the same location and parameter when data is available.
6. Explain technical values in everyday language.
7. Provide short, general environmental tips.
8. Allow citizens to submit observations, optionally with a photograph.
9. Allow administrators to review submissions and manage simple campaigns.

## 4. Target users

- Citizens interested in local environmental conditions.
- Students and teachers using the app for environmental awareness.
- Community groups conducting local observation activities.
- Administrators reviewing observations and managing campaigns.
- Environmental enthusiasts seeking a simple public-facing view of available readings.

## 5. Functional requirements

### FR-01: Location selection
Users can select or search for a location. The system should retain the selected location while the user navigates relevant dashboard views.

### FR-02: Environmental data collection
The backend collects supported measurements from selected public APIs or datasets. The first provider is **not yet finalized**. Provider selection must consider coverage, access requirements, update frequency, attribution, terms of use and whether values are measured, modeled or forecast.

### FR-03: Data validation and quality status
The system checks records for:
- Missing required fields.
- Invalid data types or units.
- Values outside documented reasonable ranges.
- Missing or invalid location information.
- Missing timestamps or source information.

Assign a simple quality status:
- **Green:** usable under the implemented checks.
- **Yellow:** needs attention or has incomplete/uncertain information.
- **Red:** should not be used in normal public summaries.

Quality status describes record quality, not whether the environmental condition is good or bad. A valid reading can describe poor environmental conditions.

### FR-04: Data storage
Store environmental records with, at minimum:
- Parameter/measurement type.
- Numeric value and unit.
- Location.
- Recorded/observation timestamp.
- Source/provider.
- Data category (for example API/dataset or citizen-submitted).
- Quality status.
- Created/ingested timestamp.

### FR-05: Dashboard
Display the latest available readings for the selected location using cards and concise summaries. Show units, timestamp and source where available. Do not label data as live unless the provider actually supplies live data.

### FR-06: Charts and historical comparison
Display trends when sufficient historical records exist. Compare readings only for the same location and parameter, with compatible units and a clearly defined time window. If historical data is unavailable, explain that rather than fabricating a comparison.

### FR-07: Interactive map
Display geographically tagged records using markers. Selecting a marker shows relevant parameter, value, unit, timestamp, source and quality status. Include a clear map legend.

### FR-08: Citizen observation submission
A citizen can select a parameter, enter a value, select/confirm a location, add a comment and optionally attach a photograph. Submissions pass through validation and are clearly labelled as citizen-submitted. They must not be presented as equivalent to official station measurements or modeled API data.

### FR-09: Climate campaigns
An administrator can create a simple data-collection campaign, such as neighbourhood temperature observations. The system can show submitted responses as basic statistics and map markers.

### FR-10: Easy-language explanation
Convert supported technical readings into short explanations using documented rules and the applicable source scale. Explanations must identify the parameter and avoid overstating certainty.

### FR-11: Action recommendations / environmental tips
Show short, general and responsible suggestions relevant to the displayed condition. These are awareness suggestions, not medical, emergency or official government advice.

### FR-12: Admin functions
Provide an admin interface to review citizen submissions and manage simple campaigns. Django Admin may be used initially where suitable.

### FR-13: Basic awareness chatbot
The project overview includes a basic environmental-awareness chatbot. Implement only a limited, clearly scoped informational assistant using approved project content or configured guidance. It must not provide medical, emergency or unsupported scientific advice. If implementation time or safe data sources are insufficient, document it as a later project phase rather than blocking the core MVP.

## 6. Non-functional requirements

- Responsive layout for desktop, tablet and mobile browsers.
- Clear, accessible labels, units, timestamps and source attribution.
- Backend validation must be performed even if frontend validation exists.
- Secrets and database credentials must not be committed to Git.
- Errors and unavailable data must be communicated clearly.
- Code should be modular and maintainable for group development.
- The app should distinguish source types and data freshness.
- Use open-source/free tools where practical; review external service terms before use.

## 7. MVP and delivery priority

**MVP priority:**
1. Project setup and application skeleton.
2. Database connection and core data models.
3. One verified environmental data source.
4. Data validation and storage.
5. Dashboard with latest available readings.
6. Basic historical comparison when data exists.
7. Interactive map.
8. Citizen observation form and review workflow.
9. Easy-language explanations and basic tips.
10. Testing, documentation and guide demonstration.

**Subsequent/extended delivery:** simple climate campaigns, chatbot and further refinements. The group may reorder these with guide approval.

## 8. Out of scope / future scope

Unless separately approved, do not include in the current implementation:
- IoT sensor network integration.
- Satellite data processing.
- Advanced GIS or GeoServer/MapStore.
- Dedicated mobile application.
- Voice interaction or regional-language support.
- AI-based environmental prediction.
- Advanced environmental alerting.
- Large-scale citizen-science infrastructure.
- Advanced data-quality algorithms.

## 9. Data integrity and safety rules

- Keep environmental condition separate from record quality.
- Preserve source, timestamp, location and units.
- Distinguish official station observations, modeled/reanalysis values, forecasts and citizen submissions.
- Do not compare incompatible metrics, units, locations or time periods.
- Do not convert AQI or pollutant values into an unexplained percentage.
- Do not invent missing readings or imply that delayed data is current.
- Show attribution and comply with each provider's terms.

## 10. Acceptance criteria for the core demonstration

A guide should be able to:
1. Open the web application.
2. Select a supported location.
3. View available environmental readings with units, source and timestamp.
4. Understand a short plain-language explanation.
5. View a chart or be told why historical comparison is unavailable.
6. Inspect location-based information on the map.
7. Submit a citizen observation.
8. See that the submission is identified and checked before inclusion.
9. View the administrator review workflow.
10. Understand the limitations and data sources used.

## 11. Open decisions

- Final environmental API/dataset provider(s).
- Exact supported parameters for the first release.
- Geocoding/location search provider.
- Image storage approach for optional citizen photographs.
- Chatbot implementation approach.
- Hosting/deployment provider.
- Final module allocation among team members.

These decisions must be recorded in the project documentation before implementation depends on them.
