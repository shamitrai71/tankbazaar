# T3 Decisions — Tankonomics, TankBazaar, TankWorldIndia

The single record of cross-app decisions for the three T3 apps. The same file
sits at the root of all three repos; when it changes, copy it to all three.

- **Last updated:** 15 Dec 2026.
- **Status words:**
  - **Decided** means Shamit decided it.
  - **Proposed** means a design waiting for review.
  - **Open** means not yet decided.
- **Based on** Tankonomics at commit `7f26806` (15 Nov 2026), TankBazaar at
  `c338c9a`, and the TankWorldIndia roster `TWI_companies_2026-11-15g_8826`
  with the 429-node category tree of the `TWI_Deploy_2026-11-14b_CCTV` build.
- **Fuller working versions:** `docs/TB_DATA_MOVE_PLAN.md` in the TankBazaar
  repo (data move, 17 Oct); `docs/TWI_Relationships_and_Brands_Spec.md` in the
  Tankonomics repo (corporate links and brands); the TWI working folder's
  `Rules_And_Decisions/Standing_Rules_and_Open_Items.md` (day-to-day TWI
  clean-up rules); `T3_Schema_Field_Check_2026-11-15.xlsx` (field mapping for
  the Big Merge).

Where this file disagrees with an older doc in any repo, this file wins. The
older docs carry a note pointing here.

---

## 1. The three apps

| | Tankonomics | TankBazaar | TankWorldIndia |
|---|---|---|---|
| Role | Hub ("mother ship"): members, companies, feeds, jobs, events, groups | Asset data: terminals, refineries, plants, floating facilities, pipelines, rigs, fields, basins | Supplier and service-company directory |
| Firebase project | `tankonomics` (+ `tankonomics-staging` for seed rehearsals) | `tankbazaar` | `tankworldindia-t5` |
| Firestore database | `(default)` | named `tankbazaar` | `(default)` |
| Hosting | Firebase Hosting + Cloud Run `tankonomics` (asia-south1) | Netlify (auto-deploy from `main`) | Firebase Hosting (Blaze), moving to Cloud Run |
| Approved status in `users` | `approved` (or no status field) | `active` | `approved` (or no status field) |
| Admin check | `admins/{uid}`, esraigroup@, petrodeksystems@ | esraigroup@ (by email) | esraigroup@, petrodeksystems@ (by email) |
| Size (15 Nov) | Company data to be emptied and fresh-seeded (§13) | about 8,000 facilities | 8,826 companies, 429 categories |

- ASTSPARES and TankProtocol are not part of T3 and are not linked to
  Tankonomics. AstSpares is a captive Petrodek Systems project (its own and
  its partners' products), not a directory category.
- **Users — Decided.** None of the three apps has users or claimants, and
  they stay that way until after the Big Merge. Launch target: India Energy
  Week, 27–30 Jan 2027 (Goa). Every sign-up needs admin approval before the
  public launch.
- **Later naming — Decided.** Much later, TankBazaar is split into three
  modules in one app: "TankBazaar", "Other Facilities" and "Pipeline
  Tracker". TankBazaar itself is not renamed.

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

- **The Tankonomics slug is the shared company key.** Once a company is seeded
  into Tankonomics its slug never changes.
- **Before the Big Merge, TankWorldIndia slugs follow the name — Decided
  (replaces the 18 Oct rule "slugs never change").** When a company is renamed
  in the clean-up (to its registered or corrected name), it gets a new slug
  matching the new name, and the old slug is recorded in `TWI_RETIRED_SLUGS.csv`
  as `renamed`, with the old name kept in `aliases`. The TWI app cannot
  redirect old company links. This matches the 26 Oct decision to rename slugs
  more accurately across all three apps before the fresh seed.
- **Category slugs never change.** A renamed category keeps its slug; a merged
  category's slug is listed in the category redirect files (§12).
- **Slugs are internal.** They are never shown on a public page (hero,
  headings, cards) for any entity.
- **A mapping table links each slug** to the TankBazaar register Company ID
  (`CO#####`) and to the TankWorldIndia slug. Reviewed matches live in
  `src/lib/companyRegistryMap.ts` in the Tankonomics repo (data only, not yet
  read by the app); held, rejected and unmatched slugs are in
  `TB_Tankonomics_Link_Check_Reviewed.xlsx`.
- **Match on registry IDs, not names.** TankWorldIndia records carry
  `legalName` and `registrationId` (CIN/LLPIN, Companies House, KVK, HRB,
  SIREN, ABN and so on, with the LEI in front where one exists), taken from the
  official register. Use these as the first matching key; fall back to names
  only where no ID exists.
- **Retired TankWorldIndia slugs.** Every merged, deleted or renamed company
  slug is recorded in `TWI_RETIRED_SLUGS.csv` (with the dated
  `TWI_RETIRED_SLUGS_additions_*.csv` files of each round), with its survivor
  slug or "deleted". The mapping table and any link to a TankWorldIndia slug
  must resolve through that file.
- **A facility is an asset, not a company.** TankBazaar owns facility records;
  TankWorldIndia lists suppliers to those facilities.
- **TankBazaar facility ids are never reused.** Merged facility ids are listed
  in `TB_ID_REDIRECTS` (`src/lib/tbLocationId.ts`, Tankonomics repo), and
  Tankonomics location documents use the stable id `tb-<N>`. This replaces the
  table of six links in the 18 Oct version.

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
| Tankonomics | Blueprints (`resumes`) set to "Public" were readable by any signed-in user, mobile number included | **Fixed 12 Dec 2026:** only the owner and admins read a Blueprint; mobile, address, date of birth, age, marital status and dependents moved to `resumes/{uid}/private/details`; the toggle now means "Open to job matches" (admin matching skips the others). Company access through a match or application comes with the employer applicant view |
| Tankonomics | Server endpoints `/api/notify`, `/api/metadata`, `/api/job-apply` have no auth check (README §9) | Verify ID tokens, as the bridge will |

## 10. TankWorldIndia company data and locations — Decided

These rules govern how TankWorldIndia data is prepared for the Big Merge into
Tankonomics.

**Company identity**

- **The official register is the source of truth** for the display name,
  legal name, registered address and registration ID. For Indian companies
  that is the MCA register: the display name is the MCA registered name, and
  the MCA registered address and CIN/LLPIN are carried on the record.
- **Display name (restated 4 Nov).** For Private Limited, Limited, LLC/LLP and
  partnership firms the display name equals the legal name in full style
  ("Limited", not "Ltd"). Proprietorships keep their trade name. Indian
  companies need a legal suffix (Private Limited, Limited or LLP).
- **Registration details are internal.** Legal name, registry IDs, PAN, GSTIN
  and Udyam are for verification only and never appear on any public page of
  any T3 app. TWI keeps them in a private registry file, away from the app.
  One GSTIN per company, matching its registered address; it is the registry
  ID for proprietorships and partnerships.
- **Contact data is admin-only (decided 2 Nov).** Company email and phone are
  visible only to admins, in TWI and in Tankonomics.
- **Records sharing one registry ID are merged.** The duplicate's slug is
  retired and recorded in `TWI_RETIRED_SLUGS.csv`; real locations of the
  duplicate are carried over to the survivor.
- **Same name in different countries stays separate**: they are separate
  legal entities. A foreign company gets one record, plus a separate India
  record only when it is a real operating branch.
- **Subsidiaries are separate records** with `parent: { name, slug,
  relationship }`. Unlisted parents are organization records. Plants, works,
  divisions and offices that are not separately incorporated become locations
  of their company. Holding, IP and shell entities with no operations of their
  own are merged into their operating company (Round 19, 15 Nov).
- **Status.** Companies the register shows as not active are held; a company
  confirmed as liquidated, dissolved or struck off is deleted, not held.
- **Websites.** A website that belongs to another business is replaced with
  the right one, or cleared when the right one cannot be found.
- **Not stored:** Google Places business status (Google is not authoritative);
  vendor-list strings (discovery only; never shown or searchable); service
  types / delivery models (removed from TWI before the Big Merge).
- **Changes are tiered and approved.** Research is tiered (1 High to 4 not
  found), only approved tiers are applied, and every round has an applied log.
  Research lists sent out for validation exclude companies already verified.
- **The "R" and "V" signal squares are TankWorldIndia only**; they do not
  carry over to Tankonomics.

**Locations**

- **Locations of a supplier live on its TankWorldIndia company page**: head
  office, registered office, plants, regional and branch offices, service
  centres, R&D centres and warehouses. Every MCA-matched company carries its
  MCA registered address. Locations feed the Tankonomics jobs section.
- **Terminals and process facilities live only in Tankonomics**, as
  locations linked to TankBazaar (`tankbazaar.com/#terminal-N`). They are not
  added to TankWorldIndia.
- **Offices and branches of process-industry companies** (operators such as
  IOCL) are added from Tankonomics, not from TankWorldIndia or TankBazaar. *Changed 15 Dec 2026: TankBazaar now holds these offices on the company record and exports them in the merge (see §13, "Company offices").*
- **Location fields** in TankWorldIndia: `id`, `type`, `name`, `address`, `city`,
  `state`, `country`, `lat`, `lng`, `placeId`, `sourceUrl`, `sourceDate`. Types:
  `head-office`, `registered-office`, `plant`, `regional-office`,
  `branch-office`, `service-centre`, `r&d-centre`, `warehouse` (legacy
  `headquarters`, `office`, `branch` still read). Only the Place ID is loaded
  from Google; the Place ID Finder tool may only add Place IDs.
- **Location ids (1 Dec 2026).** Every TWI location carries a permanent `id`,
  `twi-N`, unique within its company. It never changes when locations are
  re-ordered, merged or edited; a new location gets the next number up (the
  TWI editor and every publish fill any missing id). The private registry keys
  its `locationSources` by this id. Tankonomics uses it as the location
  document id, so a re-seed updates in place.
- **Addresses (1 Dec 2026).** An address from an official company register
  (MCA/LLP for India; Companies House, NTA corporate number, Brønnøysund,
  INSEE/RNE, MOEA Taiwan, ACRA, or the GLEIF record of the registered address)
  prevails over Google. Register and official-website addresses are marked
  verified (`sourceDate`, source link in the registry) and Google can no
  longer move them: a Google place elsewhere is unlinked, the text stays. The
  MCA registered office is listed first. With no register or website address,
  a Google place in another country or town, belonging to another business or
  marked closed is unlinked and TWI's own text is kept; a placeholder location
  (country only, "not confirmed", or a town the company already has) is
  removed when the company keeps other locations.
- **MCA status and names (1 Dec 2026).** Indian companies not Active on the
  MCA or LLP register are removed (or merged into their successor), and names
  and registered addresses follow the register record; the old name is kept as
  a former name and the old slug redirects.

**Readiness (15 Nov 2026)**

- 8,826 companies (down from about 9,450 on 18 Oct after merges and
  deletions); 6,001 carry a legal name and 5,191 a registration ID; 5,147 are
  marked registry-verified.
- Category misfit rounds 1–19 are done (every section, plus the companies that
  had no category); 146 decisions are still open
  (`TWI_Pending_Decisions_2026-11-15.xlsx`).
- About 7,867 locations still use the legacy `headquarters` type; 43 parent
  links are plain text and 6 point at retired slugs.

## 11. What belongs in which app — Decided

- **TankBazaar holds process and storage entities only**: refineries,
  terminals, petrochemical, fertiliser and gas-processing plants, floating
  structures (FPSO/FSO/FSRU and LNG export terminals as asset owners), with oil
  rigs and pipelines growing. It holds no service companies. TankBazaar
  companies are the registered owners of their facilities.
- **TankWorldIndia holds suppliers and service companies.** Operators and
  facility owners (e.g. GAIL, IOCL, HPCL, Sikka Ports), storage and depot
  operators, and power producers and utilities do not belong in TWI. E&P
  operators are the owner's call, case by case.
- **No double listing.** TankBazaar never links to TWI and nothing is added to
  TWI from TankBazaar. Companies currently in both get a deep-dive round to
  settle where each belongs.
- **Stay in TWI:** upstream service companies and contract drillers (the UP
  section links all three apps); customs and forwarding brokers; rental firms
  (the RT section is a Tankonomics revenue line, kept separate from services).
- **Sector groups that never live in TWI:** Process Industries, Natural
  Resources & Upstream and Storage Terminals (Tankonomics and TankBazaar only).
  News, Media & Associations is part of TWI.

## 12. Category trees — Decided (15 Nov 2026)

- **TankWorldIndia's `CATEGORY_TREE` is the source of truth for supplier
  categories**: 429 nodes in 21 sections, each with a code (e.g. `FT-07.4`) and
  a slug. The tree was frozen on 8 Nov and extended since with UE-14 HVAC, EC-02.4
  shop-built tanks, the Piping & Pipeline Systems section (PP), UE-15 Cooling
  Towers, FS-17 Air Pollution Control and IA-06.1 CCTV & Video Surveillance.
- **Tankonomics' category tree matches TWI exactly** (same slugs, names,
  parents and order) and adds the TankBazaar categories below. It lives in
  `src/lib/categorySeed.ts` (439 nodes); retired Tankonomics slugs and their
  replacements are in `CATEGORY_REDIRECTS` in the same file.
- **TankBazaar categories:** Storage Terminals (no sub-categories); Process
  Industries with Refineries, Petrochemicals, Chemicals, Fertilizer Plants,
  Gas Processing and Offshore Production; Oil Rigs & Platforms (`oil-rigs`);
  Pipelines (`pipelines`). The Natural Resources branch and the other process
  categories (industrial gases, biofuels, edible oils, food, pharma,
  lubricants & bitumen) were dropped.
- **Attributes, not categories:** captive/independent (`access`), sole/JV
  ownership, port/inland/floating terminal type, rig type and pipeline
  commodity. TankBazaar facility records still need the `oil-rigs` and
  `pipelines` slugs when rigs and pipelines get categories there.
- **Category redirects:** `Category_Slug_Redirects_2026-11-08.csv` (TWI) and
  `CATEGORY_REDIRECTS` (Tankonomics).
- **Placement rules used in the misfit rounds** (details in the TWI standing
  rules): tags only for makers and specialist distributors; general traders
  MR-11; pipe stockists PP-01.6; plastic, GRE and FRP pipe MM-11; repair firms
  FT-31 (rotating) or AX-23 (valves); certification and third-party inspection
  AX-30; coating contractors EC-11, coating makers AX-04.1; boilers and burners
  UE-11; cooling towers UE-15; HVAC UE-14; air pollution control FS-17; crane
  hire RT-03; SPM/CALM buoys FT-19; EC-01 only for whole-project EPC; AX is
  services only (equipment makers go to IE or their product category); parent
  tags only where the sub-type is unclear.

## 13. The Big Merge into Tankonomics

**Decided**

- **Fresh seed (26 Oct).** Tankonomics company data is emptied and re-seeded
  with completely validated companies and locations only, with location ids.
  Required fields are checked per category. Logos and cover images are seeded
  later.
- **Only registry-verified companies go in.** The company claim process lives
  in Tankonomics.
- **TWI first.** TWI and TankBazaar companies are kept separate inside
  Tankonomics, and only TWI is synced for now. TankBazaar follows after its
  category and field work.
- **Data flows one way:** TWI → Tankonomics and TankBazaar → Tankonomics. TWI
  stays the system of record for suppliers, TankBazaar for facilities.
- **Companies in both apps** are shown as "both". Logo and banner precedence:
  Tankonomics upload, then TWI, then TankBazaar.
- **LinkedIn is the only company social link** (Facebook, Instagram, X
  removed).
- **Expected size:** about 20,000 companies including locations.
- **Business model** (e.g. whether the link through to a TWI or TankBazaar
  listing is for all claimed companies or premium only) is deferred until
  after the Big Merge.
- **Company pages, not a directory (27 Nov 2026).** Tankonomics has no
  company directory for users; the list of companies is for admins only.
  Companies live as pages that members reach by search, posts, jobs, events
  and links from TWI or TankBazaar. Each page is claimed by a user linked to
  the company, through the admin approval process.
- **Directory later (27 Nov 2026).** A user-facing directory (a Sales
  Navigator-type product) comes only after the pages are substantially
  claimed and their data accepted or updated by the owners.

**Proposed (15 Nov, from `T3_Schema_Field_Check_2026-11-15.xlsx`)** — replaced by the decided schema below (27 Nov 2026).

- Add to the Tankonomics company document before the seed: `countryCode`
  (ISO-2) and `country` (name), `hqCity`, `aliases[]`, `formerNames[]`,
  `brands[]`, `registryVerified`, `sources` (TWI / TankBazaar / both),
  `twiId`, `tbCompanyId`. Rename the seed's phone dial-code field to
  `phoneDialCode`.
- Keep email, phone, legal name, registration ID, Udyam number and research
  sources in an admin-only private store (the public company document is
  readable by every approved user).
- Corporate links as `organizations/{slug}` and
  `companyRelationships/{from}__{type}__{to}`; old slugs as
  `slugRedirects/{oldSlug}` (Relationships and Brands spec).
- Add to locations: `address`, `state`, `lat`, `lng`, `tbTerminalId`, and
  admin-only `sourceUrl`/`sourceDate`; rename `placeId` to `googlePlaceId` on
  export; one location-type list for all three apps (TWI's hyphenated types
  plus `port-terminal`, `inland-terminal`, `floating-facility`).
- Facility detail (capacity, tanks, berths, products, operator, metrics) stays
  in TankBazaar and is reached by link.

**Company schema — Decided (27 Nov 2026)**

Built from the 15 Nov field check and `docs/DATA_MODEL_V2.md`, checked against
the TWI roster `TWI_companies_2026-11-26c_8805`, the Tankonomics code at
`8b7ba82`, and the TankBazaar merge export (`scripts/t3_merge_export.py` and
`scripts/t3_common_fields.py`, "T3 Common Company Schema 17 Nov 2026") at
`9b9ba1d`. Where the two exports differ, the choice is marked below. Field names follow the live Tankonomics code where one exists, so
the app needs fewer changes. TWI → Tankonomics renames are done by the export.

*Company page: `companies/{slug}`, readable by approved members*

| Field | From TWI | Notes |
|---|---|---|
| doc id = `slug` | `slug` | Never changes once in Tankonomics |
| `name` | `name` | Registered legal name style, as in TWI |
| `twiId` | `id` | Numeric TWI id |
| `tbCompanyId` | — | TankBazaar register id, when the company is in both |
| `sources` | — | List: `TWI`, `TankBazaar` or both (as the TankBazaar export writes it) |
| `country`, `countryCode` | `country` | Name and ISO-2 |
| `hqCity`, `hqState` | HQ location | For the company picker and search |
| `description` | `desc` | One text field; the old `aboutUs` is dropped |
| `website` | `site` | |
| `linkedin` | `linkedin` | The only social link; shown as a labelled LinkedIn button on the company page, as in TWI; `socialLinks` is dropped |
| `logo`, `heroImage` | `logo` | Cover images are seeded later |
| `categoryIds` | `cats` | Leaf slugs of the shared tree; replaces the old single `categoryId` |
| `companyTypes`, `stockist` | derived from `cats` | Shared codes: `mfr`, `dist`, `contr`, `svc`, `cons`, `rent`, `oper`, `nonsup`. TWI derives them from its categories; TankBazaar stores them |
| `aliases`, `formerNames`, `brands` | same | Lists of text |
| `registryVerified` | `registered` | True for every seeded company; kept for later additions |
| `parentSlug`, `parentRelationship` | `parent` | Copy of the link; the full set lives in `companyRelationships`. One relationship list: `subsidiary`, `division`, `joint-venture`, `affiliate`, `associate`, `owned-by`, `brand-of` (TWI has the first six, TankBazaar adds `brand-of`) |
| `externalDirectoryUrl`, `externalDirectoryName` | — | Link to the TWI or TankBazaar listing (who sees it is a business-model decision) |
| `isClaimed`, `ownerUid`, `plan`, `planSince`, `isFeatured` | — | Empty or false at seed |
| `locationCount`, `followerCount` | — | Kept current by the server |
| `createdAt`, `updatedAt`, `seedVersion` | — | Set by the seeder |

*Admin-only store: `companies/{slug}/private/admin`*

- registry: `legalName`, `legalNameSource`, `registrationId`, `registryIds`,
  `lei`, `legalForm`, `jurisdiction`, `registryStatus` (the TankBazaar set);
  TWI adds `gstin`, `pan`, `constitution`, `otherIds`, `nameHistory`,
  `websiteHistory`;
- `email`, `phone`, `phoneDialCode` (admin-only, as in TWI);
- `sectors`, `msmeCategory`, `udyamNumber` (flat, as the TankBazaar export
  writes them), `delivery`;
- `notes`, and per location `sourceUrl` and `sourceDate`.

None of this is on the company page, which every approved member can read.

*Locations: `companies/{slug}/locations/{id}`*

- **Ids:** the TWI location's own permanent `id` (`twi-{n}`, from roster
  12-01d; older roster files fall back to roster order) for TWI sites,
  `tb-{facilityId}` for TankBazaar facilities, so a re-seed updates in place.
- **Fields:** `type`, `name`, `address`, `city`, `state`, `country`,
  `countryCode`, `lat`, `lng`, `googlePlaceId` (TWI `placeId`); TankBazaar
  facilities also carry `tbTerminalId`, `role` (`owner`, `operator`,
  `owner-operator`), `facilityClass`, `processType`, `primaryClass`,
  `externalUrl`; ownership `ownerUid`, `ownerSource`, `assignedBy`,
  `assignedAt`. `sourceUrl` and `sourceDate` go to the admin-only store, as
  `locationSources.{locationId} = { sourceDate, sourceUrl }`; the source links
  come from the TWI "location sources" file (`TWI_location_sources_*.json`),
  which is exported from the registry without any registration details.
- **Country:** filled from the company when a TWI location has none (most
  TWI locations carry no country of their own).
- **One type list for all three apps:** `head-office`, `registered-office`,
  `regional-office`, `branch-office`, `plant`, `service-centre`,
  `r&d-centre`, `warehouse`, `port-terminal`, `inland-terminal`,
  `process-facility`, `floating-facility`, `pipeline`. TWI's legacy types are
  mapped: `headquarters` → `head-office`, `office` and `branch` →
  `branch-office`.

*Differences found in the TankBazaar export (27 Nov 2026), settled the same day*

- **Facility link form.** The export writes `externalUrl` as
  `tankbazaar.com/#/facility/{N}`, but Tankonomics reads only
  `#terminal-{N}` (`src/lib/tbLocationId.ts`), so stable location ids and
  merged-id redirects would fail for exported records. **Decided:** store
  `#terminal-{N}` everywhere; the export is changed, and Tankonomics reads
  both forms.
- **Process facilities typed as terminals.** The export maps every facility
  that is not `port` or `floating` to `inland-terminal`, refineries included.
  **Decided:** `process-facility` when the facility class is process only
  (export changed).
- **Pipelines.** Since 22 Nov the export includes pipelines as locations
  (`type: pipeline`, with `tbPipelineId`, route, length and capacity).
  **Decided:** pipelines are connected to their owners before the merge, and
  some of them go in with the first seed as locations; the rest follow
  later. This updates the 17 Nov note that pipelines come much later.
- **Names.** `parentRelationship` (not `relationship`), `sources` as a list,
  and flat `msmeCategory` / `udyamNumber` are taken from the TankBazaar
  export above.

*Links between the apps (checked 27 Nov 2026; to fix before the merge)*

- **Tankonomics → TWI:** `externalDirectoryUrl` points at
  `https://tankworldindia.com/company/{slug}` (clean path URLs since TWI build
  30c, 30 Nov 2026; old `#/company/` links and retired slugs are redirected by
  TWI). The 320 links in `src/lib/companySeed.ts` were rewritten to this form
  with current slugs on 1 Dec 2026; 15 that point at companies no longer in
  TWI were cleared. The TWI app answers on
  `tankworldindia-t5.web.app`; the custom domain must be confirmed as live
  before the seed, or the export uses the address that works.
- **Retired TWI slugs:** done in TWI (`TWI_SLUG_REDIRECTS`, 3,666 old → new
  slugs, and `TWI_GONE_SLUGS` for deleted companies, as of 1 Dec 2026, from
  `TWI_RETIRED_SLUGS.csv`). Before that a link to an old slug showed "No company
  at this URL". Tankonomics gets the same list as
  `slugRedirects`.
- **TWI → Tankonomics:** TWI's category tiles link "Companies on Tankonomics"
  to `tankonomics.web.app/directory?category=…`. That directory is admin-only,
  so the link fails for everyone else. Remove it until there is a user-facing
  page to link to.
- **Tankonomics → TankBazaar (checked):** locations link to
  `https://tankbazaar.com/#terminal-{N}`, which opens the facility for
  signed-in members. Merged facility ids redirect on both sides, and the two
  lists match (43 ids in `TB_ID_REDIRECT` in TankBazaar and in
  `src/lib/tbLocationId.ts`); keep them in step. Fixed 27 Nov in TankBazaar:
  a signed-out visitor's `#terminal-N` link now opens after sign-in, and the
  `#/facility/{N}` form also follows merged ids. `#terminal-N` stays the form
  Tankonomics stores.
- **TankBazaar → Tankonomics and TWI:** TankBazaar has no links out; a
  company shows its Tankonomics address (`/business/{slug}`) as text only, and
  it never links to TWI (§11).

**Products and owner edits — Decided (27 Nov 2026)**

- **One home.** Products live in Tankonomics, under each company:
  `companies/{slug}/products/{id}`. They are added and changed only there.
- **Copied to TWI and TankBazaar.** A Tankonomics server function copies each
  published product to the same company in TWI and, where the company is also
  in TankBazaar, in TankBazaar (matched by slug, and by `tbCompanyId` for
  TankBazaar). The copies are read-only: only the server function writes them.
  Removing a product, or the company losing its owner, removes or hides the
  copies the same way. An "Edit products" button in TWI or TankBazaar opens
  the editor in Tankonomics.
- **Company owners only.** A product can be written only by the company owner
  (`ownerUid` on the company) or an admin. Location and facility owners cannot
  add or change products; products are not attached to locations. Owners who
  need help ask an admin.
- **One owner across the three apps.** When an admin approves a claim in
  Tankonomics, the same server function marks the company as claimed, with
  its owner, in TWI and TankBazaar wherever it exists. TWI and TankBazaar run
  no claim process of their own. Withdrawing ownership clears it everywhere.
- **Everything an owner edits follows the same rule.** Description, logo,
  contacts and other owner-editable fields are edited in Tankonomics and
  copied to TWI and TankBazaar. TWI stays the system of record only for what
  TWI researches itself. (This updates the earlier note that profile data
  flows TWI → Tankonomics.)
- **Product fields — Decided (27 Nov 2026, night).**
  - *Required to publish:* `name`, `categoryId` (a leaf of the shared tree),
    `images` (at least one; a few, stored once in Tankonomics) and
    `description`. Everything else is optional, so companies are not put off.
  - *Optional:* `brand`; `modelNumber` (model or part number); `specs` (rows
    of `{label, value}`, later with a starter set per category);
    `productPageUrl` (the product on the company's own website); `standards`
    (list, e.g. API 650, API 2000, ATEX, PESO, EIL vendor list, OISD; shown as
    "as stated by the company"); `supplyRole` and `makerSlug` (below);
    `countryOfOrigin`; `availability` (`stock` / `made-to-order` /
    `lead-time`, with `leadTimeWeeks`); `documents` (list of
    `{type: datasheet|brochure|manual|drawing|other, title, url}`, replacing
    the single `datasheetUrl`); `applications` (`tankTypes`: external
    floating roof, internal floating roof, fixed roof, sphere, bullet …; and
    `productsStored`); `videoUrl` (YouTube only); `shipsFrom` (ids of the
    company's own locations, never free text: city, state, country and pin
    code are read from the location record, so buyers can filter by place).
  - *System:* `status` (`draft` / `published`; only published products are
    copied), `sortOrder`, `hidden` (admin moderation), `makerVerified` (set
    only by the server function), `updatedBy`, `updatedAt`.
  - *Not stored:* price and minimum order (left to enquiries); ratings and
    reviews (member endorsements do this; they stay in Tankonomics and are not
    copied).
- **Made by or supplied by — Decided (27 Nov 2026, night).** This keeps
  manufacturers apart from distributors and agents.
  - Each product is either `supplyRole: made-by` (the company has the `mfr`
    type) or `supplied-by` (the company has the `dist` type, which covers
    distributors, stockists and agents).
  - A supplied product names its maker by `makerSlug`: the brand links to the
    maker's company page in all three apps. A maker not yet in the directory
    is shown as plain brand text, with no link.
- **Verified by the manufacturer — Decided (27 Nov 2026, night).**
  - A supplier asks for verification from the product editor. The request
    goes to the owner of the maker's company page in Tankonomics.
  - When the maker's owner approves, the supplier is recorded as authorised at
    `companies/{makerSlug}/authorisedSuppliers/{supplierSlug}` (`role`:
    distributor / agent / stockist, `approvedBy`, `approvedAt`). The server
    function then sets `makerVerified` on that supplier's products from this
    maker, which show "Verified by {maker}" in all three apps. The maker's
    page lists its authorised distributors and agents.
  - The maker's owner sees every product the supplier lists under the maker
    and can remove the badge from any one, or withdraw the authorisation
    altogether. The badge clears by itself if the supplier changes the
    product's maker.
  - If the maker's page is not yet claimed, the product shows "Supplied by"
    with no badge, and the request waits until the page is claimed. Admins do
    not approve on a maker's behalf.
  - This badge is the manufacturer's own confirmation. It is separate from
    the company "verified" badge, which stays off until it can be added with
    confidence.
- **Send enquiry — Decided (27 Nov 2026, night).** An action on each product,
  not a stored field. It goes through Tankonomics messages to the company
  owner, since email and phone stay admin-only. The form carries the product
  automatically and asks for quantity, required-by date, delivery location
  and a message. In TWI and TankBazaar the button opens the Tankonomics
  enquiry (sign-in needed). Unclaimed pages cannot receive enquiries; the
  button there invites the company to claim its page.
- **Timing.** Built after the Big Merge (no users before then). Nothing is
  seeded for products: Firestore has no empty subcollections, so
  `companies/{slug}/products` comes into being with the first product. The
  security rules for `products` (admin writes only until the build; members
  read published, non-hidden products) and `authorisedSuppliers` (server
  function only) are in place from 27 Nov 2026.

*Other collections:* `organizations/{slug}` (parents that are not listed
companies), `companyRelationships/{from}__{type}__{to}`,
`slugRedirects/{oldSlug}`.

*Not carried over:* the R and V squares; the legacy `categoryId`,
`subCategoryId`, `aboutUs`, `socialLinks` and the free-text company
`address`.

*Done 27 Nov 2026:* Tankonomics security rule (company page no longer
needs the single `categoryId`, refuses registration and contact fields, and
the admin-only `private` store is added); Tankonomics reads both TankBazaar
link forms; the TankBazaar export writes `#terminal-{N}` and
`process-facility`.

**Roles, claims and the first seed — Decided (27 Nov 2026, night)**

- **Three roles.** *Admin* (the `admins` collection or the two founding admin
  emails), *company owner* (owns at least one company page through
  `ownerUid`, set when an admin approves the claim) and *member* (every other
  approved user). The role is worked out from those records and never
  stored on the user, so it cannot drift from what the security rules
  allow. It shows in the account menu and, with a filter, in Admin → Members.
- **Claims.** A claim no longer needs an email on the company's website
  domain (many Indian firms use Gmail). A mismatch is recorded on the claim
  (`emailDomainMatches: false`) and shown to the admin, who checks the
  claimant another way before approving. Approval sets `ownerUid`,
  `isClaimed`, `ownerSource: claim`, `assignedBy`, `assignedAt`, and declines
  any other pending claim for the company.
  *Updated 12 Dec 2026:* a claim now needs a verified official email; see
  "Sign-in email and official email" below.
- **Emptying before the seed** also deletes each company's `private` and
  `products` subcollections, which Firestore does not delete with the
  company, and the backup includes them.
- **Seed from TankWorldIndia** (Admin → Companies). The admin picks the TWI
  roster file and lists slugs; each company is written in the §13 shape
  (company page, `private/admin` with email, phone, sectors and MSME,
  locations under their permanent TWI ids). The private registry is not read;
  the optional location sources file adds the source links of verified
  addresses to the admin-only store. Companies start with no company type, which the
  admin sets in the editor. Existing companies are skipped. Used first for
  Petrodek Systems Private Limited, to try the claim and owner flow; the
  full seed follows the TWI export and its validation report.
- **Slugs carrying registration numbers.** Three TWI slugs held a GSTIN or
  CIN and were renamed to follow the name before seeding:
  `petrodek-systems-private-limited`, `s-r-chemical`,
  `miraj-engineering-services-private-limited` (retired slugs logged, TWI
  redirects added).

**Company types and location fixes in the TWI roster — Done (28 Nov 2026)**

- **Company types are stored** on each company (`companyTypes`, the shared
  codes) instead of being worked out from categories alone, which read every
  product category as "manufacturer". Proposed from the description (with
  customer lists such as "Serves: …" left out), the categories, and the name
  only when the description says nothing. A distributor's product
  categories no longer make it a manufacturer.
- **Stored now:** high and medium confidence (8,062 companies; Petrodek
  confirmed as manufacturer). **Under review:** 740 low-confidence companies
  in `TWI_Company_Types_Review_2026-11-28.xlsx`; until decided, TWI shows
  their types from categories as before and Tankonomics seeds them with no
  type. A sample check found about 17 in 20 high and 9 in 12 medium right;
  owners confirm or correct their type when they claim.
- **TWI code** reads the stored list first and falls back to categories, and
  carries `companyTypes` through the roster publish. **The Tankonomics seed**
  reads it too.
- **Location types** mapped to the shared list (`headquarters` →
  `head-office`: 7,869; `office`, `branch` → `branch-office`: 465).
- **State** added to locations from the address, in two rounds on 28 Nov
  2026: 9,107 of 11,297 locations now carry one (4,587 before). India by
  state name, then PIN code, then city; the United States by abbreviation
  with ZIP, state name, then ZIP prefix; 20 other countries by their own
  division lists (abbreviations such as "NSW 2164" and "(BG)", local script,
  and industrial cities such as Jubail or Sohar). A sample of 45 was all
  correct. Not done: countries whose addresses carry no state (UK, Germany,
  France, Netherlands …) and Vietnam (provinces merged in 2025), left for
  the Google Place lookup. Record: `TWI_Location_States_2026-11-28.xlsx`.
- **Slug round — Done (28 Nov 2026).** Before the logo round and the Big
  Merge (slugs freeze once in Tankonomics), every TWI slug that no longer
  followed its company name in a way that matters was renamed: 1,586 slugs
  (the slug named a parent or another company, an old name, a city or
  country the name lacks, letters dropped by an older accent rule, or a stray
  number). 12 of them take back a retired slug that already redirected to
  them. Kept: 1,632 slugs that differ only in spelling (Co/Company, Pvt
  Ltd/Private Limited, legal forms, punctuation) and 161 names in non-Latin
  script. Held: 11 probable duplicates or naming errors (another live
  company already has the name), listed in
  `Slug_Round_2026-11-28/slug_held_possible_duplicates.csv` for a decision.
  - The shared slug rule now drops dots, brackets, slashes and apostrophes
    before hyphenating and maps ß, ø, æ, ł, đ … ("R.C. Metal" → `rc-metal`);
    `slugify` in `src/lib/companyFields.ts` matches the round's rule on all
    8,801 names.
  - Every rename is in the retired-slug log (status `renamed`) and in the
    TWI redirect list (now 2,022 entries, all to live companies).
  - **TWI Publish roster** now follows the redirects: a renamed company
    keeps its app-only fields (logo, profile sections, owner …) and in-app
    edits made under its old slug; a deletion under an old slug is never
    carried over. The build must therefore be deployed before the roster is
    published. Afterwards, "Find orphaned records" lists the old-slug
    records, which can then be deleted.
- **Strict slug round — Done (29 Nov 2026).** Every TWI slug now equals the
  shared slug rule applied to the company name, so a name gives the same slug
  in TWI and Tankonomics: 1,631 more slugs renamed (the 1,630 that differed
  only in spelling — Co/Company, Pvt Ltd/Private Limited, legal forms,
  punctuation — including the 18 with doubled hyphens; plus one non-Latin
  slug that ended in a hyphen). 6 take back a retired slug that already led to
  them; 4 get the country (`-south-korea`, `-india`, `-canada`, `-norway`)
  because the plain slug once belonged to another company and is never
  reused (`sgs-sa-switzerland` stays for the same reason).
  - **Exceptions, recorded:** 161 names in non-Latin script keep their
    transliterated slug; 12 groups of companies that share a name (24
    companies) keep their slugs until each is decided as merge or keep both
    (`TWI_Shared_Name_Groups_2026-11-29.xlsx`). A kept pair adds the country,
    or the TWI ID when the country is the same.
  - Retired-slug log and redirect list updated (3,647 redirects, every one
    straight to a live company); registry keys, parent links and the publish
    carry-over work as in the 28 Nov round. List:
    `Slug_Round_2026-11-29/slug_renames_2026-11-29.csv`.
  - Logos: renamed companies keep their logo through the publish carry-over;
    the logo files are re-uploaded under the new slugs so each Storage file is
    named after its company's current slug.
  - **Shared-name groups — Done (30 Nov 2026).** `bende-ferndorf` deleted
    (its website serves malware; the record also carried Bender GmbH & Co.
    KG's address). Merged as duplicates, the richer record keeping its data
    and the merged company taking the name slug: A.D. Tubi, Bonney Forge (WFI
    International record), Wilhelm Geldbach, Garlock, P.M. Valve. Kept as
    separate companies with the country in the slug: Dräger Safety (UAE,
    Germany), Oceaneering (UK, India), Severn Glocon (UK, India), Mokveld
    (Netherlands, USA), 2H Offshore (India, Malaysia), ESME (UK, India).
    Roster 8,795 companies; 3,664 redirects. Every Latin-script slug now
    follows its name, the only additions being a country where another
    company shares the name or the plain slug once belonged to someone else.
- **Location country:** 109 locations with no country of their own and an
  address in another country (mostly Indian offices of foreign companies)
  now carry the country from the address.

*Done 27 Nov 2026 (night):* the empty action covers the private store and
products; the seed-from-TWI tool; the claim change; the three roles; the
`products` and `authorisedSuppliers` rules.

*Still to do:* the company page and Admin screens for the new fields, and the
TWI export (validation report first, rehearsed on `tankonomics-staging`).

**Sign-in email and official email — Decided (12 Dec 2026)**

- **Any email can open an account.** Most people use a personal email on
  professional networks, so sign-up does not ask for a company address.
- **An official email is needed to claim a company.** The user adds their
  official email as a second address on the account and confirms it with a
  code sent to that address. Only then can they send a claim.
- **The user decides which email is primary.** The primary email is the one
  used to sign in and to receive Tankonomics communications; the other is
  secondary. The user can switch them at any time. A corporate
  communications user, for example, may keep the official email as primary.
- **Both emails are private.** They sit in the private part of the user
  record (§7 item 5) and are never shown on any page.

*Proposed, to confirm:*

- **What counts as official.** An address on the company's website domain.
  For a firm that uses a free-mail address (Gmail, Rediff and the like), the
  address the company itself publishes, which the admin checks against the
  company's record. Anything else is still recorded as a mismatch
  (`emailDomainMatches: false`) and checked by the admin, as in the 27 Nov
  claim rule.
- **Storage.** The sign-in email is the Firebase Auth email; switching primary
  uses Firebase's verify-before-update email change. The secondary email and
  its confirmation date are stored in the private user record.
- **Leaving a company.** Both emails stay on the account, so the user can
  still sign in after the official address stops working, provided they
  switch primary before leaving. Removing the official email, or a bounce
  from it, sends the user's company link and any ownership to admin review;
  ownership can also be handed over by the owner.

**Sign-in methods and LinkedIn — Decided (12 Dec 2026)**

- **No LinkedIn sign-in or import.** The LinkedIn button on the sign-in page,
  the "Sync from LinkedIn" import on the profile page and its server routes
  are removed.
- **LinkedIn profile link.** Members add their LinkedIn profile URL on Edit
  profile (Social profiles). It shows as a LinkedIn button on their profile
  page. Only personal profile addresses (`linkedin.com/in/…`) are accepted,
  stored as `https://www.linkedin.com/in/<id>/` in `users.socialLinks.linkedin`.
- **Sign-in providers:** Google, Microsoft (personal and work accounts),
  Apple, Facebook and email. Microsoft and Apple are switched on in the
  Firebase console (Microsoft Entra app registration; Apple Developer
  Services ID and key) before launch.

**Open**

- Products: whether a maker's authorisation can be limited to regions or
  given an end date; the starter specification rows per category.
- First test of made by / supplied by and manufacturer verification:
  Sealworks (a partnership firm, renaming from its Petrodek trade name) is
  to be added as a distributor of Petrodek Systems Private Limited once
  products are built. It is a separate company with its own GSTIN, not a
  former name of Petrodek.
- How a company links to its rigs and pipelines in Tankonomics.
- Fixes in TWI before export: text-only parents and parent links to retired
  slugs (legacy location types done 28 Nov 2026; the admin action that
  empties company data was built and extended on 27 Nov 2026).

### Company offices (decided 15 Dec 2026)

- Offices of process-industry operators are kept in TankBazaar on the company
  record and exported in the merge as company locations, because Tankonomics
  needs them as locations (jobs, contacts). This replaces the §10 rule that
  such offices are added from Tankonomics.
- Stored in `companies/CO#####.locations[]` as `kind: "office"` with `type`
  from the shared TWI list (`head-office`, `regional-office`, `branch-office`,
  `r&d-centre`), `name`, `address`, `city`, `state`, `country`, `sourceUrl`,
  `sourceDate`. The registered office keeps `kind: "registered"` and now
  carries its name, address and state too.
- Export: `tb-{CO#####}-of{n}` ids (registered office stays `tb-{CO#####}-ro`);
  address, city, state and country are public; the source URL and date go to
  the private export. No coordinates are invented: `lat`/`lng` stay null and
  the location check skips coordinates for all office types until a sourced
  position or place ID is added.
- Source: the company's own website only (for IndianOil, iocl.com/our-locations
  and iocl.com/pages/BusinessEnquiry). No people's names are stored.
- `hqCity` follows the head office: IndianOil's corporate office is in New
  Delhi, so `hqCity` is New Delhi and Mumbai is the registered office.
- Tankonomics must accept the `regional-office`, `branch-office` and
  `r&d-centre` location types (it already has `head-office` and
  `registered-office`).
- First company: IndianOil (V666), 30 locations: head office, registered
  office, 2 division head offices (Refineries, Pipelines), 5 pipeline region
  offices, 4 marketing region offices (Eastern and Southern shared with the
  West Bengal and Tamil Nadu state offices), R&D centre, 2 business offices
  and 14 state offices.
- BPCL and HPCL (V667): 26 and 19 office locations from bharatpetroleum.in
  and hindustanpetroleum.com (head office, business, regional or zonal
  offices, state offices and R&D centres). Their registered office is in the
  head-office city, so it is not exported separately; the head-office
  location carries the address.
- ONGC, Oil India, MRPL, HMEL, NRL, CPCL and HRRL (V668): 26, 9, 4, 6, 2,
  1 and 1 offices from their own websites. Plants, refineries and field
  installations stay facilities and are not added as offices. Head office
  follows each company's own site: Oil India New Delhi (World Trade Centre,
  Nauroji Nagar), HMEL Noida; CPCL's city is written Chennai.
- **Address sources (decided 15 Dec 2026).** A registered office always
  carries the address shown by the registrar (GLEIF/LEI, MCA, Companies House
  and the like), as the registrar writes it, with only case and spacing
  tidied. The head office may be the same as the registered office or not;
  without other research it takes the LEI head-office address. Branch,
  regional and other offices are researched (company website first). The
  registered-office address is public; registration numbers stay private.
- First full Indian round (V669): registrar addresses for 113 of the 133
  Indian companies, including the ten oil companies above (their earlier
  website-based registered addresses replaced); the other 20 have no LEI
  address yet and keep their city only.
- **All companies (V670, 16 Dec 2026).** Registered offices for 1,664
  companies worldwide now carry the registered (legal) address from their LEI
  record, read from GLEIF on 16 Dec 2026; a native-script address is replaced
  by the registrar's own English or transliterated version where GLEIF holds
  one. Registered cities follow the registrar (68 corrected). Where the LEI
  head-office address differs and no researched head office exists, it is
  added as the head office. Lapsed LEIs are used but noted in the private
  source. The merge export now always writes the registered office, also when
  it is in the head-office city. Companies without an LEI keep their city
  until a registrar lookup (MCA, Companies House, national registers) is done;
  addresses from websites, EDGAR, mailing addresses on state tax records or
  commercial databases are not used for registered offices.
- **US state registrations (V671, 16 Dec 2026).** A US state's business
  registry counts as a registrar. For 33 US companies with no LEI address the
  registered office is the registered agent and office filed with the Texas
  Secretary of State, read from the Texas Comptroller franchise-tax record
  (which shows it separately from the mailing address). For a company formed
  in another state (28 of them) this is its registered office in Texas, named
  "Registered office in Texas", and the note says the home-state office is not
  yet looked up. Agent companies are kept ("c/o ..."); agents who are
  individuals are not named, and an individual's residential address is not
  used. Taxpayer and file numbers stay private; the public source link is the
  Comptroller search page. SEC EDGAR is not a registrar source: it gives
  business and mailing addresses only.
- **Blank rather than wrong (V672, 16 Dec 2026).** The registered office is
  left blank (no address and no city) unless a registrar gave it; TB never
  fills it from a website, a listing, EDGAR or the head-office city (770
  city-only registered offices removed). A researched address (company
  website, public listings, OGIM, SEC EDGAR business address) is kept as the
  head office instead, when it has a street or box number and is in the TB
  head-office city (256 added). Addresses already on file from a registrar
  (INSEE SIRENE, Companies House, ACRA, Corporations Canada, Receita Federal)
  became registered offices (43). Old "TankBazaar record" addresses, mixed
  registry/agent texts, local-script-only and city-only addresses were not
  used and are listed for review.

## 14. Releases and costs — Decided

- **TWI release order:** push and deploy the hosting build first, then publish
  the roster JSON in Admin, then run the orphan scan and delete only what the
  removal archives explain.
- **TWI files:** roster and master changes come as `ROSTER_ONLY_*` zips (the
  master `index.html` in them is never deployed); app changes come only as
  `TWI_Deploy_*` builds. Repo updates come as a zip of the changed files in
  their repo paths.
- **Descriptions:** the published roster JSON is the source of truth; edits
  are copied into the app master, never the other way round.
- **Hosting cost:** TWI is on the Blaze plan and each hosting deploy caused a
  usage spike, so deploys are kept rare and the app is to be redesigned to cut
  that cost.
- **Search:** Typesense for Tankonomics (decided); other options for TWI and
  TankBazaar.

## 15. Tankonomics jobs and salary data — Decided (26 Nov 2026)

- **No levels.fyi.** Levels.fyi is not used for the Tankonomics jobs section.
  It covers mainly software and big-tech pay, has little data on tank,
  terminal and process-industry roles in India or the Gulf, sells salary
  data rather than job postings, and is enterprise-priced with unclear
  display rights.
- **Jobs come from verified companies.** Jobs are posted by claimed,
  verified companies, in line with the claim and verification model; no
  imported job feeds at launch.
- **Own salary data later, through Surveys.** Tankonomics builds its own pay
  data through the Surveys section, for example an annual **"Tank & Terminal
  Industry Salary Survey"** for members. The data belongs to Tankonomics and
  is specific to the industry, which levels.fyi cannot offer. It can become a
  paid report or a lead magnet.

**Job matching, notifications and candidates — Decided (12 Dec 2026)**

- **Matching on posting.** When a company posts a job, Tankonomics matches
  candidates against it and grades them with the matching engine.
- **The company is told the results, not the people.** The posting company
  is emailed the grading and the number of matched candidates. No names or
  contact details go out at this stage.
- **Candidates are told about the opening.** Matched candidates get an
  email, an in-app notification and a message about the job.
- **Name and contact reveal depends on the business model** adopted later,
  so it stays open. Until then, companies see no candidate names or contact
  details.
- **Company dashboard.** Premium companies that post jobs get their own
  dashboard to manage their jobs and the other parts of Tankonomics they use.
- **Candidates and tiers.** A candidate must have a Blueprint. Tier B
  (Member) needs only a verified email; the Blueprint is no longer part of
  the Tier B test.
- **Company verification.** A member verified by their company gets a badge
  on their profile page and a bonus in their match score.

*Proposed, to confirm:* only Blueprints switched to "Open to job matches"
are matched and notified; candidate emails carry an unsubscribe link and
are capped (for example a weekly digest when several jobs match); a minimum
grade before a candidate is notified; the verification bonus stays small,
so candidates between jobs are not shut out.

**Job post fields and Google job search — Proposed (13 Dec 2026), to approve**

Ideas taken from a review of the Postajob API (github.com/postajob/api).
Postajob itself is not used: the repo holds documentation only, was last
updated in March 2020, the service could not be reached, it has no INR, and
it sends candidates to outside boards instead of keeping them on Tankonomics.

1. **Structured salary.** Replace the free-text `salary` with
   `salary: { min, max, unit, currency, disclosed }`.
   - `unit`: year, month, day or hour. Default month.
   - `currency`: INR by default; AED, SAR, QAR, OMR, KWD, BHD and USD for the
     Gulf. Amounts in whole currency units.
   - `disclosed`: the company chooses whether candidates see the figures.
     Undisclosed salaries are still used for matching and for the salary
     survey totals, never shown.
   - Old free-text salaries stay readable until each job is edited.
2. **Job lifecycle.** Replace open/closed with Draft, Live, Paused, Filled
   and Expired.
   - `liveAt` is set when a job goes live; `expiresAt` defaults to 30 days
     later. The company can renew it for another 30 days (to a set limit).
   - Expired and Filled jobs leave the board and the matching run, and stop
     notifications. The company sees them on its dashboard and can repost.
   - A reminder email goes to the company 3 days before expiry.
3. **Checks before a job can go live.**
   - Title, and a description of at least 300 characters.
   - Industry, functional domain and role from the taxonomy (already planned).
   - Employment type from the taxonomy list (Permanent, Contract, Turnaround,
     Shutdown, Part-time, Internship); the old list goes.
   - Location: country, state and city as separate fields, or "Remote" with
     the countries candidates can work from. Site-based roles can also name
     the site (refinery, terminal, project).
   - The company must be claimed and approved (already in the rules).
   - Drafts can be saved without these.
4. **How to apply.** Applying on Tankonomics stays the default. A company may
   add an external apply link (its careers page) as well; that link is shown
   only to signed-in members, so matching and the candidate record stay on
   Tankonomics.
5. **Languages.** Optional list of languages required (for example Hindi,
   Arabic, Gujarati); used as a filter, not in the score at first.
6. **No age range** or other personal filters on a job post.
7. **Google job search (free reach).** Add Google's JobPosting markup so live
   Tankonomics jobs appear in Google's job results and lead back to
   Tankonomics. Google's rules make these changes necessary:
   - Each job gets its own page, `/jobs/<id>`; the markup never goes on the
     list page.
   - The job details must be readable without signing in, so live jobs
     become public (title, company, location, description, salary if
     disclosed, apply button that asks the visitor to sign in). `creatorEmail`
     must be removed from job documents first.
   - The markup must match what the page shows, and is written by the server
     (server.ts) into the page, so Google does not depend on running the app.
   - Expired or filled jobs drop the markup and say "This job is closed", so
     Google removes them; leaving expired jobs up risks a Google penalty.
   - Salary goes in the markup only when the company disclosed it.
   - Live job pages go in the sitemap; Google's Indexing API can be added
     later to get new and closed jobs picked up faster.
   - Field mapping: title, description, `datePosted` = `liveAt`,
     `validThrough` = `expiresAt`, `hiringOrganization` = the company's
     display name, logo and website, `jobLocation` from the location
     fields, `baseSalary` from salary, `employmentType`: Permanent →
     FULL_TIME, Part-time → PART_TIME, Contract, Turnaround and Shutdown →
     CONTRACTOR (Turnaround and Shutdown also TEMPORARY), Internship →
     INTERN; `directApply` true.

*Open for Shamit:* whether job posting is premium-only; whether the
external apply link is allowed at all; the renewal limit; whether live jobs
may be public (needed for Google); minimum description length.

## 16. Tender board — Decided (26 Nov 2026)

- **It lives in Tankonomics, not TWI.** The tender board is part of the
  interactive Tankonomics app, where it is worth using for members. TWI does
  not carry it.
- **A curated board, built by us.** Government and public-sector tenders are
  public notices. Admins post a short summary of each relevant tender: title,
  authority, closing date and value, with a link to the official notice. The
  tender documents themselves are not copied. This fits the verified-data
  approach used across the T3 apps.
- **How entries are added.** Admins add entries by hand, or use official
  feeds where a portal offers one. No automated scraping: most portals have
  CAPTCHAs and rules against it.
- **No third-party tender-data feed for now.** TenderKosh (API) was reviewed
  and not adopted: its terms ban republishing and limit use to internal
  business use, its operator is not named, and its portal coverage is not
  listed. Any paid feed would need a written right to display the tenders
  and a named company behind it.
- **Replaces the earlier note.** This settles the "tenders via partners or
  own app" item: the board is our own, inside Tankonomics.

## 17. Change log

- **17 Oct 2026:** first version. Covers the data placement, sign-in bridge,
  company identity, database choice and scale review above.
- **18 Oct 2026:** added §10 (TankWorldIndia company data and locations),
  registry-ID matching and retired slugs in §5, bridge details and open items
  from the plan in §4, the single-file build exposure in §9, and the database
  location note in §7. The plan now lives in the TankBazaar repo at
  `docs/TB_DATA_MOVE_PLAN.md`.
- **15 Nov 2026:** brought up to date with the work since 18 Oct. §1 sizes,
  users and module naming; §5 slug rule changed (renamed TWI companies get a
  new slug before the merge; frozen once in Tankonomics), registry map and TB
  facility redirects; §10 data rules added since (display names, private
  registration and contact data, websites, things not stored, readiness);
  new §11 app placement, §12 category trees (Tankonomics now matches TWI and
  TankBazaar), §13 the Big Merge (decided rules and the proposed field
  additions), §14 releases and costs.
- **26 Nov 2026:** new §15 (Tankonomics jobs and salary data: no levels.fyi,
  jobs from verified companies, own salary survey through Surveys); change
  log moved to §16.
- **26 Nov 2026 (later):** new §16 (tender board: lives in Tankonomics, curated
  by admins with links to the official notices, no scraping, TenderKosh not
  adopted); change log moved to §17.
- **27 Nov 2026:** §13 — company pages, not a user directory (directory
  later, once pages are substantially claimed); company schema for approval
  (company page, admin-only store, locations, one location-type list);
  LinkedIn button; links between the apps checked, with fixes listed
  (TankBazaar side checked and fixed the same day); schema reconciled with
  the TankBazaar merge export, with three differences to settle.
- **27 Nov 2026 (later):** §13 company schema decided, with the three
  TankBazaar export differences settled (link form, process facilities,
  pipelines in part at the first seed); rule and export changes done.
- **27 Nov 2026 (evening):** §13 products and owner edits decided (products
  live in Tankonomics and are copied to TWI and TankBazaar; company owners
  only; one owner across the apps; owner edits made in Tankonomics).
- **27 Nov 2026 (night):** §13 product fields decided (required: name,
  category, image, description; optional fields listed), made by or supplied
  by, verified by the manufacturer, and Send enquiry.
- **27 Nov 2026 (night, later):** §13 roles (admin, company owner, member),
  claims without a company-domain email, emptying covers the private store
  and products, seed from TankWorldIndia, three slugs with registration
  numbers renamed, product rules in place; the note on seeding empty product
  lists corrected.
- **28 Nov 2026:** §13 company types stored in the TWI roster (high and medium
  confidence; 740 low under review), TWI and the Tankonomics seed read them;
  location types mapped to the shared list; states added from addresses.
- **28 Nov 2026 (later):** §13 states added for 20 more countries (9,107 of
  11,297 locations now have one); 109 location countries taken from the
  address.
- **28 Nov 2026 (evening):** §13 slug round (1,586 slugs renamed to follow the
  name, 11 held as probable duplicates, shared slug rule tightened); TWI
  publish carries renamed companies' app-only fields and edits; BHPV merged
  into BHEL.
- **29 Nov 2026:** §13 strict slug round (1,631 slugs renamed; every slug
  follows its name except 161 non-Latin names and 12 shared-name groups
  awaiting a merge/keep decision); TWI logo round cleaned (rejected logos
  cleared, batch upload fixed for large folders).
- **30 Nov 2026:** §13 shared-name groups settled (1 deleted, 5 merged, 6
  pairs kept with the country in the slug); roster 8,795.
- **1 Dec 2026:** §10 and §13 brought up to date with the TWI location round:
  clean path URLs (`/company/{slug}`) are the link form; register addresses
  prevail over Google and verified addresses are locked; MCA round (19
  companies removed or merged, 11 renamed to their register names); company
  websites and official registers used to settle the location review list;
  permanent location ids (`twi-N`) in the roster and as Tankonomics location
  ids; location source links passed to the admin-only store through a separate
  file; Tankonomics → TWI links rewritten. Current seed source: TWI roster
  `TWI_companies_2026-12-01d_8776` (5,631 companies registry-checked).
- **12 Dec 2026:** §13 sign-in email and official email decided (any email
  for sign-up; a verified official email to claim a company; the user picks
  which is primary); the 27 Nov claim note updated to point to it.
- **12 Dec 2026 (later):** §13 sign-in methods: no LinkedIn sign-in or
  import; members add a LinkedIn profile URL shown as a button on their
  profile; Microsoft and Apple sign-in added.
- **12 Dec 2026 (evening):** §9 Blueprint privacy fixed (owner and admins
  only; personal details in a private sub-document; one Blueprint per user
  enforced by the rules).
- **12 Dec 2026 (night):** §15 job matching and notifications decided; Tier B
  is now email verification only (Blueprint needed only to apply); company
  verification gives a profile badge and a score bonus.
- **13 Dec 2026:** §15 proposed job post changes from the Postajob review:
  structured salary, a job lifecycle with expiry, checks before going live,
  apply link, languages, and Google job search markup. Awaiting approval.
- **15 Dec 2026:** §13 company offices decided: process-industry operators'
  offices are held in TankBazaar and exported as office locations
  (`tb-CO#####-of{n}`); IndianOil first (30 locations, head office New Delhi);
  §10 note updated.
- **15 Dec 2026 (later):** §13 company offices added for BPCL (26) and HPCL
  (19) from their own websites.
- **15 Dec 2026 (evening):** §13 company offices added for ONGC, Oil India,
  MRPL, HMEL, NRL, CPCL and HRRL (49 offices).
- **15 Dec 2026 (night):** §13 address sources decided (registered office from
  the registrar; head office same or researched; other offices researched);
  Indian companies round (V669).
- **16 Dec 2026:** §13 registered offices from GLEIF for 1,664 companies
  (V670); export always writes the registered office.
- **16 Dec 2026 (later):** §13 US state registrations count as registrar
  data; Texas registered offices for 33 companies (V671); EDGAR not used.
- **16 Dec 2026 (afternoon):** §13 registered office blank unless from a
  registrar; researched addresses kept as head offices (V672).
