# Hevy Labs rules & dates — verified 2026-12-13, rechecked 2026-12-16 (opening day)

## Deadline clarification (the two dates)

Two different dates were seen during setup, so both official pages were
re-read on 2026-12-13:

- **Official competition rules** (https://www.hevyapp.com/labs/rules/),
  section 02 "How to enter": *"The competition opens on 16 December
  2026. All entries must be submitted by 23:59 Pacific Standard Time
  (PST, UTC-8) on 16 January 2027. That's 07:59 UTC / 08:59 CET on
  17 January 2027."* → **2027-01-17 15:59 Beijing time (UTC+8).**
- **Developer portal Labs page** (https://developers.hevy.com/labs),
  re-read the same day: it describes Build / Test / Apply and links to
  the competition rules. **It does not state a 31 December 2026
  deadline, a demo-video requirement, or a public-GitHub requirement**
  in the text retrieved.

Conclusion: the "first round closes 2026-12-31" note from the browser
session could not be verified on either official page and is treated
as unverified. **Plan against the official rules: submit by
2027-01-17 15:59 Beijing time.** As a safety margin, aim to have a
submittable entry (deployed app + review application + form) ready by
late December anyway, because integration review timing is outside our
control.

## What the official rules actually require

- Age 18+, valid Hevy account, worldwide entry; prize paid in euros by
  international bank transfer within 30 days of eligibility/payment
  details (section 12). Tax is the winner's responsibility.
- Build with the Hevy API via an OAuth app; initially up to 10 Hevy
  accounts can connect for testing without review (section 02).
- Submit via the official Hevy Labs submission form, after applying for
  any required integration review in the Developer Portal. The form
  asks for project info, main award category, a working link or
  installation instructions, testing instructions and supporting
  materials (section 05). Judges must be able to test with their own
  Hevy accounts.
- Never include private API keys, OAuth secrets, access tokens or user
  credentials in the submission (section 05).
- AI-assisted development tools are explicitly allowed (section 03).
- One main award category per project. We enter **Best Insight**
  (€1,000): "Sound reasoning that is honest about what the data can
  and cannot say. A strong entry should lead to an actionable
  decision, such as adjusting the next session…" (section 08).
  Community Choice (€1,500) and Staff Favorite (€2,500) are automatic;
  max combined €5,000 (section 07).
- Community Choice counts connected accounts at 23:59 PST on
  19 January 2027; winners announced 20 January 2027 (sections 09, 12).
- Promotion (trailer, social posts) is encouraged, not mandatory
  (section 11). A demo video is therefore supporting material, not a
  stated requirement — we will still prepare one.

## OAuth / API facts used in code

From https://developers.hevy.com/authentication (read 2026-12-13):
authorize at `https://hevy.com/oauth/authorize` (client_id,
redirect_uri, random state), code is single-use and expires in
10 minutes, exchange server-side at `POST https://hevy.com/api/token`,
access token valid 1 hour, refresh tokens rotate on every use.
`GET https://api.hevyapp.com/v1/workouts?page=&pageSize=` needs the
`read-workout` scope. Our app's scopes: read-workout, read-routine,
modify-routine, read-exercise, read-profile.

TODO(verify with a real account): full workout response schema and
pageSize limits are not on the authentication page; field mapping in
`src/adapter.py` is defensive and must be confirmed against Mill's own
account before submission.

## Recheck 2026-12-16 (opening day)

- Official rules page unchanged in substance: opens 16 Dec 2026,
  deadline 23:59 PST 16 Jan 2027 (= 2027-01-17 15:59 Beijing),
  Best Insight €1,000, Community Choice counted 23:59 PST
  19 Jan 2027, winners 20 Jan 2027, max combined €5,000,
  up to 10 connected accounts before integration review,
  judges test with their own accounts, no secrets in submission.
- Developer portal Labs page now states the intake explicitly:
  "a live link or install the judges can use, a repo and three
  screenshots". Repo and three screenshots are ready; the live
  link is the remaining gap (Vercel deploy paused at phone
  verification per Mill, 2026-12-15).
- Connected account mill0910 still has 0 workouts (structure-only
  read, HTTP 200, 2026-12-16), so inner field mapping remains
  defensively implemented and unverified against real data.
