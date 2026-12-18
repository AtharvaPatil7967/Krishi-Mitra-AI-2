# Prospective segmentation study

First establish independently adjudicated leaf and lesion masks, repeated views, reliable identities, inter-reviewer agreement and a site-held-out protocol. Predefine acceptance thresholds with agronomists and evaluate uncertainty by site and plant. Training requires separate authorization.

Compare a classical color and edge baseline against a small U-Net with encoder–decoder skip connections, a lightweight DeepLabV3+ with multiscale context and a compact SegFormer using multiscale transformer features. Profile CPU memory and latency at matched resolutions, including preprocessing and mask reconstruction. Skip tensors, dilated feature maps and attention each warrant separate memory measurements.

Start with synthetic translation, scale, viewpoint and illumination controls. Evaluate registration with held-out landmarks and reject occluded or ambiguous pairs. Report alignment failures over attempted pairs, abstention and coverage by site, crop and capture condition. Compute intersection over union, Dice, lesion precision and recall, absolute affected-area percentage-point error within visible leaf masks, and absolute error in paired change against blinded reviewer estimates. Report CPU latency distributions and uncertainty intervals. Require independent external replication before any farmer-facing progression result. Pixel change alone cannot establish disease, treatment response or yield loss.

