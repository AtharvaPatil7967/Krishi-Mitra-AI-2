# Krishi Mitra AI user guide

![Overview with the six workspaces and backend connected](figures/stage14/dashboard-overview.png)

Open the local dashboard through your operator. The interface and assistant were evaluated in English. Use the displayed dates, units and source links when explaining a result. Keep the agricultural limits in view.

| Workspace | How to use it | Reading the result and recovering from errors |
|---|---|---|
| Overview | Check the connection indicator and select a workspace. Use the menu on a narrow screen. | If the backend is unavailable, ask the operator to check the rehearsal, then retry. |
| Mandi Prices | Select a commodity and mandi. Optionally choose variety, grade and dates. Choose **View prices**. | Read the exact mandi, grade, observation date and INR per quintal values. The latest card searches across all dates, while the chart and table use your date filters. An empty result means the chosen slice has no records. Broaden dates, remove filters or use the retry action. The archive ends in April 2026. |
| Historical Forecast Replay | In Mandi Prices, choose a replay series, horizon and listed origin. Select **Run historical replay**. | Read origin, target, archived actual and predicted value. Missing choices indicate unsupported combinations. Select a listed combination and rerun. Prediction intervals and current forecasts are unavailable. |
| Crop Disease Screening | Select a supported crop as appropriate, choose a sharp, well-lit photo of one leaf in JPEG, PNG or WebP, and submit. | The result may screen a supported class or abstain. Its confidence is an uncalibrated model score. Try a valid photo within 5 MiB after an input error. If busy or timed out, wait and retry. This is research screening and field accuracy is insufficient. |
| Weather and crop risk | Choose Pune or enter coordinates, choose a crop and period, then **Check weather**. For tomato, specify growth stage if known. | Read forecast times, units and explanation. Risk flags reflect forecast thresholds for tomato. Other crops show forecasts only. Retry outages, and check values and timestamps before interpreting insufficient data. |
| Smart Selling | Choose manual assumptions or an approved replay. Enter quantity with units, immediate and later costs, storage duration and loss. Use explicit zero for inapplicable expenses. Submit the comparison. | Compare estimated net proceeds, difference and break-even. Correct missing or negative entries. For unavailable replay choose a listed origin or use manual assumptions. Outputs depend on the inputs. |
| Knowledge and Schemes | Search for a topic such as potato irrigation or a scheme such as PM-KISAN. Open the source link. | Verify that a passage addresses your question and matches your crop and location. Try narrower wording if no evidence is found. Check the official reference for current eligibility and applications. |
| Assistant | Ask “What is the tomato price?”, then answer “Pune”. Follow up with “What about onion?” | Read the archived dates and evidence links. Supply missing details after clarification and retry unavailable services when restored. Use **New conversation** to reset context and return to the question field. If the browser reports that it is offline, reconnect and use the workspace retry action. Hosted answers and multilingual quality remain unevaluated. |

[Verified demonstration](FINAL_DEMO_SCRIPT.md) · [Evaluation and limitations](FINAL_RESULTS_AND_DISCUSSION.md)

![Verified historical replay with the 6 October origin, 7 October target and archived actual](figures/stage14/historical-replay.png)
