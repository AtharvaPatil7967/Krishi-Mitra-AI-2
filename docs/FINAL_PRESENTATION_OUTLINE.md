# Technical presentation outline

## 1. Project title

- Evidence-based decision support
- Indian agricultural context
- Local research scope

**Visual** · Use the verified Overview screen.

**Speaker note** · Introduce the system as a way to inspect evidence and compare scenarios.

## 2. Problem statement

- Dated prices are difficult to interpret
- Weather evidence is fragmented
- Model uncertainty affects decisions

**Visual** · Show the current limitations table.

**Speaker note** · Explain why explicit scope matters when a farmer is weighing an action.

## 3. Project objectives

- Unify workflows
- Preserve source IDs and dates
- Measure errors and abstention

**Visual** · Use the stage overview.

**Speaker note** · Describe what the learner can inspect in each workspace.

## 4. Existing challenges

- Sparse market series
- Field image distribution shift
- Access and rights constraints

**Visual** · Use the archive coverage summary.

**Speaker note** · Connect data quality and rights to operational limits.

## 5. Proposed solution

- Archive and historical replay
- Screening, weather and selling
- Retrieval and tool-assisted chat

**Visual** · Use dashboard navigation.

**Speaker note** · Walk through capabilities from the farmer's perspective.

## 6. Architecture

- One FastAPI worker
- PostgreSQL and CPU assets
- Operator-only report

**Visual** · Use final architecture figures A and J.

**Speaker note** · Trace a browser request and describe the private evaluation boundary.

## 7. Technology stack

- React and TypeScript
- FastAPI and PostgreSQL
- PyTorch, classical models and FAISS

**Visual** · Use final stack table.

**Speaker note** · Explain the benefit of typed interfaces and CPU-compatible dependencies.

## 8. Data and preprocessing

- 35,479 selected market rows
- Physical-leaf grouping
- Licensed research excerpts

**Visual** · Use data provenance table.

**Speaker note** · Distinguish event dates, acquisition times and source revisions.

## 9. Historical forecasting

- Past-only features and time splits
- Six methods and validation selection
- Eleven approved replay combinations

**Visual** · Use historical comparison chart.

**Speaker note** · Explain what matched historical targets can show and where prospective evidence is missing.

## 10. Disease screening

- Frozen MobileNetV3-small
- Uncalibrated confidence and abstention
- 91.86% internal and 40.91% external

**Visual** · Use actual confusion matrices.

**Speaker note** · Explain why the external result restricts field use.

## 11. Weather and selling

- Hourly model forecast
- Two tomato exposure rules
- Decimal scenario arithmetic

**Visual** · Use the documented selling example.

**Speaker note** · Trace the requested inputs to the threshold explanation and break-even result.

## 12. RAG and assistant

- Twenty approved passages
- Eight typed adapters
- Hosted performance unevaluated

**Visual** · Use architecture figures H and I.

**Speaker note** · Trace a retrieval citation and a clarification turn.

## 13. Frontend and integration

- Six React workspaces
- Responsive browser checks
- Loopback same-origin bundle

**Visual** · Use the verified local UI.

**Speaker note** · Demonstrate a dated price row and source link.

## 14. Evaluation and limits

- Held-out model evidence
- Local response and citation checks
- Regression counts and limitations

**Visual** · Use the private operator snapshot.

**Speaker note** · Keep engineering tests, curated query performance and agricultural outcomes in context.

## 15. Conclusion and future scope

- Local roadmap complete after acceptance
- Protected staging gates outstanding
- Prioritize agricultural validity and usability

**Visual** · Use the enhancement roadmap.

**Speaker note** · Close with verified scope and what evidence would justify broader use.

[Verified visuals and architecture](FINAL_ARCHITECTURE.md) · [Results](FINAL_RESULTS_AND_DISCUSSION.md) · [Live demo](FINAL_DEMO_SCRIPT.md)
