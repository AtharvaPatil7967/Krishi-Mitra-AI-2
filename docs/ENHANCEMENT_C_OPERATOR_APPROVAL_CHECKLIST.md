# Phase C Part 3 operator approval checklist

**Status — pending.** No signed operator approval or publisher confirmation for the remaining items was provided.

| Decision | Existing evidence | Evidence for approval |
| --- | --- | --- |
| Exact resource and publisher | Authenticated Part 2 metadata matched resource `9ef84268-d588-465a-a308-a864a43d0070`, catalog `6141ea17-a69d-4713-b600-0a43c8fd9a6c`, and the DMI wholesale resource. | Record the reviewed identifiers with the policy version. |
| Data reuse and attribution | The catalog describes AGMARKNET lineage under NDSAP. GODL permits lawful reuse of covered data with attribution. Portal terms refer to the individual license metadata and require accurate reproduction. | Confirm the resource's license metadata and any applicable third-party or redistribution conditions. Record attribution and rights evidence. |
| Exact price unit | DMI's AGMARKNET SOP specifies INR per quintal upstream. The JSON payload omits a unit. | Obtain an authoritative declaration or documented confirmation for the three numeric price fields on the exact resource. |
| API access and request allowance | A portal-issued key worked for bounded diagnostics. Public help describes API keys. | Confirm permission for the operator's intended recurring access, request allowance, and scope. Existing six-second spacing is a project bound. |
| Retention | Previous real diagnostic receipts contain digest metadata without saved raw bodies. | Record permission and the retention schedule for preserving actual raw response bytes and backups. |
| Exact series and internal approval | The inventory lists 32 observed identities across eight source-local markets. | Select individual raw series and record the operator's name and decision. Keep the pending template inactive. Record any separately reviewed stale threshold in India calendar days. |

[Official catalog](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi) · [Resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) · [DMI SOP](https://www.agmarknet.gov.in/DailyDataEntry/Docs/SOP_DEO.pdf) · [GODL](https://data.gov.in/Godl) · [Portal help](https://data.gov.in/help) · [Portal terms](https://www.data.gov.in/terms-of-use)

The approval operation requires a versioned private policy with reviewer, access, rights, unit evidence, retention allowance and exact series. PostgreSQL records its content digest. Revocation permanently removes the approved policy or series from the read view while preserving audit history. A later approval requires a separate reviewed policy. [Pending template](ENHANCEMENT_C_PENDING_SOURCE_POLICY.json) · [Exact identity inventory](ENHANCEMENT_C_PART3_SERIES_INVENTORY.md)
