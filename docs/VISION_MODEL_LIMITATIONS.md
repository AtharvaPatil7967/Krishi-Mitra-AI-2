# Vision model limitations

- Screening is a research preview for potato and tomato. The checkpoint had 91.9% forced top-1 accuracy internally and 40.9% on the small historical PlantDoc sample. The single-site potato pilot showed that accepted labels can be wrong on a new source.
- Healthy is a supported model label for the visible leaf. Hidden, early or unsupported conditions require independent assessment.
- The interface asks the farmer to select a supported crop and checks that crop against the model label. Selecting Potato withheld all labels in the potato pilot. The workflow returned no coverage on the 24 supported pilot images. It rejects very dark, very bright and low-detail images. General non-plant rejection, unknown-crop identification, field blur sensitivity and mixed-leaf observations remain unvalidated. A clear but unfamiliar image can still produce a confident wrong label.
- Scores are uncalibrated softmax and are displayed only for a returned model label. There is no reviewed management guidance in the response. Recommend a clearer single-leaf photo after abstention and a qualified agricultural expert for further assessment.
- The Bangladesh pilot has publisher labels and a single station. Its file names identify originals imperfectly and the archive lacks a capture-group map. No new independent promotion holdout has been approved.
- CPU preparation shifts work from the first upload to service startup. The API still uses one inference slot and a finite response deadline. A client timeout does not terminate already running CPU inference.

[External evaluation](VISION_EXTERNAL_EVALUATION_REPORT.md) · [Performance](VISION_INFERENCE_PERFORMANCE.md)
