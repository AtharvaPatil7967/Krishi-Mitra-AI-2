# Prospective longitudinal dataset

The existing seven-label PlantVillage and PlantDoc classification evaluations contain 344 internal and 44 external test examples respectively. They lack a verified time series and lesion masks for this task. No approved longitudinal training cohort was identified. Private farmer records have no automatic research permission.

Before collection, document the license, explicit consent, permitted uses, retention and revocation process. Require pseudonymous site, plot, cycle, crop, variety if known, plant, relevant leaf, capture group, date and time with timezone, device and capture protocol, lighting and image quality, source checksum, environmental context, treatment and irrigation history. Track missing fields explicitly. Retain the original and transformed image identifiers separately.

For every independently reviewed label, record reviewer qualifications, uncertainty, adjudication, visible lesion polygons, leaf masks, lesion masks, occlusion and annotation version. Exclude unreliable temporal links. Freeze training, validation, calibration and independent evaluation manifests before training. Group by site, plant and capture group, reserving independent sites and later seasons. Audit exact hashes and visually review near-duplicate clusters across splits. Move connected groups together and retain an exclusion log.

