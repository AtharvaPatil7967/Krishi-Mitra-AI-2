# Farm data privacy

Registration collects a username, display name, password and language preference. Profiles can optionally store state and district. A farm can include state, district and locality. Soil, irrigation and notes are optional farmer reports. Avoid entering exact addresses, identification numbers, financial details or unrelated personal information into free-text fields. The application has no dedicated fields for Aadhaar, bank details, precise coordinates or phone numbers.

Farm requests stay between the browser and the loopback backend. Farm data does not flow into external weather, data.gov.in, RAG, vision or assistant calls. No farm data is included in public evaluations, samples or screenshot artifacts. Synthetic test accounts live in disposable isolated databases. Keep PostgreSQL dumps, local environment files and rehearsal directories protected as operator-only material.

Sessions expire after eight hours and expired rows are pruned during sign-in. Archive preserves crop history and keeps the archived record readable to its owner. User-initiated erasure, consent management and export require a separate data-rights workflow. A later release should define identity-verified access and deletion requests, export scope and format, purge deadlines and how retention applies to backup copies. Keep external sharing opt-in, purpose-limited and independently reviewed.

[Authentication boundary](FARM_AUTHENTICATION_AND_AUTHORIZATION.md)
