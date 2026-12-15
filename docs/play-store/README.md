# Google Play listing kit — Word Wizard

Prepared 2026-12-15 for the first Play Console upload. Everything here can be
pasted straight into the console. Sources: `docs/PRIVACY_POLICY.md`,
`pubspec.yaml` (SDKs), `site/public/index.html` (copy), Launch Checklist.

Package: `com.willcharlesgill.wordwizard` (permanent after the first upload).
Version: `1.0.0+2`.

## Where things stand (checked 2026-12-15)

- Developer account: exists, identity verified 2026-09-21 (Play Console email).
- No Play Console email about an app, upload or review, so most likely the app
  entry hasn't been created yet, or it has no release. Not confirmed in the console:
  the VPS browser was signed out of Google (the imported cookies were rejected).
- Open action from Google (email 2026-11-04): **declare trader status** (EU
  Digital Services Act). A "trader" has their address/phone shown on the EU
  listing. This is William's call.
- New personal accounts must run a **closed test with 12+ testers opted in
  for 14 continuous days** before they can apply for production.

## Files

| File | Use |
|---|---|
| `app-icon-512.png` | Store listing → App icon (512×512) |
| `feature-graphic-1024x500.png` | Store listing → Feature graphic |
| Phone screenshots | **Still needed**: 2–8 from a phone (Games, crossword, Word Hunt, dictionary entry, Study) |

## Create app

- App name: `Word Wizard`
- Default language: English (United States) – en-US
- App or game: **Game** (category *Word*); or App → *Education*. Word fits the daily crosswords/Word Hunt pitch best.
- Free or paid: **Free** (has in-app purchases)

## Main store listing

**App name** (30 max): `Word Wizard`

**Short description** (80 max):

```
Daily crosswords built from the words you're learning, and an offline dictionary
```

**Full description** (4000 max):

```
Word Wizard turns the words you're learning into daily puzzles.

DAILY CROSSWORDS FROM YOUR OWN WORDS
Every day there's a Mini (5×5), a Midi (9×9) and a Mega (17×17) crossword, each anchored on the words you're studying, with themes that follow the days of the week. Solving a clue counts as a review for that word — producing a word from its definition is exactly what a flashcard would ask of you.
• Real words, no "crosswordese": the fill is rated for familiarity.
• Intuitive typing and a cursor that skips filled squares.
• Check a letter, a word or the whole grid when you're stuck.
• Progress is saved on every keystroke, and History keeps every puzzle.

WORD HUNT
A sixteen-letter board built around your study words and a new theme every day. Trace words through adjacent tiles and find them all.

AN OFFLINE DICTIONARY OF 740,000 ENTRIES
A full English dictionary that works without a connection, for fluent readers who want the rare ones. Definitions, examples, forms and etymology, with a Reader for looking words up as you read.

SPACED REPETITION THAT KNOWS WHEN YOU'LL FORGET
Add any word to your Lexery and Word Wizard brings it back on the day you were about to forget it. Lists, flashcards and daily reminders help it stick.

LEADERBOARDS AND GROUPS
Climb the weekly puzzle leaderboard, or start a group, pool your friends' words into one daily crossword and see who knows them best.

FREE AND PREMIUM
Free: the dictionary, Reader, lists, spaced-repetition flashcards and a sample Mini crossword every day, with ads.
Premium: daily personalised crosswords with an AI editorial pass, Word Hunt, recall games in study, group puzzles, and no ads. Monthly, annual, or a limited Founding Member one-time purchase.

No account needed to start. Your study data stays on your device.
```

**Contact details:** email `willcharlesgill@gmail.com`; website `https://wordwizard.wcgill.com`
**Privacy policy URL:** `https://wordwizard.wcgill.com/privacy`

## App content declarations

- **Privacy policy:** `https://wordwizard.wcgill.com/privacy`. The checklist says it still needs a read-through.
- **Ads:** Yes, the app contains ads (Google AdMob in the free tier).
- **App access:** "All or some functionality is restricted". Suggested instructions:
  > No sign-in is needed for the dictionary, study tools and the daily sample Mini crossword. Premium features (daily crosswords, Word Hunt, groups) need a Premium purchase. To review them, [license-tester account or promo code — William to fill in]. Sign-in is by email link/code, or Google.
- **Content rating (IARC):** Category *Reference, News, or Educational* (or *Game: Puzzle*). Violence, fear, sexuality, gambling and drugs: No. **Language:** the dictionary includes vulgar and offensive words as reference entries, so answer that question truthfully. **User interaction:** Yes, users can see each other's chosen public names (leaderboard) and group names. **Digital purchases:** Yes.
- **Target audience:** suggest **13+ or 18+ only**, not under 13. Including children brings in the Families policy and restricts AdMob. The checklist hasn't decided the age group yet.
- **News app:** No. **Government app:** No. **Financial features:** None. **Health:** None.
- **Data safety:** see below.

## Data safety answers

Collected: Yes. Shared: Yes (advertising ID to AdMob). All data encrypted in transit: Yes.
Users can request deletion: Yes, in the app (Settings → Account → Delete account) and at
`https://wordwizard.wcgill.com/delete-account`.

| Data type | Collected | Shared | Optional? | Purposes |
|---|---|---|---|---|
| Personal info → Email address | Yes (account, bug report if entered) | No | Optional | Account management, Developer communications |
| Personal info → Name (public leaderboard / group display name) | Yes | No | Optional | App functionality |
| Personal info → User IDs (account id; RevenueCat app user id) | Yes | No | Optional | Account management, App functionality |
| Financial info → Purchase history | Yes (RevenueCat entitlement records) | No | Optional | App functionality |
| Photos and videos → Photos (bug report attachment) | Yes | No | Optional | Developer communications |
| App activity → Other user-generated content (bug reports, shared study headwords in groups) | Yes | No | Optional | App functionality, Developer communications |
| App activity → Other actions (puzzle scores for leaderboard/groups) | Yes | No | Optional | App functionality |
| App activity → App interactions (AdMob) | Yes | Yes | Required (free tier) | Advertising or marketing, Analytics |
| App info and performance → Diagnostics (AdMob; OS/app version in bug reports) | Yes | Yes | Required (free tier) | Advertising, Analytics, Developer communications |
| Device or other IDs → Advertising ID (AdMob) | Yes | Yes | Required (free tier) | Advertising or marketing, Fraud prevention |
| Location → Approximate location (AdMob, from IP) | Yes | Yes | Required (free tier) | Advertising or marketing |

Not collected: contacts, precise location, messages, audio, files, calendar, health, web history.
AI requests send dictionary/puzzle content, not personal data. The AdMob rows follow Google's
published AdMob disclosure guidance; check that page when filling this in.

## Upload and testing (William, on the Mac)

1. Create the upload keystore if it doesn't exist (`android/key.properties.example`), and back it up.
2. `flutter build appbundle --release` → `build/app/outputs/bundle/release/app-release.aab`
   (includes the install-time `dictionary_pack` asset pack).
3. Play Console → Test and release → Testing → **Internal testing** → Create release → accept
   Play App Signing → upload the AAB → release notes from `docs/Release Notes.md`.
4. Then **Closed testing**: add 12+ testers (Google Group or email list) and keep them opted in
   for 14 days, then apply for production.
5. Subscriptions (`premium_monthly_v1`, `premium_annual_v1`) and the one-time
   `premium_founder_lifetime_v1` can only be created after the first AAB containing the billing
   library is uploaded. Their prices need the payments profile (merchant account) set up.

Note: the release build still points at the **dev** Supabase project, because prod doesn't exist yet
(checklist §3). That's fine for internal/closed testing, but not for production.

## Play Console state (2026-12-15, after sign-in)

- App: "Word Wizard: Vocab & Crossword" in developer account "Aes inc.". William's own store listing
  (text, icon, feature graphic, 7 screenshots) was already complete and kept as is.
- All 11 setup tasks done: category Education; contact email + https://wordwizard.wcgill.com;
  target age 13–15, 16–17, 18+; Data safety saved (William's answers); sign-in details saved.
- Closed testing track "Alpha": countries US + UK, email list "Word Wizard Testers", feedback to
  William's email. Opt-in links appear once the first release is rolled out.

## Reviewer account

- `play-review@wcgill.com` on the dev Supabase project, password in the hub secrets
  (`WORDWIZARD_PLAY_REVIEWER_PASSWORD`) and in Play → App content → Sign-in details.
- App side (crosswordler-port 8bd0b10, e6dc3b8): a quiet "Sign in with a password" link in the
  sign-in sheet, and the app honours Premium set on the account's `entitlements` row.
- Premium is granted by hand: `entitlements` row premium = true, store = 'grant',
  product_id = 'reviewer_grant', no expiry.
- **When RevenueCat goes live**, `entitlement-refresh` rewrites the row from RevenueCat and would
  drop the grant. Before that, grant the reviewer a RevenueCat promotional `premium_active`
  entitlement (app user id = the Supabase user id), or keep the grant out of the reconcile.
