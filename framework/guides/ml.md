# ML and data work

- Start from the decision it changes and what each kind of mistake costs; pick metrics and thresholds from that. A simple baseline first; beat it before adding complexity.
- Leakage: splits respect time and group; features only from what was known at prediction time; preprocessing fitted on training data only; the test set is not tuned against.
- Data contract: grain, key, label time, units, ranges, categories, missing values, checked before training and serving.
- Reproducible from code, config, data version and seed. Record versions, metrics, artifact. Never overwrite a good artifact.
- Judge by slice, calibration, latency and cost, not one average. Look at actual errors; important ones become tests.
- Promotion rule set before looking at results. Same transformation code in training and serving, or tested equal.
- Serving: validate input, time out, fall back, return the model version. Roll out beside the old one, and be able to go back.
- Watch inputs, outputs, delayed labels. Someone owns each alert.
- Prompted models: an evaluation set with expected properties, run on every prompt or model change; cap cost; handle refusal, timeouts and malformed output; retrieved text is untrusted.
