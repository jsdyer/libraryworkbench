# Library Workbench

[Open the workbench](https://coolcode.ca/libraryworkbench/)

Pick a project to find library equipment, check booking rules and plan a visit. The 3D printing planner compares Halifax, Oakville, Richmond and Toronto. The tape planner covers Vancouver. Check digital services you can use with a library card, or explore historical use and attendance.

<!-- coolcode:guide -->
Enter 90 minutes and 30 grams in the 3D print planner. This fits Halifax’s published under-two-hour service and gives a CAD $7.00 estimate in Richmond, including two hours of printing. The same 30 grams costs an estimated $3.00 before HST in Oakville or $4.50 in filament charges in Toronto. Toronto includes file preparation in the usual two-hour booking. Oakville offers three-hour appointments. Try a PAL Hi8 cassette in the Vancouver transfer planner. Enter 60, 90, 45 for three tapes to see 3 h 15 min of real-time copying and roughly 13 GB of storage before setup and saving. Explore Regular 8 film, quarter-inch audio reels or floppy disks in the equipment directory. In the activity table, minutes per session relates reported hours to sessions. Select Halifax in 2024–25 to compare its survey and annual-report figures.
 BC and Ontario use different survey definitions. Ontario’s in-person visit field covers a typical week, while BC reports annual visits. Electronic borrow counts also differ. Each row gives the relevant reporting period. Existing Nova Scotia and Vancouver views are available on the tool homepage.
Compare two library boards in the same province and survey year. The 2025 Burnaby and Vancouver circulation comparison shows the published denominators. The comparison retains each indicator’s reporting period and shows counts per person when the survey supplies a usable service population.
In Toronto branch history, compare North York Central in 2024 and 2025. Visits fell while borrowing transactions rose. Choose Wychwood to see why a missing visit count can coexist with reported borrowing. A separate series shows electronic transactions across the whole system.
At Riverbend, Becoming by Michelle Obama appears with 727 holds on April 5, 2019. Follow a book or guess which title appeared on more of the branch’s archived dates.
Try a four-ticket film in Library Perks. The December 2026 guides give Toronto four whole films and Vancouver two from a full monthly Kanopy allowance.
<!-- /coolcode:guide -->

## Library Perks

[Explore library card benefits](https://coolcode.ca/libraryworkbench/libraryperks/) or [compare four-ticket films](https://coolcode.ca/libraryworkbench/libraryperks/#service=kanopy&cost=4). The first combined release keeps all 120 listings for 17 library systems. The directory links to local access conditions. The equipment finder links to digital perks in Halifax, Richmond, Toronto and Vancouver. In the other direction, choose a library in the perks directory to see related equipment or book holds where we have records.

The [December 24, 2026 reference edition](merged/libraryperks/web/data/resources.json) is reviewed by hand. Follow [the section maintenance guide](merged/libraryperks/README.md#expand-or-customize) for updates. The existing monthly jobs check surveys and selected equipment guides separately. The section keeps its `libraryperks` counter and share fragments. Its original [source and history](https://github.com/jsdyer/libraryperks/tree/998d5deeb58a20deca777dfe705fe2215ad946de) remain available. Maintain both sections here.

Run the parent checks and build described below to publish one Pages site with the nested `libraryperks/` directory and a shared sitemap. The root Python suite includes the section’s model and builder checks. The root browser test runs the section tests against the combined output. Preview both paths. Push reviewed changes to `libraryworkbench` on `main`.

## Edmonton library holds

[Play back the queue](https://coolcode.ca/libraryworkbench/edmonton-holds/). Edmonton Public Library’s [Most Popular Books by Branch](https://data.edmonton.ca/d/qdgm-hex6) is organized by customers’ home branch. The [CSV](https://data.edmonton.ca/api/v3/views/qdgm-hex6/export.csv) captured December 24, 2026 has 47,764 records, 22 branch IDs and 235 dates from February 2, 2015 to October 18, 2021. Select EPLRIV, April 5, 2019, row 35,377 to reproduce 727 holds. The next available date is 304 days later. Preserve the date labels rather than filling missing weeks.

Use the branch selector to see recorded dates. A branch switch chooses the same date where present, otherwise the next available or final date. Playback moves by observation. Select a book to follow it across lists. Each column in the book history is one branch snapshot scaled to the peak listed holds for this title. Use the menu for all values. The game compares appearances across the whole branch archive, counting exact titles and including separate runs. Different formats or spellings remain separate. The one blank title stays in its original list and is excluded from the game. Holds cannot measure loans or unique readers.

The dated source is a gzip copy of the original bytes. Run `python scripts/import_holds.py` to rebuild the checked-in index offline. Any replacement should be reviewed as a new edition with its digest, dates and branch coverage. Keep earlier captures. This archive has no scheduled fetch. Run `python tests/check_expansion.py` after the usual build and checks. The existing Pages workflow deploys the new route. Searches stay local. The URL fragment stores the branch, snapshot and title ID.

[2025 Burnaby and Vancouver circulation comparison](https://coolcode.ca/libraryworkbench/provincial-library-statistics/burnaby-vancouver-2025/)


The coloured shelf links directly to the equipment directory, print calculator, transfer planner and library statistics. Choosing a project updates the listing count. **Show all locations** keeps that project selected while clearing the city. The shelf mark in `web/shelf.svg` also serves as the icon for the provincial comparisons. Edit their generated header in `scripts/feature.html` alongside the saved survey page.

## Makerspace projects

Compare a slicer’s time and material estimate with [Halifax Central’s published print guidance](https://www.halifaxpubliclibraries.ca/blogs/post/how-to-get-started-with-3d-printing/) and [Richmond’s Creation Stations](https://www.yourlibrary.ca/creation-stations/). The planner shows the whole-minute range that costs the same at the entered weight and the shortest reduction that saves one hour of fees. At 90 minutes the saving starts at 60 minutes. At 61 minutes a single minute makes the difference. Outside the supported printer times the planner hides this comparison. Richmond charges $2 per job, $0.10 per gram and $1 per hour. Richmond Public Library confirmed on 29 December 2026 that it rounds partial hours up to the next full hour. [Oakville Public Library](https://opl.ca/library-services/technology/3d-printing) charges $0.10 per gram of PLA before HST and considers longer appointments individually. [Toronto Public Library](https://tpl.ca/using-the-library/computer-services/digital-innovation-services/3d-printers/) charges $0.15 per gram with a $0.15 minimum and provides dedicated printers for longer jobs. A two-hour Toronto print is directed to the longer booking option because a regular slot must include preparation. All costs use CAD and slicer estimates. The equipment directory includes sewing and Cricut projects during [Halifax studio programs](https://www.halifaxpubliclibraries.ca/library-spaces/use-of-space/lou-duggan-creative-studio/), plus Richmond’s Brighouse Launchpad. The library handles training, jobs and program schedules.

## Transfer estimates

The [tape planner](https://coolcode.ca/libraryworkbench/#tape-planner) compares the format and video standard on your cassette with the published Central Inspiration Lab inventory. NTSC and PAL compatibility is specific to each deck. A tape of unknown format or standard may require confirmation with the library. VPL’s video guide describes real-time transfer and gives about an hour of capture as an example of a 4 GB file. The calculator uses that approximate rate, counts only the selected running times and leaves setup and saving time for the visitor to allow. Rates for other media and equipment can differ. Equipment and tape standards were reviewed on 19 November 2026.

## Sources and interpretation

- The [Vancouver Inspiration Lab](https://www.vpl.ca/branches/central/level-3/inspiration-lab) lists equipment and links to its booking services. The [video transfer guide](https://www.vpl.ca/guides/inspiration-lab-digitization/video-digitization) explains real-time copying and camcorder connections. [Halifax Central’s Media Studio](https://www.halifaxpubliclibraries.ca/library-spaces/book-a-space/media-studio/) describes its digitization cart and booking requirements. The practical entries are curated summaries. Follow the library’s booking link to confirm current availability and equipment suitability.
- [Vancouver Public Library Annual Statistics 2024](https://www.vpl.ca/sites/default/files/2025-04/VPL%20Annual%20Statistics%202024%20FINAL.pdf#page=12), printed p. 11, reports hours of use and sessions at Central and Bud Osborn for calendar years 2023 and 2024. The report attributes the Central studios’ 2023 zero to closure. Stations combine digitization and creation. A station session can cover many types of work. Average minutes per session divides the reported total hours by the number of sessions and multiplies by 60. When no sessions were recorded the average is undefined.
- [Nova Scotia regional library statistics](https://data.novascotia.ca/d/tnu4-55e9) supply fiscal-year totals for each reporting system. A blank measure stays unreported. Programs and attendances can include in-person, self-directed and virtual activities. Attendance counts participations.
- [Halifax Public Libraries’ annual report](https://www2.halifaxpubliclibraries.ca/archives/annual-reports/2024-25/Annual-Report-2024-25-Infographic-11x7.25-DEC2025_Digital.pdf) reports 37,227 opening hours, 10,063 programs/events and 229,035 participants in 2024–25. The provincial Halifax row reports 37,227 hours, 9,646 programs and 392,959 attendances. The two publications give no reconciliation. The downloadable [request draft](web/halifax-data-request.txt) asks about their definitions and a recurring aggregate export.

## Refresh and development

The monthly workflow downloads the current provincial survey, checks region-year uniqueness, preserves missing measures and checks the fingerprints of the two reviewed report PDFs before publishing. The catalogue date tracks the survey pull. A report that blocks a scheduled download or changes its content keeps its last verified date and a visible status in the corresponding section. Its reviewed figures remain available while the survey updates independently. The same monthly job checks the Ontario libraries’ published fee and booking wording. Each card shows its last successful automated check and flags a changed or unavailable source for review. Other equipment summaries are reviewed separately when a library changes a service. Neither user selections nor bookings are submitted by this tool. Booking links open the relevant library.

Run `python3 scripts/refresh.py` to retrieve data, `node --test tests/*.test.mjs` and `python3 -m unittest discover -s tests` to check it, then `python3 scripts/build.py` to build offline. Serve `dist/` locally. With Playwright Chromium installed, `python3 tests/browser_smoke.py` exercises the deployed layout.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [refresh-feature.yml](.github/workflows/refresh-feature.yml) and [refresh.yml](.github/workflows/refresh.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/libraryworkbench/actions) with the published timestamps in the [target list](https://github.com/jsdyer/jsdyer.github.io/blob/main/services/refresh-watchdog/targets.json).
<!-- /schedule-reliability -->

## BC and Ontario public library usage statistics

Find circulation, visits and program attendance by library system, indicator and survey year. [Open the collection](https://coolcode.ca/libraryworkbench/provincial-library-statistics/).

Edit the source URLs and example in `feature.json`. Run `python3 scripts/refresh_feature.py` to rebuild the saved collection, then run the normal project tests and build. The importer requires openpyxl. Source dates and field definitions appear beside the results.


## Toronto branch history

[Compare Toronto Public Library visits and borrowing](https://coolcode.ca/libraryworkbench/toronto-branches/?branch=CL&year=2025). Visits count entries during service hours. Circulation counts initial checkouts and renewals. Online renewals for physical items are credited to the patron’s home branch, so transactions can appear in closure years. System-wide electronic activity uses the VIR code and stays separate. No unique users or loans per visitor are inferred.

[North York Central](https://coolcode.ca/libraryworkbench/toronto-branches/north-york-central/), [Scarborough Civic Centre](https://coolcode.ca/libraryworkbench/toronto-branches/scarborough-civic-centre/), [Parkdale](https://coolcode.ca/libraryworkbench/toronto-branches/parkdale/) and [Albion](https://coolcode.ca/libraryworkbench/toronto-branches/albion/) each have a static branch history. The build uses the same snapshot and service notes as the explorer. It counts a year as moving together only if both series increased or both decreased since the preceding calendar year. Both years need both observations. The reviewed comparison years in `scripts/branch_reports.py` account for staggered openings, a relocation and planned renovations. Review these choices and their sources when dates change.

The Toronto collector joins the [annual visit file](https://open.toronto.ca/dataset/library-visits/) and [annual circulation file](https://open.toronto.ca/dataset/library-circulation/) on the exact branch code and year. The [branch directory](https://open.toronto.ca/dataset/library-branch-general-information/) identifies physical branches and current services. Contains information licensed under the [Open Government Licence – Toronto](https://open.toronto.ca/open-data-licence/). The exporter’s row number is ignored. Missing observations remain missing. High Park’s fractional 2024 visit value is retained in the CSV and flagged on screen. Old names and codes for Jane/Dundas and Perth/Dupont link to their successors without combining records. TM is absent from the directory and its 2025 circulation stays unassigned. Other service codes, including bookmobiles and special collections, stay outside the branch view.

### Expand or customize

The monthly refresh runs the Toronto collector through `scripts/refresh.py`. To check only these three exports, run `python3 scripts/toronto.py`. Review the branch histories and update `OLD` or `UNKNOWN` in that script when a code changes. Add sourced closure and service dates to `web/toronto-branches/context.json`. New years and physical branches appear automatically when both annual files supply adequate coverage. A duplicate code/year, missing former observations, unrecognized codes, conflicting totals or partial release stops replacement. Run the project tests, build and Chromium checks above. Commit the updated `web/data/toronto.json` alongside code changes and confirm the coverage and service notes after the main-branch deployment. No API key or third-party request is needed to explore branches. The selected code and year appear in a shareable URL.
