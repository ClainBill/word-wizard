# Launch setup (Android first)

The one place that says how the production pieces fit together and the exact
values to type into each console. Written 2026-12-15; update it when a value
changes. Public identifiers only — every secret lives in hub secrets
(`hub secret list`) or `supabase/.env`, never here.

## How the pieces connect

```
App (release build, ENV=prod by default)
 ├─ Supabase lexery-prod ── Auth: email code/link (Resend SMTP, signin@wcgill.com),
 │                           Google (id token from the native picker)
 │                         ── Edge functions: AI, entitlements, founder, feedback
 ├─ Google Sign-In (Credential Manager) ── serverClientId = web OAuth client
 └─ RevenueCat SDK (app user id = Supabase user id)
        └─ Google Play Billing: premium_monthly_v1, premium_annual_v1,
                                premium_founder_lifetime_v1
RevenueCat ── webhook ──▶ revenuecat-webhook ──▶ entitlements row ──▶ app (AccountGrant)
```

Premium in the app = RevenueCat entitlement `premium_active` **or** the
server's `entitlements` row (premium, not expired). The webhook keeps that
row in step with RevenueCat. Manual grants (store reviewers, comps) live in
`premium_grants` and are folded into that row on every reconcile, so a
RevenueCat refresh can't take them away: `select public.grant_premium('play-review@wcgill.com', 'store_review');`
in the SQL editor of each project.

## Environments

| | dev | prod |
|---|---|---|
| Supabase | `pnbenhthybmszavtonrj` ("Word Wizard", us-east-2) | `ddxicixdjrdtsatlxjai` ("Word Wizard (prod)", us-east-2, Free plan, created 2026-12-15) |
| Builds | debug, or `--dart-define=ENV=dev` | every release build unless told otherwise |
| Values | `AppEnvironment._dev` | `AppEnvironment._prod` |

Bring a project to the repo's state (schema, functions, secrets, auth config
with the branded emails): `tool/launch/supabase_project.sh <ref>`.

## Certificates (Play Console → App integrity, read 2026-12-15)

| Key | SHA-1 | SHA-256 |
|---|---|---|
| App signing (current) | `59:FA:50:08:3A:61:E6:92:EB:EA:5C:B2:83:4E:4F:41:8B:BE:F2:67` | `13:5B:3C:99:7D:C8:71:73:27:CE:F8:DB:26:47:0D:EF:40:27:AC:A0:24:E2:14:F5:EA:5A:16:88:4A:8E:37:1D` |
| App signing (previous, 2026-09-21) | `69:BF:A8:0B:59:BE:FB:B1:D7:80:81:F6:6F:EC:68:75:C3:36:EE:80` | `A3:79:10:D4:48:19:0C:BA:0E:5C:F3:3E:38:28:4D:24:2F:DD:86:DD:66:46:8E:51:BB:F1:3F:83:A8:06:5A:5A` |
| Upload key registered in Play | `4B:BD:FF:16:7B:8D:52:11:F2:06:1B:D1:C0:C1:D1:35:3C:55:54:7F` | `CD:29:94:AB:B5:EB:6B:F4:A5:00:14:DC:6D:4A:45:87:20:37:C7:60:8E:30:4D:04:03:B8:55:8D:13:D2:FD:4B` |
| William's current upload key (Mac key.properties) | `61:D0:62:57:24:F7:49:AE:F8:5C:B4:B7:43:09:85:C1:AB:FC:72:04` | `13:8D:6E:95:2B:5E:0C:0A:B6:32:0A:B9:DF:95:C0:BF:00:F3:89:CF:F9:48:C9:3A:00:5E:26:68:BC:CE:F4:C1` |
| VPS debug key | `B3:93:A4:ED:2F:55:5C:50:27:5B:FD:84:50:85:48:7A:D2:D9:5C:B0` | |

Play rejects AABs signed with 61:D0 until the upload-key reset (App integrity
→ Upload key → Request reset, PEM at `builds/word-wizard/upload_certificate-61D0.pem`)
is approved, usually within 48 h.

## Google Cloud (OAuth for Google sign-in)

In the Google Cloud project linked to Play Console (or a new one, "Word Wizard"):

1. OAuth consent screen: External; app name **Word Wizard**; support email;
   logo `site/public/icon-512.png`; home `https://wordwizard.wcgill.com`;
   privacy `/privacy`, terms `/terms`; scopes `email`, `profile`, `openid`
   (non-sensitive, so no verification review). Publish to production.
2. Credentials → OAuth client **Web application** "Word Wizard (Supabase)":
   redirect URI `https://<prod-ref>.supabase.co/auth/v1/callback` (and the
   dev ref's). Its id → `AppEnvironment.googleWebClientId` (both envs) and
   first in `GOOGLE_CLIENT_IDS`; its secret → `GOOGLE_SECRET`.
3. OAuth clients **Android**, package `com.willcharlesgill.wordwizard`, one
   per SHA-1 above except the registered-but-retired upload key: current
   app signing, previous app signing, 61:D0 (sideloaded release builds),
   VPS debug. Their ids go after the web id in `GOOGLE_CLIENT_IDS`.

## Google Play products (Monetize → Products)

Needs a payments profile (merchant account) on the developer account. Then
`python3 tool/launch/create_play_products.py` creates all three through the
Play Developer API (idempotent; `--dry-run` first), using the RevenueCat
service account below, which has app-level Play Console access (view
financial data, manage orders and subscriptions, manage store presence).

| Product id | Kind | Base plan / price (US$) | UK price |
|---|---|---|---|
| `premium_monthly_v1` | Subscription | base plan `monthly`, auto-renewing 1 month, 4.99 | £4.69 |
| `premium_annual_v1` | Subscription | base plan `annual`, auto-renewing 1 year, 29.99 | £27.99 |
| `premium_founder_lifetime_v1` | One-time product | 34.99, purchase option `lifetime` | £32.49 |

Created and active 2026-12-15 in all regions at Play's conversion of the US
price (UK and others as converted, tax-inclusive). The service account can
read products but got 403 on writes the same day, so they were made in the
console; the script remains for later regions/products.

Names: "Word Wizard Premium (monthly)", "(annual)", "Founding Member
(lifetime)". Benefits: daily crosswords with the AI editor, Word Hunt, recall
games, friend groups, no ads. Other countries: let Play convert from USD.
Licence testing (Settings → License testing): add the tester list and
play-review@wcgill.com so test purchases are free.

## RevenueCat

Done 2026-12-15: project `7ce38699`, Play app `appae03bcec4d` (valid
credentials, RTDN topic `projects/word-wizard-509320/topics/Play-Store-Notifications`
connected in Play), products imported, entitlement `premium_active`
(all three), offering `default` (current: Monthly/Annual/Lifetime), webhook
to prod (test event → 200), secret v1 key in hub secret
`WORDWIZARD_REVENUECAT_API_KEY` and prod function secrets.

1. Project **Word Wizard**; app **Google Play** with package
   `com.willcharlesgill.wordwizard` and the service-account JSON:
   `revenuecat-play@word-wizard-509320.iam.gserviceaccount.com` (GCP roles
   Pub/Sub Admin + Monitoring Viewer; key in hub secret
   `WORDWIZARD_REVENUECAT_SA_JSON_B64`, base64). Then RevenueCat's
   Real-time developer notifications topic goes in Play Console →
   Monetization setup.
2. Products: import the three above. Entitlement **`premium_active`** with
   all three attached. Offering **`default`** (current) with packages
   `$rc_monthly` → premium_monthly_v1, `$rc_annual` → premium_annual_v1,
   `$rc_lifetime` → premium_founder_lifetime_v1.
3. Integrations → Webhooks: `https://<prod-ref>.supabase.co/functions/v1/revenuecat-webhook`,
   Authorization `Bearer <REVENUECAT_WEBHOOK_SECRET>`.
4. API keys: the Google public SDK key (`goog_…`) →
   `AppEnvironment._prod.revenueCatGoogleKey`; a v1 secret key →
   `REVENUECAT_API_KEY`.

## Email

Resend account → API key (sending access) → `RESEND_API_KEY` (hub secret)
and `SMTP_PASS`. `tool/launch/resend_domain.py` verifies wcgill.com and
writes the DKIM/SPF records to Cloudflare. Templates: `tool/email/build_templates.py`.

## Release build (William's Mac)

```sh
cd ~/Documents/dev/word-wizard-release && git fetch && git checkout launch-prep && git pull \
  && flutter pub get && dart run build_runner build --delete-conflicting-outputs \
  && flutter build appbundle --release \
  && cp build/app/outputs/bundle/release/app-release.aab \
       ~/Desktop/word-wizard-release-$(git rev-parse --short HEAD).aab
```
