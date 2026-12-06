# Beauty Feet Now: topical map

This map follows Koray Tugberk GUBUR's semantic SEO method: source context, central entity, core and outer
sections, one canonical query per URL, and links that run from outer pages to core pages.
It is the plan that every new article must fit into. It is not served, because .assetsignore hides *.md.

## 1. Source context

Beauty Feet Now helps US adults fix rough, hard, cracked or tired feet at home. It explains what causes each problem,
using published dermatology and podiatry guidance. It then compares the home tools and products that help, and
earns from Amazon affiliate links. We research products from maker specs, Amazon listings and published guidance.
We do not lab-test or hands-on test products, and pages never claim that we do.

## 2. Central entity and central search intent

- **Central entity:** the skin and comfort of the human foot (sole skin, heel, toes and arch).
- **Central search intent:** understand, treat, soften, remove and prevent foot skin and comfort problems at home, then
  choose the right tool or product.
- **Sitewide n-grams:** foot care, calluses, corns, cracked heels, foot creams, foot massagers, insoles.

## 3. Sections

| Section | Pillar (hub URL) | Money page (core) | Role |
|---|---|---|---|
| Core | /callus-removers-and-tools/ | /best-electric-callus-removers/ | Hard skin: calluses, corns, tools |
| Core | /foot-creams-and-lotions/ | /best-cracked-heel-creams-with-urea/ | Dry and cracked skin, creams |
| Outer | /orthotics-and-insoles/ | /best-orthotic-insoles-for-flat-feet/ | Pressure and arch support, which causes calluses |
| Outer | /foot-massagers-and-spas/ | /best-heated-foot-massagers-for-plantar-fasciitis/ | Foot comfort and pain relief |

Bridges between sections:

- Calluses and insoles: pressure causes calluses, and insoles spread pressure.
- Calluses and creams: urea and salicylic acid soften hard skin.
- Massagers and insoles: the shared bridge is plantar fasciitis and arch pain.

## 4. Clusters and nodes

`cluster` in each content/articles/<slug>.json holds the cluster name. Related guides list the same cluster first.

### callus-removers-and-tools (pillar)

**Cluster `corns-calluses`.** The skin conditions, added 2026-12-06. Every node links to the money page, the hub and its sibling nodes.

| Node | Canonical query | Status |
|---|---|---|
| /callus-on-bottom-of-foot/ | callus on foot bottom (5.4k/mo, SD 12) | live |
| /seed-corn-on-foot/ | seed corn on foot (9.9k/mo, SD 10) | live |
| /corn-vs-callus-vs-plantar-wart/ | corn callus vs wart (8.1k/mo, SD 13); wart or corn on foot (12.1k) | live |
| /why-do-foot-calluses-keep-coming-back/ | why do calluses keep coming back | live |
| /how-to-safely-remove-calluses-between-toes/ | soft corn / callus between toes | live |
| next: soft corn between toes | soft corn between toes | to research |
| next: hard corn on pinky toe | corn on pinky toe | to research |
| next: corn pads vs corn plasters | corn remover pads | to research |
| next: diabetic callus care (manifest id 10) | safe callus removal with diabetic neuropathy | needs draft |

**Cluster `callus-tools`.** The tools.

- Money page: /best-electric-callus-removers/
- Supporting nodes:
  - /how-to-use-electric-callus-remover-safely/
  - /nano-glass-foot-file-vs-electric-callus-remover/
  - ceramic vs pumice vs nano glass (scheduled)
  - electric vs chemical foot peel (scheduled)
  - friction burns (scheduled)
  - cleaning roller heads (scheduled)
- Manifest ids 1-25 that still need drafts belong here.

### foot-creams-and-lotions (pillar)

**Cluster `heel-creams`.**

- Money page: /best-cracked-heel-creams-with-urea/
- Supporting nodes:
  - urea 20 vs 40
  - salicylic vs lactic acid
  - how to heal deep cracked heels overnight
- Scheduled nodes:
  - petroleum jelly vs urea
  - urea on open fissures
  - CeraVe SA vs Ebanel
  - organic heel balm
- Manifest ids 26-50 that still need drafts belong here.

### orthotics-and-insoles (pillar)

**Cluster `insoles`.**

- Money page: /best-orthotic-insoles-for-flat-feet/
- Supporting nodes:
  - rigid vs soft for plantar fasciitis
  - carbon fiber vs plastic vs foam
  - deep heel cup
  - flat feet or high arches test
  - custom vs OTC signs
- Manifest ids 78-99 that still need drafts belong here.

### foot-massagers-and-spas (pillar)

**Cluster `foot-massagers`.**

- Money page: /best-heated-foot-massagers-for-plantar-fasciitis/
- Supporting nodes:
  - how often to use a foot massager
  - shiatsu vs air compression
  - burning feet at night
  - itchy or hot feet after massage
  - quiet under-desk massager
- Manifest ids 52-74 that still need drafts belong here.

## 5. Consolidation log

| Date | URL or item | Action | Into |
|---|---|---|---|
| 2026-12-06 | /best-urea-cream-for-severe-cracked-heels-and-deep-bleeding-fissures/ | 301 (_redirects), removed from hubs, feed, sitemap | /best-cracked-heel-creams-with-urea/ |
| 2026-12-06 | best heated foot massager for severe morning plantar fasciitis (manifest 51) | merged, not published | /best-heated-foot-massagers-for-plantar-fasciitis/ |
| 2026-12-06 | best orthotic insoles for severe flat feet and heavy weight (manifest 77) | merged, not published | /best-orthotic-insoles-for-flat-feet/ |
| 2026-12-06 | how to remove deep seed corn on bottom of foot (manifest 15) | merged, not written | /seed-corn-on-foot/ |

## 6. Rules for every new page

1. **One canonical query per URL.** If a query has the same intent as a live page, it becomes a section of that page.
2. **Title and H1 match the canonical query.** H2s are real questions, in order: define, then causes, then compare,
   then treat, then prevent, then when to see a doctor.
3. **Start with the answer.** The answer box goes first, and its bold first sentence answers the H1 in 40 words or
   fewer. Key takeaways follow, then question H2s.
4. **Use the right format for each fact.** Comparisons go in a table and steps go in an ordered list. Every number
   has a named source.
5. **Two graphics on every page,** made with F:\ubersuggest\graphics-tools:
   - A diagram inside the second H2 (diagram.py).
   - A tall infographic before the FAQ (infographic_pro.py, brand `beautyfeetnow`).
6. **Products on every page.**
   - Every page has `{{product:key}}` boxes in the body and a `rail` list.
   - Best pages also have a `picks` list.
   - Products come from content/products.json only, with ASINs checked on Amazon.
7. **Internal links.**
   - Links go from supporting pages to their money page and hub. The anchor text equals the target's canonical
     query.
   - Use at most about 3 of the same anchor per page.
   - Put side-topic links near the end.
8. **Be honest.** Do not claim lab tests, hands-on tests, a podiatrist author, or patients. The byline is
   "By the Beauty Feet Now team".
9. **Publish in clusters.** Ship the nodes of one cluster close together, then update older pages with links to the
   new ones.
