# Evidence and citations

An agricultural search result is an attributed excerpt from an indexed abstract. The service builds its citation from the same SQL row selected by FAISS. The official URL, authors, publisher, title, publication date, verification timestamp, document/version/passage IDs, section or page, rights and character offsets travel together. The dashboard displays the study scope, date and attribution alongside the text. The source link opens the publisher's full abstract. Normalized whitespace and excerpt boundaries are the editorial changes. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

Only active, current and approved versions can appear in a result. A missing or inconsistent model/index produces HTTP 503. A working index without sufficient supporting material returns HTTP 200 with an empty passage list and an explicit warning. Similarity is an internal relevance score. Its value does not establish agronomic confidence or whether two fields share conditions.

Check mechanical traceability and substantive support separately. A correct document and offset can still lead to a passage missing the requested finding. The evaluation records both checks. Scheme references identify their official document and section. They carry no agricultural passage ID because their original summaries are outside the vector index.

This release shows retrieved text and generates no factual answers. A future assistant consuming these endpoints must preserve location, study period, comparator and uncertainty, distinguish partial support, and abstain when an excerpt does not establish the requested claim. A retrieved trial cannot establish the identity of a disease in a user's photo.
