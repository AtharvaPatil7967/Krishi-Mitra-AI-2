# Voice interaction architecture

The assistant has a local voice availability panel next to its existing manual question input. The provider interface represents local-only eligibility, explicit permission, ready, recording, transcribing, cancelled and unavailable states. A future eligible adapter receives the chosen locale, an abort signal and a recording limit. A returned transcription would enter the editable question field. Submission would remain the existing explicit Send action.

The installed adapter reports unavailable and exposes no recording control. Its start method fails closed. No external or unreviewed browser speech service is registered and no model is downloaded. Voice recognition, audio playback and speech quality require a separately authorized and verified local adapter.
