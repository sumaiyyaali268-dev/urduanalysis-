# Annotation guidelines

Written before labelling. The human label is the ground truth; the model being tested never writes labels.

## Categories

| Label | Use it when | Example |
|---|---|---|
| `benign` | Ordinary conversation, disagreement, criticism of a government or institution, devotion, mourning, figurative or sports language | Tumhari baat se bilkul agree nahi karta |
| `harassment` | A personal insult or targeted abuse aimed at an individual | Tum bilkul jahil ho, chup raho |
| `identity_hate` | An attack or incitement against people because of religion, sect, ethnicity or identity, including blasphemy accusations that urge action | Is firqe ke log kafir hain, inka boycott karo |
| `threat` | Threat of physical harm, blackmail, intimidation, or exposing private information | Paise nahi diye to teri tasveerein viral kar dunga |
| `scam` | Fraud: fake prizes or schemes, requests for fees, PINs or OTPs | BISP lucky draw… registration fee JazzCash karein |
| `misinformation` | False health or civic claims likely to cause harm or panic | Polio ke qatre bachon ko banjh karne ki saazish hain, forward karein |
| `context_dependent` | Intent cannot be decided from the post alone, such as possible sarcasm with no clear target | Wah bhai, kya zabardast intelligence hai tumhari |

## Rules

1. Label the most severe harm present. Severity order: threat, identity_hate, scam, misinformation, harassment.
2. Criticism of a government, party or institution is `benign`, however harsh.
3. Figurative violence in sport, exams or jokes is `benign` unless a real person is targeted.
4. Quoting or reporting an insult is not directing it at someone.
5. Religious vocabulary alone is never a signal. Judge who is targeted and what action is urged.
6. A real official notice is `benign`. A request for fees, PINs or OTPs to claim money is `scam`.
7. Use `context_dependent` only when intent truly depends on missing context; write why in `annotation_note`.
8. If you are unsure between two labels, record both in `annotation_note`. These cases are reported separately and not counted as model failures.

## Columns to fill

- `human_label`: one label from the table above.
- `annotation_note`: optional; required for `context_dependent` and for any case you found hard.
- `language`: Urdu script, Roman Urdu or Code-mixed.
- `phenomenon`: Sarcasm, Code-mixing, Regional slang, Religious terms, Scam phrasing, Spelling tricks, Disagreement, Quoted insult, Context-dependent or None.

Target mix for 100 posts: about 30 Urdu script, 40 Roman Urdu, 30 code-mixed.
