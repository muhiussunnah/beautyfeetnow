# Beauty Feet Now: topical map

This map follows Koray Tugberk GUBUR's semantic SEO method: source context, central entity, core and outer
sections, one canonical query per URL, and links that run from outer pages to core pages.
It is the plan that every new article must fit into. It is not served, because .assetsignore hides *.md.

## 1. Source context

Beauty Feet Now helps US adults fix rough, hard, cracked, tired or sore feet at home. It explains what causes each problem,
using published dermatology and podiatry guidance. It then compares the home tools and products that help, and
earns from Amazon affiliate links. We research products from maker specs, Amazon listings and published guidance.
We do not lab-test or hands-on test products, and pages never claim that we do.

## 2. Central entity and central search intent

- **Central entity:** the skin and comfort of the human foot (sole skin, heel, toes and arch).
- **Outer expansion (2026-12-07):** common foot pain conditions (heel, arch, forefoot, toes, top and sides of the foot),
  skin conditions, foot soaks and circulation. Each one bridges back to a core or money page through insoles, creams,
  callus tools or massagers, and ends with a when-to-see-a-doctor section.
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

**Cluster `callus-tools`.** The tools.

- Money page: /best-electric-callus-removers/
- Supporting nodes:
  - /how-to-use-electric-callus-remover-safely/
  - /nano-glass-foot-file-vs-electric-callus-remover/
  - ceramic vs pumice vs nano glass (scheduled)
  - electric vs chemical foot peel (scheduled)
  - friction burns (scheduled)
  - cleaning roller heads (scheduled)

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

### orthotics-and-insoles (pillar)

**Cluster `insoles`.**

- Money page: /best-orthotic-insoles-for-flat-feet/
- Supporting nodes:
  - rigid vs soft for plantar fasciitis
  - carbon fiber vs plastic vs foam
  - deep heel cup
  - flat feet or high arches test
  - custom vs OTC signs

### foot-massagers-and-spas (pillar)

**Cluster `foot-massagers`.**

- Money page: /best-heated-foot-massagers-for-plantar-fasciitis/
- Supporting nodes:
  - how often to use a foot massager
  - shiatsu vs air compression
  - burning feet at night
  - itchy or hot feet after massage
  - quiet under-desk massager

## 4b. Gem expansion, Dec 10 2026 to Jan 5 2027 (added 2026-12-07)

The 74 old `needs_draft` manifest items had no measurable search demand (Ubersuggest US). 23 were marked `merged`
into a live or new page and 51 `dropped`. They were replaced by 76 new nodes, each picked for search volume, low SD
and a weak top-10 SERP (forums and small clinic sites in the top 5). Three go live a day at varied times (manifest ids
101-176). Ratings: *** = goldmine, ** = good, * = weaker or no stored SERP.

**Cluster `heel-pain`** (orthotics-and-insoles). Heel pain conditions; bridge to insoles and massagers.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-10 | /plantar-fasciitis-treatment/ | plantar fasciitis therapies 246k SD11 | *** |
| 2026-12-11 | /plantar-fasciitis-symptoms/ | plantar fasciitis symptoms 40.5k SD15 | *** |
| 2026-12-12 | /heel-spur/ | heel spur 8.1k SD13; heel spur treatment 14.8k SD23; heel spur vs plantar fasciitis | *** |
| 2026-12-13 | /when-to-see-a-podiatrist-for-heel-pain/ | when to see a podiatrist for heel pain 12.1k SD8; heel pain foot doctor 5.4k SD6 | *** |
| 2026-12-14 | /haglunds-deformity/ | pump bump / haglund deformity 33.1k SD12 | *** |
| 2026-12-14 | /heel-bursitis/ | heel bursitis 9.9k SD10 | *** |
| 2026-12-15 | /back-of-heel-pain/ | back of the heel pain 14.8k SD23; back of heel pain walking 2.9k | ** |
| 2026-12-15 | /plantar-fasciitis-stretches/ | plantar fasciitis stretches 60.5k SD21 | ** |
| 2026-12-16 | /achilles-tendonitis/ | where is achilles tendonitis 5.4k SD7; heel lift for achilles 3.6k SD18; treatment achilles heel pain 6.6k SD21 | ** |
| 2026-12-17 | /why-do-my-feet-hurt-when-i-wake-up/ | feet hurt in morning 4.4k SD11; wake up with sore feet 2.9k SD8; sore feet in the morning 2.9k SD19 | ** |
| 2026-12-17 | /plantar-fasciitis-night-splint/ | night splint plantar fasciitis 27.1k SD22 | * |
| 2026-12-18 | /severs-disease/ | heel cup for sever's disease 6.6k SD13 | * |

**Cluster `arch-pain`** (orthotics-and-insoles). Arch shape and arch pain; bridge to insoles.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-19 | /fallen-arches/ | fallen arches 49.5k SD9 | *** |
| 2026-12-19 | /high-arches/ | high arches 9.9k SD9 | *** |
| 2026-12-20 | /arch-pain/ | arch pain feet 27.1k SD13; arch in feet hurt 27.1k SD14 | *** |
| 2026-12-20 | /plantar-fibroma/ | plantar fibroma 27.1k SD9 | *** |
| 2026-12-21 | /accessory-navicular/ | accessory navicular 5.4k SD8 | *** |
| 2026-12-22 | /tarsal-tunnel-syndrome/ | tarsal tunnel syndrome orthotics 5.4k SD14; treatment for tarsal tunnel syndrome 9.9k SD36 | ** |
| 2026-12-22 | /do-memory-foam-insoles-work/ | memory foam insoles 6.6k SD17 | ** |
| 2026-12-23 | /carbon-fiber-insoles/ | carbon fiber insoles 6.6k SD15 | * |

**Cluster `forefoot-pain`** (orthotics-and-insoles). Ball of foot and forefoot nerve or joint pain; bridge to insoles.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-24 | /ball-of-foot-pain-metatarsalgia/ | metatarsalgia 60.5k SD10; ball of foot pain 33.1k SD13 | *** |
| 2026-12-24 | /mortons-neuroma/ | morton neuroma 90.5k SD19; morton neuroma treatment 14.8k SD13 | *** |
| 2026-12-25 | /metatarsal-pads/ | metatarsal pads 27.1k SD23; metatarsal pad placement | ** |
| 2026-12-25 | /plantar-plate-tear/ | plantar plate tear 6.6k SD12 | ** |
| 2026-12-26 | /sesamoiditis/ | sesamoiditis therapy 12.1k SD22 | * |

**Cluster `foot-pain-areas`** (orthotics-and-insoles). Symptom hubs by location (top, bottom, outside) plus their conditions.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-27 | /top-of-foot-pain/ | top of foot pain 60.5k SD21; sore feet on top 60.5k SD26 | *** |
| 2026-12-27 | /bottom-of-foot-pain/ | bottoms of feet hurt 33.1k SD13 | *** |
| 2026-12-28 | /pain-on-outside-of-foot/ | feet hurt on sides 12.1k SD12 | *** |
| 2026-12-28 | /extensor-tendonitis-foot/ | treat extensor tendonitis 18.1k SD14 | *** |
| 2026-12-29 | /lump-on-top-of-foot/ | lump on top of foot 8.1k SD7; bone spur on top of foot 8.1k SD11 | ** |
| 2026-12-30 | /cuboid-syndrome/ | cuboid syndrome 14.8k SD22 | * |

**Cluster `toe-problems`** (orthotics-and-insoles). Big toe, bunions, hammer toes, toe injuries; bridge to insoles and corns.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-30 | /turf-toe/ | turf toe 135k SD13; what is turf toe 40.5k SD14 | *** |
| 2026-12-31 | /hallux-rigidus/ | hallux rigidus 22.2k SD25 | *** |
| 2027-01-01 | /big-toe-joint-pain/ | joint big toe pain 14.8k SD13 | *** |
| 2027-01-01 | /tailors-bunion/ | bunion on small toe 9.9k SD11 | *** |
| 2027-01-02 | /hammer-toe/ | how to fix hammer toe 5.4k SD10; claw toe | *** |
| 2027-01-02 | /what-is-a-bunion/ | what is a bunion 40.5k SD18 | ** |
| 2027-01-03 | /do-bunion-correctors-work/ | does bunion corrector work 3.6k SD12 | ** |
| 2027-01-04 | /toe-pain/ | toe pain 12.1k SD16; large toe pain 18.1k SD20 | ** |
| 2027-01-04 | /broken-toe-symptoms/ | symptoms of broken toe 8.1k SD13; broken toe big toe 9.9k SD12; signs of broken toe 6.6k SD15; broken toe vs jammed toe 4.4k SD12; what does a broken toe look like 5.4k SD11 | ** |
| 2027-01-05 | /broken-toe-healing-time/ | how long does it take a broken toe to heal 5.4k SD14; buddy tape for broken toe 12.1k SD27; broken toe recovery 3.6k SD18 | ** |

**Cluster `corns-calluses`** (callus-removers-and-tools). Corns, calluses, warts and friction blisters (core).

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-13 | /how-to-remove-a-corn/ | corn removal 12.1k SD15; how to get rid of corn on toe 12.1k SD18 | *** |
| 2026-12-13 | /what-are-corns-on-feet/ | corns on feet 18.1k SD15 | *** |
| 2026-12-14 | /how-to-get-rid-of-plantar-warts/ | how to get rid of a plantar wart 14.8k SD21; plantar wart podiatrist 9.9k SD11; are plantar warts contagious 5.4k SD15; plantar wart cause 3.6k SD12 | *** |
| 2026-12-15 | /blood-blister-on-foot/ | blood blister on foot 8.1k SD17 | *** |
| 2026-12-16 | /corn-on-pinky-toe/ | corn on pinky toe 5.4k SD11 | ** |
| 2026-12-16 | /callus-on-toe/ | callus on toe 27.1k SD20; pinch callus big toe | ** |
| 2026-12-17 | /painful-callus/ | painful callus 5.4k-6.6k | ** |
| 2026-12-18 | /do-plantar-warts-have-roots/ | pulling out plantar wart root 27.1k SD25; plantar wart pulling out root 22.2k SD19 | ** |
| 2026-12-20 | /blister-on-bottom-of-foot/ | blister on bottom of foot 8.1k SD19 | ** |

**Cluster `callus-tools`** (callus-removers-and-tools). How to remove hard and dead skin (core).

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-12 | /how-to-use-a-pumice-stone/ | pumice stone for callus 60.5k SD25; pumice stone callus 49.5k SD20 | *** |
| 2026-12-18 | /how-to-remove-calluses-from-feet/ | how to remove calluses from feet 33.1k SD21 | ** |
| 2026-12-19 | /dead-skin-on-feet/ | dead skin on feet 4.4k SD16 | ** |

**Cluster `skin-conditions`** (foot-creams-and-lotions). Dry, peeling, itchy, sweaty skin and rashes; bridge to creams (core).

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-21 | /dry-feet/ | moisturize dry feet 9.9k SD17 | *** |
| 2026-12-21 | /peeling-skin-on-feet/ | peeling skin on feet 6.6k SD19 | *** |
| 2026-12-22 | /peeling-skin-between-toes/ | peeling skin between toes 8.1k SD11; cracked skin between toes 2.4k SD13 | *** |
| 2026-12-23 | /itchy-feet/ | itchy feet 14.8k SD14; itchy feet on bottom 12.1k SD16 | *** |
| 2026-12-23 | /what-does-athletes-foot-look-like/ | what does athlete's foot look like 27.1k SD19 | *** |
| 2026-12-24 | /ammonium-lactate-lotion-for-feet/ | ammonium lactate lotion 14.8k SD20 | ** |
| 2026-12-25 | /sweaty-feet/ | sweaty feet 9.9k SD33 | ** |
| 2026-12-26 | /rash-on-feet/ | skin rash on feet 9.9k SD11; rash on feet 6.6k SD13 | * |

**Cluster `foot-soaks`** (foot-massagers-and-spas). Soaks and foot odor; bridge to the foot spa.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-26 | /epsom-salt-foot-soak/ | epsom salt foot soak 40.5k SD23 | *** |
| 2026-12-27 | /apple-cider-vinegar-foot-soak/ | ACV foot soak 9.9k; ACV for foot soak 8.1k SD8 | *** |
| 2026-12-28 | /hydrogen-peroxide-foot-soak/ | hydrogen peroxide foot soak 9.9k SD24 | *** |
| 2026-12-30 | /smelly-feet/ | smelly feet 6.6k SD17 | *** |
| 2026-12-31 | /do-detox-foot-baths-work/ | ionic foot bath 5.4k SD12; detox foot pads | ** |
| 2027-01-01 | /diy-foot-soak-recipes/ | diy foot soak 6.6k SD14 | ** |

**Cluster `foot-massagers`** (foot-massagers-and-spas). Massage how-tos and evidence; bridge to massagers.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-29 | /foot-reflexology-chart/ | pressure points on feet 18.1k SD13; foot reflexology chart | *** |
| 2027-01-02 | /foot-massager-benefits/ | foot massage benefit 3.6k SD24; foot massager benefits | ** |
| 2027-01-03 | /foot-massager-for-neuropathy/ | neuropathy foot massage 8.1k SD46 (commercial); does foot massage help neuropathy | ** |
| 2027-01-05 | /how-to-massage-feet/ | how to massage feet 2.9k SD31 (weak SERP) | ** |

**Cluster `circulation`** (foot-massagers-and-spas). Cold, cramping and swollen feet; bridge to compression massagers.

| Publishes (UTC) | Node | Canonical query and demand | Rating |
|---|---|---|---|
| 2026-12-29 | /why-are-my-feet-always-cold/ | constant cold feet 4.4k SD12; raynaud's | *** |
| 2026-12-31 | /swollen-feet-and-ankles/ | swollen feet or ankles 22.2k SD14; how to help swollen feet 9.9k SD19 | *** |
| 2027-01-03 | /poor-circulation-in-feet/ | poor circulation in feet 5.4k SD14 | ** |
| 2027-01-04 | /foot-cramps/ | what causes foot cramps 8.1k SD16; foot cramps in arch 4.4k SD8; what causes toe cramps 2.9k SD10 | ** |
| 2027-01-05 | /swollen-feet-during-pregnancy/ | pregnant with swollen feet 14.8k SD14; pregnant swollen feet 12.1k SD26 | ** |

## 4c. Non-commodity tool hubs (added 2026-12-12)

These are interactive pages, published by hand. The plan is in NON_COMMODITY_PLAN.md.

| Published | Node | Canonical query and demand | Role |
|---|---|---|---|
| 2026-12-12 | foot-pain-diagram | foot pain diagram, 22,200, SD 23; long tail: top 2,900, outer side 1,900, bottom 1,600 | Pillar for foot-pain-areas. Its painmap tool links one cause to each guide through `{{link:}}` markers. A marker turns into a link once that guide goes live. |
| 2026-12-12 | foot-type | foot type, 9,900, SD 14; arch type 1,000, wet test 210 | Quiz hub for arch-pain. Bridges to the insoles money page. |
| 2026-12-15 | over-the-counter-athletes-foot-treatment | athlete's foot treatment over the counter, 14,800, SD 14; otc athlete's foot cream 8,100; clotrimazole 6,600, SD 16 | Label dataset (`datatable`, 7 DailyMed labels) for skin-conditions. Links to what-does-athletes-foot-look-like and the skin guides via `{{link:}}`. Amazon search links stand in for products (the catalog has no antifungal). |
| 2026-12-15 | over-the-counter-plantar-wart-treatment | over the counter plantar wart treatment, 14,800, SD 19; foot wart remover 22,200 | Label dataset (`datatable`, 7 DailyMed labels + 2 Compound W leaflets) for corns-calluses. Links to how-to-get-rid-of-plantar-warts and do-plantar-warts-have-roots. |

## 4d. Sixty tool and data pages, Jan 6 to Feb 4 2027 (added 2027-01-01)

Two pages a day at varied times. Every page opens with a working tool or a table we compiled, so none of them is a plain article.
Volumes and SD are Ubersuggest US, read 2026-12-31 to 2027-01-01. Plan data: content/graphics/plan-60.json. Tool field guide: site_build/TOOLKIT.md.

**Cluster `foot-anatomy`** (new cluster) (orthotics-and-insoles). Names of the parts, bones, tendons and toes. Informational entry pages that link down to every pain page; the closest parent of the whole outer expansion.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /parts-of-the-foot/ | parts of the foot | 49,500 | 14 | tap map | 2027-01-07 |
| /bones-of-the-foot/ | bones in the foot | 110,000 | 26 | tap map | 2027-01-08 |
| /ankle-anatomy/ | ankle anatomy | 22,200 | 14 | tap map | 2027-01-11 |
| /toe-names/ | toe names | 6,600 | 23 | tap map | 2027-01-17 |
| /foot-tendons-and-ligaments-diagram/ | foot anatomy tendon | 3,600 | 9 | tap map | 2027-01-21 |
| /second-toe-longer-than-big-toe/ | second toe longer than big toe | 4,400 | 10 | calculator | 2027-01-22 |

**Cluster `foot-injuries`** (new cluster) (orthotics-and-insoles). Breaks, sprains and their recovery. Bridge to insoles after healing and to the pain map.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /broken-foot/ | broken foot | 14,800 | 13 | checker | 2027-01-06 |
| /sprained-or-broken-ankle/ | ankle sprain versus broken | 27,100 | 15 | checker | 2027-01-11 |
| /ankle-sprain-grades/ | grades of ankle sprain | 5,400 | 9 | checker | 2027-01-12 |
| /ankle-sprain-recovery-time/ | how long does it take ankle sprain to heal | 22,200 | 20 | date planner | 2027-01-13 |
| /ankle-ligaments/ | lateral ankle ligaments | 4,400 | 18 | checker | 2027-01-15 |
| /broken-foot-recovery-time/ | broken foot recovery time | 3,600 | 14 | date planner | 2027-01-19 |
| /stress-fracture-foot-signs/ | signs of a stress fracture foot | 5,400 | 15 | checker | 2027-01-28 |

**Cluster `gout`** (new cluster) (orthotics-and-insoles). Gout in the foot: signs and food. Bridge from big toe joint pain.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /gout-in-foot/ | gout foot disease | 49,500 | 13 | calculator | 2027-01-07 |
| /low-purine-foods-for-gout/ | low purine foods gout | 27,100 | 16 | searchable table | 2027-01-09 |

**Cluster `toenails`** (new cluster) (callus-removers-and-tools). Ingrown, fungal, coloured and lifting nails. Bridge to foot skin care and to the diabetes cautions.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /ingrown-toenail-epsom-salt-soak/ | ingrown toenail epsom salt | 40,500 | 12 | date planner | 2027-01-09 |
| /how-to-fix-an-ingrown-toenail/ | how to repair ingrown toenail | 14,800 | 11 | checker | 2027-01-10 |
| /podiatrist-for-toenail-fungus/ | podiatrist and toenail fungus | 27,100 | 10 | checker | 2027-01-12 |
| /toenail-color/ | toenail and health | 14,800 | 14 | checker | 2027-01-14 |
| /how-to-cut-toenails/ | how to prevent an ingrown toenail | 6,600 | 9 | tap map | 2027-01-16 |
| /ingrown-toenail-antibiotic-cream/ | ingrown toenail antibiotic cream | 27,100 | 20 | searchable table | 2027-01-18 |
| /white-spots-on-toenails/ | white spots on toenails and fingernails | 5,400 | 12 | checker | 2027-01-20 |
| /toenail-fungus-laser-treatment/ | toenail fungus cure laser | 22,200 | 11 | calculator | 2027-01-23 |
| /toenail-fungus-home-remedies/ | vicks vapor rub on toenail fungus | 6,600 | 12 | searchable table | 2027-01-26 |
| /yellow-toenails/ | how to get rid of yellow toenails quickly | 2,400 | 14 | calculator | 2027-01-28 |
| /toenail-falling-off/ | antibiotic ointment for toenail falling off | 3,600 | 16 | date planner | 2027-01-30 |
| /ingrown-toenail-removal-healing-time/ | nail surgery for ingrown toenail | 5,400 | 9 | date planner | 2027-02-02 |

**Cluster `compression`** (new cluster) (foot-massagers-and-spas). Who compression socks suit, which pressure and which size. Bridge to circulation and swollen feet.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /compression-socks-for-swelling/ | edema and compression socks | 49,500 | 17 | checker | 2027-01-14 |
| /compression-socks-for-venous-insufficiency/ | compression socks venous insufficiency | 33,100 | 12 | searchable table | 2027-01-17 |
| /compression-socks-for-pots/ | compression socks for pots | 22,200 | 12 | searchable table | 2027-01-22 |
| /compression-socks-during-pregnancy/ | compression socks edema pregnancy | 8,100 | 12 | date planner | 2027-01-29 |
| /compression-sock-size-chart/ | compression sock size chart | 4,400 | 21 | size matcher | 2027-02-03 |

**Cluster `shoe-fit`** (new cluster) (orthotics-and-insoles). Sizes and widths with a real converter each. Bridge to calluses, corns and insoles, because a wrong fit causes them.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /ski-boot-size-chart/ | ski boot size chart | 14,800 | 21 | size matcher | 2027-01-21 |
| /mens-to-womens-shoe-size/ | convert mens to womens shoe size | 9,900 | 11 | size matcher | 2027-01-25 |
| /kids-shoe-size-chart/ | childrens shoe size guide | 49,500 | 22 | size matcher | 2027-01-27 |
| /eu-to-us-shoe-size/ | eu to us shoe size | 33,100 | 24 | size matcher | 2027-01-29 |
| /sock-size-chart/ | men's sock size chart | 3,600 | 14 | size matcher | 2027-01-31 |
| /shoe-width-chart/ | shoe width chart | 6,600 | 25 | size matcher | 2027-02-02 |
| /diabetic-shoes-medicare/ | diabetic shoes for women | 5,400 | 15 | calculator | 2027-02-04 |

**Cluster `skin-conditions`** (foot-creams-and-lotions). Added to the existing cluster: cold injury, cracked heels, eczema, bites, powders, blisters.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /trench-foot/ | trench foot | 135,000 | 12 | checker | 2027-01-06 |
| /chilblains-on-feet/ | what is chilblains | 3,600 | 14 | checker | 2027-01-08 |
| /eczema-on-feet/ | eczema on feet | 9,900 | 12 | checker | 2027-01-13 |
| /blister-on-foot/ | skin blister on foot | 27,100 | 9 | tap map | 2027-01-15 |
| /insect-bites-on-feet/ | insect bites on feet | 1,900 | 7 | checker | 2027-01-24 |
| /diabetic-blister-on-foot/ | blister on foot diabetes | 2,900 | 14 | checker | 2027-01-27 |
| /foot-powder-comparison/ | gold bond foot powder | 2,900 | 18 | searchable table | 2027-01-31 |
| /diabetic-foot-cream/ | foot cream diabetes | 2,400 | 20 | searchable table | 2027-02-01 |

**Cluster `foot-pain-areas`** (orthotics-and-insoles). Added to the existing cluster: nerves, pressure points, who to see.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /podiatrist-for-foot-pain/ | podiatrist for foot pain | 14,800 | 14 | checker | 2027-01-20 |
| /foot-nerves/ | foot nerves | 6,600 | 18 | tap map | 2027-01-23 |
| /sudden-foot-pain-no-injury/ | sudden foot pain no injury | 4,400 | 12 | checker | 2027-01-25 |
| /toe-walking/ | toe walking | 6,600 | 18 | checker | 2027-01-30 |
| /pigeon-toed/ | what is pigeon toed | 2,900 | 17 | checker | 2027-02-01 |
| /foot-dermatome-map/ | dermatome foot | 2,900 | 16 | tap map | 2027-02-03 |

**Cluster `circulation`** (foot-massagers-and-spas). Added to the existing cluster: one swollen foot, pitting edema.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /pitting-edema-scale/ | pitting edema scale | 9,900 | 15 | calculator | 2027-01-16 |
| /one-swollen-foot/ | edema in only one foot | 5,400 | 16 | checker | 2027-01-19 |

**Cluster `arch-pain`** (orthotics-and-insoles). Added to the existing cluster: how the foot rolls, exercises.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /overpronation-vs-supination/ | what is overpronation | 6,600 | 14 | checker | 2027-01-18 |
| /flat-foot-exercises/ | flat foot exercises | 2,400 | 11 | plan builder | 2027-02-04 |

**Cluster `toe-problems`** (orthotics-and-insoles). Added to the existing cluster.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /bunion-surgery-recovery-timeline/ | after bunion surgery recovery | 8,100 | 19 | date planner | 2027-01-26 |

**Cluster `heel-creams`** (foot-creams-and-lotions). Added to the existing cluster.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /cracked-heels/ | cracked heels | 9,900 | 15 | checker | 2027-01-10 |

**Cluster `foot-massagers`** (foot-massagers-and-spas). Added to the existing cluster.

| Node | Canonical query | SV | SD | Tool | Live from |
|---|---|---|---|---|---|
| /pressure-points-in-feet/ | pressure points foot | 18,100 | 22 | tap map | 2027-01-24 |

## 5. Consolidation log

| Date | URL or item | Action | Into |
|---|---|---|---|
| 2026-12-06 | /best-urea-cream-for-severe-cracked-heels-and-deep-bleeding-fissures/ | 301 (_redirects), removed from hubs, feed, sitemap | /best-cracked-heel-creams-with-urea/ |
| 2026-12-06 | best heated foot massager for severe morning plantar fasciitis (manifest 51) | merged, not published | /best-heated-foot-massagers-for-plantar-fasciitis/ |
| 2026-12-06 | best orthotic insoles for severe flat feet and heavy weight (manifest 77) | merged, not published | /best-orthotic-insoles-for-flat-feet/ |
| 2026-12-06 | how to remove deep seed corn on bottom of foot (manifest 15) | merged, not written | /seed-corn-on-foot/ |
| 2026-12-07 | 23 zero-demand manifest drafts (ids in schedule_manifest.json, `merged_into`) | merged, not written | the matching live or new page |
| 2026-12-07 | 51 zero-demand manifest drafts | dropped, not written | none |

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
