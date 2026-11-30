# What the Reviewer View screen shows, and where the patent says it

Patent: US 12432420 B2, "Content Sharing Platform Channel Review Using A Virtual Assistant", Google LLC.
Filed 16 January 2024, granted 30 September 2025. Paragraph numbers below are from the "Detailed
Description" section. Read it at https://patents.google.com/patent/US12432420B2/en.

**A patent shows what was filed, not what YouTube runs.** Nothing here says YouTube uses this system, how
often, or on which channels. The screen follows the layout of FIG. 3 and is drawn from scratch; the figure is not copied.

## In the patent, and drawn in the view

| Screen part | Patent | What the view puts there |
|---|---|---|
| Reviewer actions 310 (top bar, FIG. 3) | [47] | Inert tabs (dashboard, policy review, insights, videos, internal reviewer comments, playlists), "Summary of actions", "Submit review" |
| Channel information 320 | [48] | Name, age rating, language, subscribers, contact email, channel segment, status, start date, visibility. What is public is filled in; the rest says why it is empty |
| Policy information 330 | [49] | The policy under review. Violation and report counts and policy scores are shown as "not visible from outside" |
| Account information 340 | [50], [51] | Only what the owner tells the skill. Otherwise "Not provided" |
| Channel description 350 | [52] | The channel description and links |
| Virtual assistant panel 360 | [53], [54] | The chat: output area 362, questions 368 on the left, responses 369 on the right, input area 361 shown inert |
| The seven preset questions | [55] | Asked in the patent's own words, in the patent's order |
| Summary before the first question | claim 6, [79] | The assistant's opening summary |
| "Include external information" 370 | [57] to [60] | A checkbox, off by default as in the patent. When on, an off-platform identity and topic check |
| Historical review sessions 380 | [61] | "Not provided" unless the owner mentions earlier review mails |
| Answers from metadata and transcripts | claim 13, [80] | Every answer says which videos or transcripts it rests on |
| Labels suggested by the AI, confirmed by a human | [76], [86] | Stated as a feature of the patent; the view suggests none |
| Why a channel gets reviewed | [12] | Flagged for a violation, an owner asking for monetization, signs of misuse, or periodic re-review (context only) |

## Not in the patent, so not in the view

- **A confidence score, a probability, or a pass/fail verdict.** The patent mentions "policy scores" and a
  "viewer interaction score" and never defines either. The view computes neither.
- **How the answers are produced.** The patent says a generative model answers; it gives no prompts, no
  thresholds and no list of labels.
- **The videos panel.** FIG. 3 has no panel for the videos. They are laid out below the figure block, headed as
  an addition from the skill, because a reviewer sees them on the Videos tab.
- **The sample of 20 newest and 10 most viewed videos.** That is this skill's setting, based on YouTube's
  public statement that reviewers look at a channel's recent and most viewed videos. The patent only says
  "the last five videos" in one example question.
- **"What a reviewer would notice".** The skill's own read of the public data, labelled as such.
- **The look.** Colours, fonts and layout are Factum Club's, not YouTube's.

## What the skill cannot see

Violations and reports on record, policy scores, the contact email, the channel segment, account creation
place and date, last account activity, other channels on the account, earlier review sessions, whether
YouTube shows ads on a video, and the made-for-kids setting. Only the owner or YouTube can see them.
