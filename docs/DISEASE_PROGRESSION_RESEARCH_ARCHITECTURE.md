# Private observation series

Use Crop observations under a cycle's weather and water workspace. Assign an explicit plant tag such as `plant:A12`, record the observation date, and put optional leaf, treatment and capture details in farmer notes. Follow-up entry carries the tag forward. Filter by A12 and a date range to retrieve the ascending series. Untagged records and legacy row labels have unknown plant identity. A repeated explicit tag is a farmer assertion scoped to one cycle. Physical identity requires independent verification.

GET series uses the existing forced-RLS observation table. POST compare validates one or two distinct observation IDs in the authenticated parent scope, sorts chronologically and returns technical metadata and irrigation dates in the interval. Private JPEGs use the existing authorized endpoint and temporary browser blob URLs. The service compares stored derivative SHA-256 values for exact duplicates. Corrections change the current tag and notes. Archived photos are unavailable.

Quality checks run on grayscale thumbnails up to 320 pixels. Mean brightness outside 40–220, edge response variance below 40 after border removal, or a short side below 128 pixels prompt capture review. These heuristic thresholds flag technical conditions. No biological conclusion follows from them. Synthetic rotations and blur test sensitivity. Registration and lesion estimation remain research tasks.

