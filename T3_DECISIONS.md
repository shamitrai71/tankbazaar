# T3 Decisions — Tankonomics, TankBazaar, TankWorldIndia

The single record of cross-app decisions for the three T3 apps. The same file
sits at the root of all three repos; when it changes, copy it to all three.

- **Last updated:** 17 Nov 2026 (section 13 added from the TankBazaar repo).
- **Status words:**
  - **Decided** means Shamit decided it.
  - **Proposed** means a design waiting for review.
  - **Open** means not yet decided.
- **Based on** Tankonomics at commit `4a13ce9` (11 Sep 2026), TankWorldIndia at
  `e2711f9` (15 Oct 2026) and TankBazaar seed V399 (8,027 terminals).
- **Fuller working version:** `docs/TB_DATA_MOVE_PLAN.md` in the TankBazaar
  repo ("TankBazaar data move to Firestore — plan", 17 Oct), which has the
  reasoning, costs, phase checks and the per-app build notes.

Where this file disagrees with an older doc in any repo, this file wins. The
older docs carry a note pointing here.

---

## 1. The three apps

| | Tankonomics | TankBazaar | TankWorldIndia |
|---|---|---|---|
| Role | Hub: members, companies, feeds, jobs, events, groups | Asset data: terminals, refineries, plants, pipelines, rigs, fields, basins | Supplier and service-company directory |
| Firebase project | `tankonomics` | `tankbazaar` | `tankworldindia-t5` |
| Firestore database | `(default)` | named `tankbazaar` | `(default)` |
| Hosting | Firebase Hosting + Cloud Run `tankonomics` (asia-south1) | Netlify (auto-deploy from `main`) | Firebase Hosting, moving to Cloud Run |
| Approved status in `users` | `approved` (or no status field) | `active` | `approved` (or no status field) |
| Admin check | `admins/{uid}`, esraigroup@, petrodeksystems@ | esraigroup@ (by email) | esraigroup@, petrodeksystems@ (by email) |

ASTSPARES and TankProtocol are not part of T3 and are not linked to Tankonomics.

## 2. Data placement — Decided (17 Oct)

- **TankBazaar keeps its own project and database, and stays the master copy
  of facility data.** It does not switch to an unnamed database: the data will
  later also be copied into the `tankonomics` project, so a new database inside
  `tankbazaar` would be wasted work.
- **The copy into `tankonomics` is one way only** (TankBazaar to Tankonomics),
  made by a scheduled job. Nothing is edited in the copy.
- **TankBazaar's pipeline, rig, field and basin data moves out of `index.html`
  into Firestore** as versioned bundles (a manifest plus parts of about 0.8 MB),
  readable by approved users only.
- **Phase 1 is done (17 Oct):** the built-in copy of about 6,400 terminals was
  removed from TankBazaar's `index.html`.
- **Signed-out visitors** see a blurred view with a sign-in prompt.
- **Later:** terminal bundles, and GEM gas routes as their own dataset after
  the move.
- **The TankBazaar terminal dataset must never be publicly downloadable.**
  Until the apps are validated, only admins use TankBazaar.

## 3. One sign-in through Tankonomics — Decided (17 Oct)

- **One account for all three apps.** Tankonomics accounts are the only
  accounts; TankBazaar and TankWorldIndia both use the Tankonomics sign-in.
- **TankBazaar access is a per-user permission in Tankonomics**, not a company
  setting, because companies are only pages. It is granted by one of:
  - the super admin;
  - admins approved by the super admin;
  - a completed payment.
- **The user must also be linked to a company**, in one of two ways:
  - as its owner, approved by an admin through Claim your Company;
  - approved by the company's owner.
- **Location ownership carries over to TankBazaar.** A company owner owns the
  company's locations, or approves other users as owners of single locations.
  That ownership makes them the approved claimant of the matching TankBazaar
  facility.
- **Tankonomics company locations link to TankBazaar** by
  `tankbazaar.com/#terminal-N`. Only users with TankBazaar access can open
  them; everyone else is blocked by TankBazaar itself.
- **The sign-in bridge runs on Tankonomics' Cloud Run service.**
- **TankWorldIndia** joins the same sign-in, and its hosting moves to Cloud
  Run. Its Firestore database stays where it is.

## 4. How the sign-in bridge works — Proposed

Each Firebase project has its own sign-in system, so the apps need a bridge.

1. **Grant.** Tankonomics `users/{uid}.tbAccess = { granted, source: 'admin' |
   'payment', grantedBy, grantedAt, expiresAt | null }`. Only the super admin,
   approved admins or the payment webhook may write it. It must stay out of the
   owner-editable field list in the `users` rule.
2. **Approving admins.** `admins/{uid}` is created and removed only by the
   super admin (`isSuperAdmin()`).
3. **Locations.** Each `companies/{slug}/locations/{id}` gets a number field
   `tbTerminalId`. The location's effective owner is its own `ownerUid`, else
   the company's `ownerUid` (the fallback in `docs/LOCATION_CLAIMING_DRAFT.md`).
4. **Endpoint.** `POST /api/bridge/token`, body `{ app: 'tb' | 'twi' }`, header
   `Authorization: Bearer <Tankonomics ID token>`. It:
   - verifies the token with `firebase-admin`, checking for revocation;
   - checks a valid `tbAccess` and a company link, and refuses otherwise with a
     reason the page can show;
   - collects the user's facilities: locations where `ownerUid == uid`, plus
     locations with no `ownerUid` under companies the user owns (needs a
     collection-group index on `locations.ownerUid`);
   - for TankBazaar, opens the **named database `tankbazaar`**
     (`getFirestore(app, 'tankbazaar')`; a wrong database id returns empty
     results, not an error), sets `ownerId: 'tk_<uid>'`, `claimStatus:
     'owned'` and `ownerSource: 'tankonomics'` on the facilities the user
     effectively owns, and clears the ones they no longer own;
   - for TankWorldIndia, does the same check with the TankWorldIndia service
     account (default database);
   - limits CORS to the TankBazaar and TankWorldIndia domains;
   - returns a custom token for user `tk_<uid>`, with claims
     `{ tk: true, tkUid, email }`.
5. **The other apps.** TankBazaar and TankWorldIndia sign in with
   `signInWithCustomToken`. Their rules let Tankonomics users read; for
   TankBazaar that is `request.auth.token.tk == true`, read only.
6. **Clean-up.** A nightly reconcile, run by Cloud Scheduler, clears claims of
   users who lost access. Removing the permission stops new sign-ins at once,
   and an open session ends within about an hour.
7. **Secrets.** The TankBazaar and TankWorldIndia service-account keys are kept
   in Secret Manager, mounted into Cloud Run.
8. **Auth settings.** Add the TankBazaar and TankWorldIndia domains to the
   Tankonomics project's Authorized domains, or the sign-in popup fails there.
   LinkedIn sign-in runs through `server.ts`, so the first version of the
   button offers Google and email only.
9. **Do not rely on the grandfather clause.** Tankonomics `isApprovedUser()`
   treats an account with no `status` field as approved; the bridge checks
   `tbAccess`, not that clause.

**Open:**

- payment provider and price;
- whether petrodeksystems@ is also super admin;
- what a Tankonomics owner may change on a TankBazaar facility: direct edits,
  or proposals an admin approves;
- whether Tankonomics approval also approves the user in TankWorldIndia, or
  TankWorldIndia needs its own flag (`twiAccess`);
- who holds the Cloud Run secrets (the TankBazaar and TankWorldIndia
  service-account keys).

## 5. Company identity across the apps — Decided principle, mapping to build

- **The Tankonomics slug is the shared company key.** Never rename a slug
  after seeding.
- **A mapping table links each slug** to the TankBazaar register Company ID
  (legal name, LEI or national registry number) and to the TankWorldIndia slug.
  - First pass: `TB_Tankonomics_Link_Check.xlsx`, which matched 858 Tankonomics
    companies: 163 exact, 120 through TankBazaar names (to check), 5 weak, 570
    no match.
- **Match on registry IDs, not names.** TankWorldIndia records carry
  `legalName` and `registrationId` (CIN/LLPIN, Companies House, KVK, HRB,
  SIREN, ABN and so on, with the LEI in front where one exists), taken from the
  official register. Use these as the first matching key against the
  TankBazaar register and Tankonomics; fall back to names only where no ID
  exists. The first name-based pass left 570 of 858 Tankonomics companies
  unmatched.
- **Retired TankWorldIndia slugs.** The TankWorldIndia clean-up merges
  duplicates and deletes companies that are no longer active, which retires
  their slugs. Every retired slug is recorded in `TWI_RETIRED_SLUGS.csv` in the
  TankWorldIndia repo, with its survivor slug or "deleted". The mapping table
  and any link to a TankWorldIndia slug must resolve through that file. A
  surviving record never changes its slug.
- **A facility is an asset, not a company.** TankBazaar owns facility records;
  TankWorldIndia lists suppliers to those facilities.
- **Six Tankonomics location links point at TankBazaar duplicates** that were
  deleted. Change them to the replacement ids:

  | Old id | New id |
  |---|---|
  | 74 | 3406 |
  | 419 | 3406 (to confirm) |
  | 420 | 3414 |
  | 521 | 76 |
  | 551 | 6434 |
  | 96 | 685 |

## 6. Database choice — Decided (17 Oct)

- **Stay on Firestore for all three apps.** Cloud Spanner is not adopted.
  - It has a fixed monthly cost.
  - It has no browser access or security rules.
  - Firestore already runs on Spanner underneath and scales to millions of
    users.
- **Revisit a relational database** (PostgreSQL through Firebase SQL Connect)
  only for a specific module that needs heavy joins on live data. It would sit
  alongside Firestore, not replace it.
- **BigQuery for cross-app reporting**, fed by scheduled copies, so analysis
  never runs against the live databases.

## 7. Building Tankonomics for 100,000 to 1,000,000 users — Proposed

What breaks first is how the app reads and writes, not the database. Findings
in the code at `4a13ce9`:

| Where | What happens now |
|---|---|
| Home feed (`Home.tsx`) | Live listener on every post, no limit |
| New chat (`NewChatModal`, `App.tsx`) | Reads every user, filters in the browser |
| Jobs, Forums, company posts | Whole collection, no limit |
| Global search (`App.tsx`) | 8 collections × 300 docs = 2,400 reads per search session |
| Admin analytics | Loads whole collections |
| Likes | Liker uids in an array on the post (1 MiB and write-rate limits) |
| Counters | Written by the browser; rules let any signed-in user change them |
| Notifications | Any signed-in user may create one for anyone |
| `users` | Readable in full by any signed-in user, emails included |
| Rules | `isApprovedUser()` does `exists` + `get` on every request |

**Changes:**

1. Page every list (`limit()` + cursors); use one-off fetches except for chat
   and notifications.
2. Build feeds as a timeline per user (a server job writes an entry into each
   follower's timeline); merge very large accounts' posts in at read time.
3. Move trusted writes to the server.
   - Trigger functions handle likes (one document per like), counters,
     notifications, feed copies and moderation.
   - Cloud Run handles payments, the bridge and admin actions.
4. Put tier and approval in custom claims.
5. Split the user record into a public profile and a private document (email,
   phone, billing).
6. Add a search engine (Typesense or Algolia), fed from Firestore. It also
   handles job filters.
7. Admin numbers from `count()` queries or BigQuery.
8. Protection:
   - App Check;
   - rate limits on Cloud Run;
   - tighter size limits in the rules (they still allow 2 MB `photoURL` and
     10 MB images).
9. Discipline:
   - a staging Firebase project;
   - emulator tests for the rules;
   - budget alerts.
10. Choose the database location deliberately; it can't be changed after
    creation. Regional in India suits a launch led by India Energy Week; if
    most users will be outside Asia, decide now while the data is small.

**Do before launch:** 1, 3 and 5.

## 8. Across the three apps — Proposed

- **One shared search index** with a section per app. Search keys are limited
  to what the user's tier may see.
- **One Cloud Run service** for the bridge, payments, webhooks and scheduled
  jobs.
- **TankBazaar and TankWorldIndia stay data apps** served as cached bundles;
  Tankonomics links to them and copies only what its pages need.

## 9. Known exposures to close

| App | Exposure | Fix |
|---|---|---|
| TankWorldIndia | `companies.json` (about 9,450 companies on 18 Oct) is served from hosting and committed to the repo, so anyone can download it | Serve it from Cloud Run only to approved, signed-in users, or load from Firestore; remove it from the repo |
| TankWorldIndia | The single-file build (`index.html` with the company list embedded) exposes the same data | Never commit or host the single-file build; deploy only the split build (`index.html` + `companies.json`) until the Cloud Run move |
| TankBazaar | Pipelines, rigs, fields and basins are still embedded in `index.html` | Phases 2 to 4 of the data move |
| TankBazaar | `liveDataCache` rule is `allow read, write: if true` | Give the vessels function its own service account, then close the rule |
| Tankonomics | `users` readable by any signed-in user; open notification creation; browser-written counters | §7 items 3 and 5 |
| Tankonomics | Server endpoints `/api/notify`, `/api/metadata`, `/api/job-apply` have no auth check (README §9) | Verify ID tokens, as the bridge will |

## 10. TankWorldIndia company data and locations — Decided

These rules govern how TankWorldIndia data is prepared for the merge into
Tankonomics. The hold on seeding company data into Tankonomics (§3 of
`TankBazaar_Tankonomics_Merge_Discussion.md` in the TankWorldIndia repo) stands
until this preparation is done.

**Company identity**

- **The official register is the source of truth** for the display name,
  legal name, registered address and registration ID. For Indian companies
  that is the MCA register: the display name is the MCA registered name, and
  the MCA registered address and CIN/LLPIN are carried on the record.
- **Slugs never change.** A rename changes the display name and keeps the old
  name in `aliases`.
- **Records sharing one registry ID are merged.** The duplicate's slug is
  retired and recorded in `TWI_RETIRED_SLUGS.csv`.
- **Same name in different countries stays separate**: they are separate
  legal entities.
- **Subsidiaries are separate records** with `parent: { name, slug,
  relationship }`. Plants, works, divisions and offices that are not separately
  incorporated become locations of their company.
- **Status.** Companies the register shows as not active are held; a company
  confirmed as liquidated, dissolved or struck off is deleted.
- **Changes are tiered and approved.** Research is tiered (1 High to 4 not
  found), and only approved tiers are applied, with an applied log.
- **The "R" and "V" signal squares are TankWorldIndia only**; they do not
  carry over to Tankonomics.

**Locations**

- **Locations of a supplier live on its TankWorldIndia company page**: head
  office, registered office, plants, regional and branch offices, service
  centres, R&D centres and warehouses. They are added before the merge
  because they feed the Tankonomics jobs section.
- **Terminals and process facilities live only in Tankonomics**, as
  locations linked to TankBazaar (`tankbazaar.com/#terminal-N`). They are not
  added to TankWorldIndia.
- **Offices and branches of process-industry companies** (operators such as
  IOCL) are added from Tankonomics, not from TankWorldIndia or TankBazaar.
- **Location fields** in TankWorldIndia: `type`, `name`, `address`, `city`,
  `state`, `country`, `lat`, `lng`, `placeId`, `sourceUrl`, `sourceDate`. Types:
  `head-office`, `registered-office`, `plant`, `regional-office`,
  `branch-office`, `service-centre`, `r&d-centre`, `warehouse` (legacy
  `headquarters`, `office`, `branch`, `facility` still read).

**Readiness (18 Oct 2026)**

- About 9,450 companies; about 3,850 carry a verified legal name and
  registration ID.
- About 5,600 in 90 countries are still being verified, country by country,
  from the "TWI Companies enrichment" work folder.
- Locations have been researched company by company (BHEL, Thermax so far).

**Open**

- Mapping of TankWorldIndia location types and fields to the Tankonomics
  location schema.
- Place IDs for newly added locations.

## 13. T3 Common Company Schema — TankBazaar side — Decided (17 Nov 2026)

Source: "T3 Common Company Schema" (17 Nov 2026). This section records the
TankBazaar implementation (section 8 of that document) and the decisions it
follows. Note: this repo's copy of the file had no section 12; if another
repo's copy has one, merge the two before copying this file across.

**Decided (kept to exactly)**

- Registration details are never public in any app: legal name, LEI,
  registry IDs, PAN, GSTIN, Udyam number, legal form and register source.
  In TankBazaar they stay admin-only in `registryPrivate`, which is now also
  keyed by slug (`companiesBySlug`) with the schema's section 3 field names
  (legalName, legalNameSource, registrationId, registryIds, lei, legalForm,
  jurisdiction, registryStatus, notes).
- The registered-office address is not a registration detail; it is a public
  location. `TB_registration_privacy.md` is updated.
- MSME category, sectors served, email and phone are admin-only in all apps
  (TankBazaar holds none of them yet; the private export carries them empty).
- Location fields are the same in TWI and TankBazaar: address, city, state,
  countryCode, country, lat, lng, googlePlaceId. TankBazaar fills city and
  country only; address and state stay blank for company owners to add.
- Facility types map to the shared list: port → port-terminal, inland →
  inland-terminal, floating → floating-facility. Location ids are
  `tb-{facilityId}`; `tbTerminalId` and `role` (owner, operator,
  owner-operator) are exported. `externalUrl` is
  `https://tankbazaar.com/#/facility/{id}` (new route in index.html).
- Field renames on the company document (V566 seeder): `hqCountry` →
  `countryCode` (ISO-2; the old mix of US/USA and UK is normalised), plus
  `country` (English name); `verified` → `registryVerified`; `aka` →
  `aliases`. The old fields are removed by the seeder's update mask. The lean
  bundle keeps its short keys (`s`, `c`, `v`, `o`) but now reads them from the
  new fields.
- Parent: `parentSlug` and `parentRelationship` (subsidiary, or joint-venture
  where the company is recorded as a JV) are added. The internal `parent`
  {id, name} stays on the TankBazaar document because the app's company page
  uses it; it is not exported. Alias slugs (`slugAliases`, bundle `a`) are for
  `slugRedirects` in Tankonomics.
- New public fields: slug, name, description, categoryIds, companyTypes,
  sources = ["TankBazaar"], formerNames (names only; empty for now), brands
  (empty), stockist (false).
- `categoryIds` come from the company's facilities (storage-terminals;
  process-industries plus the processType slugs). A company with no
  facilities of its own takes them from its subsidiaries' facilities.
  `companyTypes` is `oper` for facility owners and operators (direct or
  through subsidiaries) and `nonsup` otherwise.
- Descriptions are built only from the facility records ("Operates 3 storage
  terminals in Spain."). They never contain notes, sources or tagging
  reasons; research notes stay in the private `notes` field. The export checks
  this.
- Only registry-verified companies go into the merge.
- Facility detail stays in TankBazaar (schema section 6) and is reached by the
  location's externalUrl. Rigs and pipelines come to Tankonomics much later.
- Claim fields (claimed, ownerVerified, premium) stay with Tankonomics and are
  not exported.
- Slugs are not displayed and were not changed; no new slugs were created.

**Delivered**

- `scripts/t3_common_fields.py`: shared field logic (country tables, role and
  type mapping, categories, descriptions, check patterns).
- `scripts/t3_merge_export.py`: writes `TankBazaar_Merge_Public_{date}.json`
  and `TankBazaar_Merge_Private_{date}.json` (local only; `.gitignore`
  excludes it) from the local seeder pages and runs the section 7 checks
  (`TankBazaar_Merge_Checks_{date}.json`).
- `index.html`: company page reads `countryCode` (falls back to the old
  field); new `#/facility/{id}` route.
- Seeder V566 writes the new fields to `companies/CO#####` and
  `companiesBySlug` to `registryPrivate`.

**First export (V566, 17 Nov 2026):** 2,657 registry-verified companies,
7,434 locations. 1,580 companies pass every section 7 check; 1,077 fail:
968 have no hqCity (no head-office or registered-office city on record) and
162 have no category (no facilities of their own or through subsidiaries;
mostly holding, pipeline and trading companies). All other checks pass:
slug, name, country, description, company type, registryVerified, slug
format and uniqueness, no registration or contact field in the public file,
clean descriptions, and every location's id, type, city, country and
coordinates. Four facility links with roles that are neither owner nor
operator (terminal users) are not exported as locations.

**Decided 19 Nov 2026**

- Companies with no facilities stay in the merge. They are exported with
  `categoryIds: []` and `companyTypes: ["nonsup"]`; an empty category is no
  longer a failing check (the export reports it as `noCategory`).
- HQ city resolution: the registered-office or head-office city is public, so
  it fills `hqCity`. Order of sources: the address already on record in the
  private register (city only is copied), then the company's own website,
  annual report or official register, each with its source in the private
  notes. No city is guessed from a facility location.
- Duplicate company records are merged into the record that keeps its slug;
  the retired record's slug goes into `slugAliases` (no new slug is made).
  V574: CO00692 Shell Malaysia into CO00693 Shell Malaysia Trading Sdn Bhd,
  CO01669 into CO02112 Mineraloelraffinerie Oberrhein (MiRO).

**Export at V574 (20 Nov 2026):** 2,727 registry-verified companies, 7,671
locations. 2,686 pass every check; 41 fail only on hqCity (no city found, or
the only source was weak; listed in the private Low findings file). 181
companies have no category (no facilities) and are exported as allowed.

**Decided 22 Nov 2026: pipelines**

- Pipelines move out of `index.html` into Firestore: the companies-and-bundles
  seeder writes each pipeline to `pipelines/PL#####` (id assigned in the old
  file order, so the app's pipeline URL keys do not change) and packs all of
  them into `bundles/pipelines-N` (listed in `bundles/manifest`). Read access
  is the same approval-gated rule as terminals; only the admin writes. The app
  loads them through `PipeStore`; `index.html` no longer carries the data.
- A pipeline's `ci` lists the TB companies that own or operate it and `cr`
  (optional) each company's role. Links come from the operator text (exact
  name match: High; part of a joint-operator text: Medium) and from research
  batches by region.
- In the merge export every linked pipeline is a location of each linked
  company: `id: tb-PL#####`, `type: "pipeline"`, `lat/lng` = start point,
  `endLat/endLng`, `route` (list of [lat, lng]), `countries`,
  `pipelineCategory` (gas, crude, product, lpg, other), `status`, `lengthKm`,
  `capacityMtpa`, `origin`, `destination`, `externalUrl`
  (`https://tankbazaar.com/#/pipeline/{key}`). City stays empty for pipelines.
  This extends the section 4 location fields; Tankonomics and TWI need to
  accept the `pipeline` type and the extra fields.
- New company category `pipelines`: a company with a linked pipeline (its own
  or a subsidiary's) gets it, and counts as an operating company.
- Export at V581 (24 Nov 2026): 2,799 registry-verified companies, 9,065
  locations of which 1,268 are pipelines; 2,719 pass every check, 80 fail only
  on hqCity; 159 have no category. 1,364 of 1,401 pipelines are linked to
  companies (281 new pipeline companies; only those with an LEI or registry ID
  count as registry-verified and are exported).
- CO03137 SS&C GIDS Inc and CO03138 SS&C Technologies Holdings Inc retired
  (financial software, not oil, gas or chemical companies).

**Decided 25 Nov 2026: head office and registered office**

- `hqCity` is the **head office**: the city the company is run from. The
  company's `country` follows the head office too. A facility is never the
  head office; facilities stay their own locations.
- The **registered office** (legal seat) is public and is kept. When its
  city or country differs from the head office it is exported as its own
  location: `id: tb-{CO#####}-ro`, `type: "registered-office"`,
  `name: "Registered office"`, city, state (when known) and country only.
  No coordinates are invented; `lat`/`lng` are null and the location check
  skips coordinates for office types. Tankonomics already has the
  `registered-office` and `head-office` location types (its
  `docs/DATA_MODEL_V2.md`).
- Source order is unchanged: the address on record, then the company's own
  website, annual report or official register. A register usually gives the
  registered office; for most companies it is also the head office. Where a
  source shows a different operational head office, that city becomes
  `hqCity` and the register city becomes the registered-office location.
  No head office is taken from a parent company's office.
- A foreign-registered entity that exists to run one country's assets (for
  example a Dutch B.V. with a branch in Suriname) has its local office as
  head office; its foreign seat is the registered-office location.
- City names are in their usual Latin-script form (Moscow, Tokyo, Bangkok);
  local-script names from register records are converted.
- Export at V584 (25 Nov 2026): 2,859 registry-verified companies, 9,518
  locations (1,268 pipelines, 286 registered offices); 2,843 pass every
  check, 16 fail only on hqCity (no head office found, listed in the private
  Low findings file). Most registered offices that differ are US
  registered-agent addresses (Wilmington or Dover, Delaware).

**Open (not decided here)**

- The slug rule for renamed companies (schema section 11/12): TankBazaar has
  not changed any slug. The slug checker round is still to run.
- Filling the remaining missing HQ cities (41 at V574, 78 at V580 after
  new companies were added, 16 at V584): continuing under the decisions
  above.
- Tankonomics is seeded with TWI first; TankBazaar follows when its export
  passes the checks.

## 11. Change log

- **17 Oct 2026:** first version. Covers the data placement, sign-in bridge,
  company identity, database choice and scale review above.
- **18 Oct 2026:** added §10 (TankWorldIndia company data and locations),
  registry-ID matching and retired slugs in §5, bridge details and open items
  from the plan in §4, the single-file build exposure in §9, and the database
  location note in §7. The plan now lives in the TankBazaar repo at
  `docs/TB_DATA_MOVE_PLAN.md`.
- **17 Nov 2026:** added §13 (T3 Common Company Schema, TankBazaar side):
  field renames, private store keyed by slug, merge export script and first
  check results.
- **22 Nov 2026:** §13 pipelines decision: pipelines in Firestore, pipeline
  locations and the `pipelines` category in the merge export.
- **19 Nov 2026:** §13 decisions: companies with no facilities stay in the
  merge; HQ city resolution rules; duplicate company merges keep the slug as
  an alias.
- **25 Nov 2026:** §13 decision: `hqCity` and country are the head office;
  a differing registered office is exported as a `registered-office`
  location; Latin-script city names.

## 14. Rigs and oil/gas fields as company locations; rig data in Firestore (3 Dec 2026)
- Rigs and oil/gas fields live as locations of companies in Tankonomics, like terminals and pipelines.
- V598 moves the rig tracker data (rigs, fields, basins) out of index.html into Firestore: documents in
  rigs/{rig key}, fields/{field id}, basins/{BA####}, and bundles/rigs-N, fields-N, basins-N read by RigStore.
  Approved users only, same as pipelines.
- The merge export writes each field linked to a company ("ci", roles in "cr") as a location of type
  'oil-gas-field' (id tb-F{field id}). Tankonomics needs to accept that location type (and 'rig' later).
- Field-to-company links start from exact operator-name matches (1,767 of 5,889 fields); the rest is a
  linking worklist. Rigs carry no operator yet and are not exported until linked.
- OGIM extracts (platforms, fields, basins, licence blocks, compressors, pump stations, flaring, pipelines)
  are applied only after this move.

## 15. Pump and compressor stations on pipelines (5 Dec 2026, V605)
- OGIM v3.0 pump and compressor stations are not a collection of their own: each pipeline record carries
  them as `sta` = [{n, k: 'compressor'|'pump', op, st, ty, lat, lng, src}], so they load with the pipeline bundle.
- A station is attached only when it lies within 2 km of a TB pipeline that has a traced (OGIM) route, the
  commodity fits (compressor on gas lines, pump on liquid lines), and either its operator matches the
  pipeline's operator or, with no operator in the source, it lies within 1 km. Gathering, distribution and
  storage compressors, abandoned/removed/discontinued stations, and Nigerian flow stations are left out.
- Pipelines with only sketched waypoints get no stations; more will attach as routes are traced.
- The pipeline map draws them from zoom 4 (filled dot = compressor, hollow dot = pump, ringed in the
  pipeline colour), with a sidebar toggle; the pipeline card lists them. Not exported to Tankonomics yet.
