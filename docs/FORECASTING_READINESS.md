# Mandi forecasting readiness â€” measured, no models trained

{
  "stored_observations": 35479,
  "series": 179,
  "candidate_series": 38,
  "commodities": [
    "brinjal",
    "cabbage",
    "onion",
    "potato",
    "tomato"
  ],
  "markets": [
    "Baramati",
    "Indapur",
    "Indapur APMC",
    "Junnar",
    "Junnar (Alephata)",
    "Junnar (Alephata) APMC",
    "Junnar (Narayangaon)",
    "Junnar (Narayangaon) APMC",
    "Junnar (Otur)",
    "Junnar (Otur) APMC",
    "Junnar APMC",
    "Khed",
    "Khed (Chakan)",
    "Khed (Chakan) APMC",
    "Khed APMC",
    "Manchar",
    "Manchar APMC",
    "Nira",
    "Pune",
    "Pune (Khadiki)",
    "Pune (Khadiki) APMC",
    "Pune (Manjri)",
    "Pune (Manjri) APMC",
    "Pune (Moshi)",
    "Pune (Moshi) APMC",
    "Pune (Pimpri)",
    "Pune (Pimpri) APMC",
    "Pune APMC",
    "Shirur"
  ],
  "earliest": "2023-01-01",
  "latest": "2026-04-20"
}

Each row keeps exact market, variety and grade. Alias suffixes are not merged. Candidate gates (400 unique dates, 540-day span, 60 validation and 60 test observations) are screening criteria, not performance claims. Splits shown are chronological 70/15/15 observation counts; Stage 4 must choose frozen date windows and handle market gaps without interpolation. No horizon is validated; evaluate last-observation/seasonal baselines at 1, 3 and 7 calendar days first, and 14 only if target-pair coverage supports it. No live selling recommendation is justified by stale archival data.

| Commodity | Exact market | Variety | Grade | Dates | Span days | Missing days | Max gap | Validation/test | Candidate |
|---|---|---|---|---|---|---|---|---|---|
| tomato | Pune (Pimpri) | local | FAQ | 2023-01-01â€“2025-01-26 (710) | 757 | 47 | 4 | 107/107 | True |
| cabbage | Pune (Pimpri) | other | FAQ | 2023-01-01â€“2025-01-26 (684) | 757 | 73 | 4 | 103/103 | True |
| tomato | Pune (Manjri) | other | FAQ | 2023-01-03â€“2025-01-25 (675) | 754 | 79 | 5 | 101/102 | True |
| cabbage | Pune (Manjri) | other | FAQ | 2023-01-03â€“2025-01-25 (670) | 754 | 84 | 5 | 101/101 | True |
| brinjal | Pune (Manjri) | other | FAQ | 2023-01-03â€“2025-01-25 (669) | 754 | 85 | 5 | 100/101 | True |
| onion | Pune (Manjri) | local | FAQ | 2023-01-03â€“2025-01-25 (661) | 754 | 93 | 5 | 99/100 | True |
| onion | Pune (Pimpri) | local | FAQ | 2023-01-07â€“2025-01-26 (655) | 751 | 96 | 9 | 98/99 | True |
| potato | Pune (Manjri) | other | FAQ | 2023-01-03â€“2025-01-25 (654) | 754 | 100 | 5 | 98/99 | True |
| tomato | Pune (Khadiki) | local | FAQ | 2023-01-01â€“2025-01-24 (650) | 755 | 105 | 6 | 98/98 | True |
| cabbage | Pune (Khadiki) | other | FAQ | 2023-01-01â€“2025-01-24 (649) | 755 | 106 | 6 | 97/98 | True |
| brinjal | Pune (Khadiki) | other | FAQ | 2023-01-01â€“2025-01-24 (635) | 755 | 120 | 6 | 95/96 | True |
| onion | Pune (Khadiki) | local | FAQ | 2023-01-01â€“2025-01-24 (632) | 755 | 123 | 6 | 95/95 | True |
| tomato | Pune (Moshi) | local | FAQ | 2023-01-01â€“2025-01-25 (616) | 756 | 140 | 4 | 92/93 | True |
| brinjal | Pune (Moshi) | other | FAQ | 2023-01-01â€“2025-01-25 (608) | 756 | 148 | 4 | 91/92 | True |
| onion | Pune (Moshi) | local | FAQ | 2023-01-01â€“2025-01-25 (608) | 756 | 148 | 4 | 91/92 | True |
| cabbage | Pune (Moshi) | other | FAQ | 2023-01-01â€“2025-01-25 (605) | 756 | 151 | 4 | 91/91 | True |
| brinjal | Pune (Pimpri) | other | FAQ | 2023-01-01â€“2025-01-26 (602) | 757 | 155 | 9 | 90/91 | True |
| tomato | Pune | local | FAQ | 2023-01-01â€“2025-01-24 (601) | 755 | 154 | 5 | 90/91 | True |
| tomato | Junnar (Narayangaon) | local | FAQ | 2023-01-01â€“2025-01-25 (598) | 756 | 158 | 7 | 90/90 | True |
| brinjal | Pune | other | FAQ | 2023-01-01â€“2025-01-24 (597) | 755 | 158 | 5 | 90/90 | True |
| cabbage | Pune | other | FAQ | 2023-01-01â€“2025-01-24 (596) | 755 | 159 | 5 | 89/90 | True |
| onion | Pune | local | FAQ | 2023-01-01â€“2025-01-24 (591) | 755 | 164 | 5 | 89/89 | True |
| brinjal | Junnar (Otur) | other | FAQ | 2023-01-02â€“2025-01-26 (570) | 756 | 186 | 5 | 85/86 | True |
| cabbage | Junnar (Otur) | other | FAQ | 2023-01-02â€“2025-01-26 (570) | 756 | 186 | 5 | 85/86 | True |
| tomato | Khed (Chakan) | other | FAQ | 2023-01-01â€“2025-01-24 (557) | 755 | 198 | 12 | 84/84 | True |
| cabbage | Khed (Chakan) | other | FAQ | 2023-01-01â€“2025-01-24 (555) | 755 | 200 | 12 | 83/84 | True |
| cabbage | Manchar | other | FAQ | 2023-01-02â€“2025-01-25 (541) | 755 | 214 | 15 | 81/82 | True |
| brinjal | Khed (Chakan) | other | FAQ | 2023-01-01â€“2025-01-24 (540) | 755 | 215 | 12 | 81/81 | True |
| potato | Khed (Chakan) | other | FAQ | 2023-01-01â€“2025-01-24 (519) | 755 | 236 | 12 | 78/78 | True |
| potato | Pune (Khadiki) | local | FAQ | 2023-05-30â€“2025-01-24 (516) | 606 | 90 | 6 | 77/78 | True |
| brinjal | Junnar (Narayangaon) | other | FAQ | 2023-01-07â€“2025-01-26 (514) | 751 | 237 | 6 | 77/78 | True |
| cabbage | Junnar (Narayangaon) | other | FAQ | 2023-01-07â€“2025-01-26 (511) | 751 | 240 | 7 | 77/77 | True |
| brinjal | Manchar | other | FAQ | 2023-01-02â€“2025-01-25 (503) | 755 | 252 | 15 | 75/76 | True |
| onion | Junnar (Narayangaon) | other | FAQ | 2023-01-07â€“2025-01-24 (503) | 749 | 246 | 7 | 75/76 | True |
| onion | Khed (Chakan) | other | FAQ | 2023-01-01â€“2025-01-24 (495) | 755 | 260 | 13 | 74/75 | True |
| potato | Pune (Moshi) | local | FAQ | 2023-05-30â€“2025-01-25 (494) | 607 | 113 | 4 | 74/75 | True |
| cabbage | Khed | other | FAQ | 2023-01-01â€“2025-01-24 (480) | 755 | 275 | 19 | 72/72 | True |
| potato | Pune | local | FAQ | 2023-05-30â€“2025-01-24 (476) | 606 | 130 | 5 | 71/72 | True |
| potato | Junnar (Narayangaon) | other | FAQ | 2023-01-07â€“2025-01-26 (362) | 751 | 389 | 29 | 54/55 | False |
| onion | Junnar (Alephata) | other | FAQ | 2023-01-01â€“2025-01-26 (278) | 757 | 479 | 12 | 42/42 | False |
| tomato | Manchar | other | FAQ | 2023-01-12â€“2025-01-25 (273) | 745 | 472 | 25 | 41/41 | False |
| tomato | Pune (Pimpri) | local | Local | 2025-01-26â€“2025-11-04 (258) | 283 | 25 | 7 | 39/39 | False |
| cabbage | Pune (Pimpri) | other | Local | 2025-01-26â€“2025-11-04 (256) | 283 | 27 | 6 | 38/39 | False |
| onion | Manchar | other | FAQ | 2023-01-03â€“2025-01-23 (243) | 752 | 509 | 16 | 36/37 | False |
| tomato | Pune (Manjri) | other | Local | 2025-01-27â€“2025-10-28 (242) | 275 | 33 | 5 | 36/37 | False |
| brinjal | Pune (Manjri) | other | Local | 2025-01-27â€“2025-10-22 (241) | 269 | 28 | 4 | 36/37 | False |
| cabbage | Pune (Manjri) | other | Local | 2025-01-27â€“2025-11-03 (241) | 281 | 40 | 12 | 36/37 | False |
| onion | Pune (Pimpri) | local | Local | 2025-01-26â€“2025-10-30 (239) | 278 | 39 | 4 | 36/36 | False |
| onion | Baramati | red | FAQ | 2023-05-17â€“2025-01-25 (235) | 620 | 385 | 7 | 35/36 | False |
| potato | Pune (Manjri) | other | Local | 2025-01-27â€“2025-11-01 (233) | 279 | 46 | 4 | 35/35 | False |
| tomato | Pune (Khadiki) | local | Local | 2025-01-25â€“2025-10-31 (230) | 280 | 50 | 5 | 34/35 | False |
| cabbage | Pune (Khadiki) | other | Local | 2025-01-25â€“2025-10-30 (230) | 279 | 49 | 5 | 34/35 | False |
| brinjal | Pune (Moshi) | other | Local | 2025-01-27â€“2025-11-03 (226) | 281 | 55 | 4 | 34/34 | False |
| potato | Pune (Khadiki) | local | Local | 2025-01-25â€“2025-11-02 (225) | 282 | 57 | 5 | 34/34 | False |
| onion | Pune (Manjri) | local | Local | 2025-01-27â€“2025-10-28 (225) | 275 | 50 | 10 | 34/34 | False |
| brinjal | Pune (Khadiki) | other | Local | 2025-01-25â€“2025-11-01 (223) | 281 | 58 | 6 | 33/34 | False |
| tomato | Pune (Moshi) | local | Local | 2025-01-27â€“2025-10-28 (222) | 275 | 53 | 6 | 33/34 | False |
| cabbage | Pune (Moshi) | other | Local | 2025-01-27â€“2025-11-04 (222) | 282 | 60 | 13 | 33/34 | False |
| onion | Pune (Khadiki) | local | Local | 2025-01-25â€“2025-11-02 (222) | 282 | 60 | 6 | 33/34 | False |
| tomato | Pune | local | Local | 2025-01-27â€“2025-11-04 (220) | 282 | 62 | 8 | 33/33 | False |
| cabbage | Pune | other | Local | 2025-01-27â€“2025-10-30 (220) | 277 | 57 | 5 | 33/33 | False |
| brinjal | Pune | other | Local | 2025-01-27â€“2025-11-02 (219) | 280 | 61 | 6 | 33/33 | False |
| brinjal | Pune (Pimpri) | other | Local | 2025-01-26â€“2025-11-04 (218) | 283 | 65 | 11 | 33/33 | False |
| onion | Pune (Moshi) | local | Local | 2025-01-27â€“2025-11-03 (214) | 281 | 67 | 5 | 32/33 | False |
| potato | Pune (Moshi) | local | Local | 2025-01-27â€“2025-11-01 (214) | 279 | 65 | 6 | 32/33 | False |
| tomato | Khed (Chakan) | other | Local | 2025-01-25â€“2025-11-04 (212) | 284 | 72 | 14 | 32/32 | False |
| potato | Pune | local | Local | 2025-01-27â€“2025-11-04 (210) | 282 | 72 | 8 | 31/32 | False |
| cabbage | Khed (Chakan) | other | Local | 2025-01-25â€“2025-11-04 (210) | 284 | 74 | 10 | 31/32 | False |
| onion | Pune | local | Local | 2025-01-27â€“2025-10-27 (208) | 274 | 66 | 6 | 31/32 | False |
| brinjal | Khed (Chakan) | other | Local | 2025-01-25â€“2025-10-31 (207) | 280 | 73 | 11 | 31/32 | False |
| brinjal | Junnar (Otur) | other | Local | 2025-01-26â€“2025-11-02 (198) | 281 | 83 | 15 | 30/30 | False |
| cabbage | Junnar (Otur) | other | Local | 2025-01-26â€“2025-11-03 (196) | 282 | 86 | 6 | 29/30 | False |
| tomato | Junnar (Narayangaon) | local | Local | 2025-01-26â€“2025-10-16 (194) | 264 | 70 | 6 | 29/30 | False |
| cabbage | Khed | other | Local | 2025-01-27â€“2025-11-03 (194) | 281 | 87 | 18 | 29/30 | False |
| potato | Khed (Chakan) | other | Local | 2025-01-25â€“2025-10-28 (191) | 277 | 86 | 9 | 29/29 | False |
| onion | Khed (Chakan) | other | Local | 2025-01-25â€“2025-11-02 (188) | 282 | 94 | 9 | 28/29 | False |
| onion | Junnar (Otur) | other | FAQ | 2023-01-08â€“2025-01-12 (180) | 736 | 556 | 18 | 28/27 | False |
| potato | Junnar (Otur) | local | FAQ | 2023-05-31â€“2025-01-23 (172) | 604 | 432 | 101 | 26/26 | False |
| cabbage | Manchar | other | Local | 2025-01-26â€“2025-10-19 (172) | 267 | 95 | 5 | 26/26 | False |
| brinjal | Manchar | other | Local | 2025-01-26â€“2025-10-19 (166) | 267 | 101 | 5 | 25/25 | False |
| onion | Junnar | other | FAQ | 2023-01-01â€“2025-01-26 (159) | 757 | 598 | 25 | 24/24 | False |
| cabbage | Junnar (Narayangaon) | other | Local | 2025-01-26â€“2025-11-03 (154) | 282 | 128 | 12 | 23/24 | False |
| brinjal | Junnar (Narayangaon) | other | Local | 2025-01-26â€“2025-10-18 (152) | 266 | 114 | 7 | 23/23 | False |
| potato | Manchar | local | FAQ | 2023-09-15â€“2025-01-17 (144) | 491 | 347 | 56 | 22/22 | False |
| potato | Manchar | other | FAQ | 2023-01-03â€“2025-01-23 (143) | 752 | 609 | 55 | 21/22 | False |
| onion | Junnar (Narayangaon) | other | Local | 2025-01-27â€“2025-11-03 (143) | 281 | 138 | 18 | 21/22 | False |
| potato | Pune (Khadiki) | other | FAQ | 2023-01-01â€“2023-05-30 (128) | 150 | 22 | 3 | 19/20 | False |
| potato | Pune (Moshi) | other | FAQ | 2023-01-01â€“2024-07-04 (123) | 551 | 428 | 394 | 18/19 | False |
| potato | Junnar (Narayangaon) | other | Local | 2025-01-26â€“2025-11-02 (122) | 281 | 159 | 18 | 18/19 | False |
| tomato | Manchar | other | Local | 2025-01-26â€“2025-11-03 (121) | 282 | 161 | 17 | 18/19 | False |
| potato | Pune | other | FAQ | 2023-01-01â€“2023-05-30 (114) | 150 | 36 | 5 | 17/18 | False |
| potato | Manchar | other | Local | 2025-01-26â€“2025-10-15 (108) | 263 | 155 | 14 | 16/17 | False |
| onion | Manchar | other | Local | 2025-01-26â€“2025-10-30 (90) | 278 | 188 | 14 | 14/14 | False |
| potato | Junnar (Otur) | local | Local | 2025-01-27â€“2025-11-03 (85) | 281 | 196 | 28 | 13/13 | False |
| brinjal | Khed | other | FAQ | 2023-01-16â€“2024-12-17 (81) | 702 | 621 | 135 | 12/13 | False |
| potato | Junnar | local | FAQ | 2023-06-04â€“2025-01-26 (77) | 603 | 526 | 147 | 12/12 | False |
| onion | Junnar (Alephata) | other | Local | 2025-01-26â€“2025-11-02 (75) | 281 | 206 | 16 | 11/12 | False |
| potato | Junnar (Otur) | other | FAQ | 2023-01-02â€“2023-05-28 (75) | 147 | 72 | 9 | 11/12 | False |
| onion | Shirur | other | FAQ | 2024-08-16â€“2025-01-19 (58) | 157 | 99 | 35 | 9/9 | False |
| onion | Indapur | red | FAQ | 2023-01-25â€“2024-12-27 (55) | 703 | 648 | 149 | 8/9 | False |
| onion | Junnar (Otur) | other | Local | 2025-03-09â€“2025-11-02 (51) | 239 | 188 | 14 | 8/8 | False |
| tomato | Pune (Pimpri) APMC | local | Local | 2025-12-05â€“2026-04-14 (48) | 131 | 83 | 8 | 7/8 | False |
| onion | Pune (Pimpri) APMC | local | Local | 2025-12-08â€“2026-04-14 (47) | 128 | 81 | 14 | 7/8 | False |
| potato | Pune (Manjri) APMC | other | Local | 2025-11-29â€“2026-04-14 (46) | 137 | 91 | 14 | 7/7 | False |
| onion | Junnar | other | Local | 2025-01-26â€“2025-09-25 (44) | 243 | 199 | 25 | 7/7 | False |
| brinjal | Pune (Manjri) APMC | other | Local | 2025-12-05â€“2026-04-19 (43) | 136 | 93 | 15 | 6/7 | False |
| brinjal | Junnar (Otur) APMC | other | Local | 2025-12-06â€“2026-04-19 (42) | 135 | 93 | 14 | 6/7 | False |
| cabbage | Pune (Pimpri) APMC | other | Local | 2025-12-11â€“2026-04-16 (42) | 127 | 85 | 13 | 6/7 | False |
| cabbage | Pune (Manjri) APMC | other | Local | 2025-12-07â€“2026-04-19 (42) | 134 | 92 | 12 | 6/7 | False |
| brinjal | Pune (Pimpri) APMC | other | Local | 2025-12-04â€“2026-04-18 (40) | 136 | 96 | 17 | 6/6 | False |
| tomato | Pune (Manjri) APMC | other | Local | 2025-12-04â€“2026-04-19 (40) | 137 | 97 | 14 | 6/6 | False |
| onion | Pune APMC | local | Local | 2025-12-04â€“2026-04-20 (39) | 138 | 99 | 13 | 6/6 | False |
| tomato | Pune (Moshi) APMC | local | Local | 2025-12-06â€“2026-04-20 (39) | 136 | 97 | 15 | 6/6 | False |
| onion | Indapur | red | Local | 2025-03-05â€“2025-11-03 (38) | 244 | 206 | 29 | 6/6 | False |
| cabbage | Pune (Moshi) APMC | other | Local | 2025-12-07â€“2026-04-20 (37) | 135 | 98 | 16 | 6/6 | False |
| cabbage | Junnar (Narayangaon) APMC | other | Local | 2025-12-05â€“2026-04-19 (35) | 136 | 101 | 25 | 5/6 | False |
| onion | Pune (Moshi) APMC | local | Local | 2025-12-11â€“2026-04-17 (34) | 128 | 94 | 14 | 5/6 | False |
| onion | Pune (Manjri) APMC | local | Local | 2025-12-04â€“2026-04-03 (34) | 121 | 87 | 13 | 5/6 | False |
| potato | Junnar | other | FAQ | 2023-01-01â€“2023-05-28 (34) | 148 | 114 | 11 | 5/6 | False |
| tomato | Junnar (Otur) | local | FAQ | 2023-12-19â€“2025-01-06 (33) | 385 | 352 | 70 | 5/5 | False |
| cabbage | Pune APMC | other | Local | 2025-12-07â€“2026-04-20 (33) | 135 | 102 | 16 | 5/5 | False |
| potato | Junnar (Narayangaon) APMC | other | Local | 2025-12-01â€“2026-04-15 (33) | 136 | 103 | 13 | 5/5 | False |
| tomato | Pune APMC | local | Local | 2025-12-09â€“2026-04-20 (32) | 133 | 101 | 13 | 5/5 | False |
| brinjal | Pune (Moshi) APMC | other | Local | 2025-12-04â€“2026-04-16 (31) | 134 | 103 | 13 | 5/5 | False |
| brinjal | Khed (Chakan) APMC | other | Local | 2025-12-10â€“2026-04-19 (31) | 131 | 100 | 22 | 5/5 | False |
| brinjal | Junnar (Narayangaon) APMC | other | Local | 2025-12-04â€“2026-04-19 (30) | 137 | 107 | 20 | 4/5 | False |
| brinjal | Pune (Khadiki) APMC | other | Local | 2025-12-07â€“2026-04-20 (29) | 135 | 106 | 28 | 4/5 | False |
| cabbage | Junnar (Otur) APMC | other | Local | 2025-12-07â€“2026-04-19 (29) | 134 | 105 | 21 | 4/5 | False |
| potato | Pune APMC | local | Local | 2025-12-07â€“2026-04-20 (29) | 135 | 106 | 17 | 4/5 | False |
| potato | Pune (Moshi) APMC | local | Local | 2025-12-12â€“2026-04-06 (29) | 116 | 87 | 13 | 4/5 | False |
| cabbage | Khed (Chakan) APMC | other | Local | 2025-12-10â€“2026-04-19 (28) | 131 | 103 | 19 | 4/5 | False |
| onion | Pune (Khadiki) APMC | local | Local | 2025-12-11â€“2026-04-20 (27) | 131 | 104 | 27 | 4/5 | False |
| potato | Junnar | local | Local | 2025-01-26â€“2025-09-14 (26) | 232 | 206 | 87 | 4/4 | False |
| onion | Khed (Chakan) APMC | other | Local | 2025-12-09â€“2026-04-17 (26) | 130 | 104 | 16 | 4/4 | False |
| potato | Khed (Chakan) APMC | other | Local | 2025-12-23â€“2026-04-19 (24) | 118 | 94 | 19 | 4/4 | False |
| cabbage | Pune (Khadiki) APMC | other | Local | 2025-12-14â€“2026-04-19 (23) | 127 | 104 | 28 | 3/4 | False |
| brinjal | Pune APMC | other | Local | 2025-12-04â€“2026-04-17 (23) | 135 | 112 | 20 | 3/4 | False |
| onion | Junnar (Narayangaon) APMC | other | Local | 2025-12-07â€“2026-04-10 (23) | 125 | 102 | 23 | 3/4 | False |
| potato | Pune (Khadiki) APMC | local | Local | 2025-12-07â€“2026-04-20 (22) | 135 | 113 | 29 | 3/4 | False |
| cabbage | Khed APMC | other | Local | 2025-12-16â€“2026-04-13 (21) | 119 | 98 | 28 | 3/4 | False |
| tomato | Khed (Chakan) APMC | other | Local | 2025-12-31â€“2026-04-19 (21) | 110 | 89 | 19 | 3/4 | False |
| tomato | Pune (Khadiki) APMC | local | Local | 2025-12-26â€“2026-04-19 (19) | 115 | 96 | 22 | 3/3 | False |
| tomato | Junnar (Narayangaon) APMC | local | Local | 2026-01-22â€“2026-04-13 (17) | 82 | 65 | 34 | 3/3 | False |
| potato | Junnar (Otur) APMC | local | Local | 2025-12-08â€“2026-04-19 (16) | 133 | 117 | 28 | 2/3 | False |
| onion | Junnar (Alephata) APMC | other | Local | 2025-12-07â€“2026-04-10 (16) | 125 | 109 | 21 | 2/3 | False |
| onion | Baramati | red | Local | 2025-01-27â€“2025-03-12 (15) | 45 | 30 | 7 | 2/3 | False |
| tomato | Junnar (Otur) | local | Local | 2025-03-24â€“2025-09-29 (14) | 190 | 176 | 79 | 2/3 | False |
| onion | Junnar (Otur) | red | Local | 2025-01-30â€“2025-09-04 (14) | 218 | 204 | 91 | 2/3 | False |
| potato | Pune (Pimpri) | local | Local | 2025-01-26â€“2025-07-10 (13) | 166 | 153 | 99 | 2/2 | False |
| cabbage | Manchar APMC | other | Local | 2026-01-22â€“2026-04-14 (13) | 83 | 70 | 27 | 2/2 | False |
| onion | Junnar (Otur) APMC | other | Local | 2025-12-04â€“2026-04-05 (12) | 123 | 111 | 31 | 2/2 | False |
| potato | Pune (Pimpri) | local | FAQ | 2023-12-16â€“2025-01-26 (10) | 408 | 398 | 299 | 1/2 | False |
| brinjal | Khed | other | Local | 2025-01-28â€“2025-03-06 (9) | 38 | 29 | 15 | 1/2 | False |
| potato | Pune (Pimpri) | other | FAQ | 2023-02-01â€“2023-03-01 (9) | 29 | 20 | 13 | 1/2 | False |
| potato | Junnar APMC | local | Local | 2025-12-11â€“2026-04-16 (8) | 127 | 119 | 35 | 1/2 | False |
| brinjal | Manchar APMC | other | Local | 2026-01-26â€“2026-03-17 (7) | 51 | 44 | 23 | 1/2 | False |
| onion | Indapur | other | FAQ | 2023-06-19â€“2024-06-21 (6) | 369 | 363 | 210 | 1/1 | False |
| onion | Junnar APMC | other | Local | 2025-12-25â€“2026-04-19 (6) | 116 | 110 | 42 | 1/1 | False |
| tomato | Junnar (Narayangaon) | other | FAQ | 2023-07-18â€“2023-10-29 (6) | 104 | 98 | 45 | 1/1 | False |
| potato | Manchar | local | Local | 2025-02-02â€“2025-09-11 (5) | 222 | 217 | 146 | 1/1 | False |
| potato | Manchar APMC | other | Local | 2026-01-26â€“2026-03-16 (5) | 50 | 45 | 15 | 1/1 | False |
| potato | Pune (Pimpri) APMC | local | Local | 2026-02-06â€“2026-02-28 (4) | 23 | 19 | 15 | 1/1 | False |
| tomato | Manchar APMC | other | Local | 2026-01-22â€“2026-04-19 (4) | 88 | 84 | 52 | 1/1 | False |
| onion | Pune (Pimpri) | red | FAQ | 2023-03-25â€“2024-05-30 (3) | 433 | 430 | 249 | 0/1 | False |
| onion | Junnar (Otur) | red | FAQ | 2025-01-16â€“2025-01-23 (3) | 8 | 5 | 4 | 0/1 | False |
| onion | Manchar APMC | other | Local | 2026-02-08â€“2026-04-14 (3) | 66 | 63 | 54 | 0/1 | False |
| onion | Junnar | local | FAQ | 2023-01-27â€“2023-05-16 (3) | 110 | 107 | 71 | 0/1 | False |
| tomato | Junnar (Narayangaon) | other | Local | 2025-04-19â€“2025-04-22 (2) | 4 | 2 | 3 | 0/1 | False |
| onion | Junnar (Otur) APMC | red | Local | 2026-01-22â€“2026-01-30 (2) | 9 | 7 | 8 | 0/1 | False |
| onion | Baramati | other | FAQ | 2023-05-15â€“2023-05-18 (2) | 4 | 2 | 3 | 0/1 | False |
| onion | Pune (Pimpri) | other | FAQ | 2024-11-16â€“2024-11-16 (1) | 1 | 0 | 0 | 0/1 | False |
| onion | Nira | other | FAQ | 2024-02-17â€“2024-02-17 (1) | 1 | 0 | 0 | 0/1 | False |
| onion | Indapur APMC | other | Local | 2025-12-30â€“2025-12-30 (1) | 1 | 0 | 0 | 0/1 | False |
| onion | Junnar (Otur) | local | Local | 2025-03-07â€“2025-03-07 (1) | 1 | 0 | 0 | 0/1 | False |
| onion | Pune (Pimpri) | other | Local | 2025-11-03â€“2025-11-03 (1) | 1 | 0 | 0 | 0/1 | False |
| onion | Indapur APMC | red | Local | 2026-03-16â€“2026-03-16 (1) | 1 | 0 | 0 | 0/1 | False |
| potato | Manchar APMC | local | Local | 2026-03-15â€“2026-03-15 (1) | 1 | 0 | 0 | 0/1 | False |
| tomato | Pune (Khadiki) | other | FAQ | 2023-03-24â€“2023-03-24 (1) | 1 | 0 | 0 | 0/1 | False |
| potato | Junnar (Alephata) | other | FAQ | 2023-03-14â€“2023-03-14 (1) | 1 | 0 | 0 | 0/1 | False |

Detailed gap/target-pair/split records: ignored data/processed/mandi/series-readiness.json. Calendar absences are unexplained, not automatically holidays. This mirror is already aggregated/processed; original individual transactions and prior cleaning cannot be reconstructed. No price/series interpolation or mixed-market inflation was applied. Latest archive data is not current. Fresh official updates remain blocked by credentials/connectivity/access restrictions.
