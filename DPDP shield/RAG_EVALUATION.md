\# RAG Evaluation



\## Purpose



DPDP Shield includes an experimental assistant that searches a local

DPDP Act PDF and can ask a local Qwen model to draft an answer.



The assistant is a prototype. It is not legal advice and does not

guarantee DPDP compliance.



\## Current approach



\- The PDF is split into text chunks with PDF page numbers.

\- A keyword search ranks the chunks.

\- For the top match, the assistant also includes neighboring chunks

&#x20; from the same PDF page.

\- Qwen receives those passages and the question.

\- The interface displays the passages so the user can review them.



The search includes a small manual group of related terms, such as

“delete” and “erasure.” It is not semantic search.



\## Tests performed



These are a few exploratory examples, not a general accuracy score.



\- An erasure question retrieved a relevant passage on PDF page 10.

\- A question using “delete” also retrieved that passage after related

&#x20; search terms were added.

\- A bicycle-repair question returned no keyword matches, so the

&#x20; program did not call Qwen.

\- A Data Fiduciary definition question produced an answer matching

&#x20; the displayed definition in one test.

\- Three retrieval regression tests passed.



\## Observed limitations



\- Qwen sometimes omitted a consent-related qualification even when

&#x20; the relevant passage was included in its context.

\- Qwen sometimes omitted source labels or cited a source that did

&#x20; not support every part of its answer.

\- A quote can match a passage but still be incomplete or irrelevant.

\- Keyword search can miss relevant passages or rank unrelated ones.

\- Using only the top match and its same-page neighbors can miss

&#x20; relevant information elsewhere.

\- Text extraction and chunk boundaries can split sentences.

\- A “no matches” result does not prove information is absent.

\- Tests with Qwen2.5 1.5B and 3B on a few questions did not establish

&#x20; a reliable winner. The current GUI defaults to 1.5B.



Users must review the original source and should not rely on AI

drafts as legal advice.



\## Remaining work



\- Run and record the full project test suite.

\- Expand evaluation with more questions and manually checked sources.

\- Improve retrieval and citation handling.

\- Test the complete application and document packaging steps.

