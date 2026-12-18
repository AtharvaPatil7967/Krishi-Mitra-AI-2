# Phase D multilingual strategy

Keep English as the measured user experience. Research and assistant currently abstain when untranslated Devanagari appears in an English query rather than dropping those tokens and acting on the English remainder. The assistant returns its existing English scope notice. This guard does not detect unreviewed Romanized input reliably. Language quality remains unevaluated.

In the offline review workflow, alias entries carry language, entity kind, exact alias, canonical ID, review state, reviewer, date and evidence. NFC normalization and casefolding are used only to find an approved exact alias. Ambiguity, missing approval or conflicting IDs return no mapping. Keep agricultural species, district and state, exact mandi/yard, variety and grade as distinct identity types. Never expand a Pune alias to imply Pimpri or Manjri.

Review Hindi, Marathi, code-mixed and Romanized forms with native speakers and competent agricultural reviewers. Before using any translation, verify units, numerals, dates, crop/disease names, trial setting, risk level and temporal scope. Retain original source language and citation. Check translation rights and mark draft translation clearly. Do not infer support from translation. [Language evaluation](ENHANCEMENT_D_MULTILINGUAL_EVALUATION.md)
