# Phase C dashboard and consumers

Mandi Prices displays a separate **Latest reported mandi prices** section with an explicit pending state. It explains the modal price and asks farmers to confirm selling rates and conditions with the relevant mandi committee. Historical filters, archive results, pagination and replay remain separate. The latest section currently displays no data, and its unavailable text is covered in the browser suite.

An approved future price card should show the exact crop, market, variety and grade, min/modal/max, unit, retrieval time, observation date, source and freshness. Only the published read boundary may supply those values. No polling or auto-request was added to the pending section. Existing cancellation and keyboard behavior still apply to the archive.

Selling continues to require both manual price assumptions and uses the Decimal engine. The UI explains that official references are under review. A reference conversion needs an explicit user confirmation and visible identity, age, unit, source and provenance. Future scenario price remains a separate manual assumption.

The existing assistant market adapter still asks for an exact archived mandi, keeps source, variety and grade, labels the observation as archived and says current price is unavailable. A future approved reference must use explicit current-price intent and a published exact match. Hosted spending remains disabled.

Private monitoring adds a new section to a separately captured snapshot. It shows diagnostic coverage, last receipt and actual date, rejections, duplicates, zero approved or published records and a pending candidate inventory. Original evaluation snapshots remain untouched. [API](ENHANCEMENT_C_FRESH_PRICE_API.md)
