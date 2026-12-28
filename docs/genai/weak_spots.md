# Generative scenario proposals | E6

## Request and limits

The project owner asked for an equal-budget test of three offline sources of candidate warehouse failures. The brief asks Codex to write sixty proposals with a short rationale, commit them before trial, and retain all failures, invalid inputs and unfavorable comparisons. The possible fourth source is a separately supplied Claude panel. The rework directory contained no such panel at the start of this release. There is no result or assumed score for that source.

The source is OpenAI Codex working locally with the existing repository. The task involved no additional inference service or external connection. AI supplies only the proposed inputs. No source label or explanation is used by the runtime controller. An executable program applies the same admission, simulation and scoring rules to all sources.

## Proposal method

The design uses the written rules for interruptions, charging, order changes, oversize transfers, the express carrier and the prior stall search. It concentrates on observable boundaries. Examples include equal-time custody changes, the 599/600/601 second alarm threshold, a blocked FIFO head at a lane split, and a transfer made unavailable while another station is waiting. Some cases vary one adjacent boundary. Others combine optional services that use the same physical resource. A proposal is a testable hypothesis. The change of an alarm time, for example, does not by itself assert that a failure will occur.

All sixty settings and hypotheses below were authored before running these scenarios. A formatter expanded the named inputs into the common schema with explicit empty fields. The [machine-readable proposals](ai_scenarios.json) are the inputs of record, SHA-256 `d4bb366b9456cbf9a872aff3273b203411bf47ac8f24cd96e622ee61d4f10af6`. Index is the one-based position in the file. No observed run, screening result or search feedback was used to select or replace a proposal. The source, scenarios and index mapping are frozen for all subsequent evaluations in this release.

| Attempt | Seed | Mode | Robots | Policy | Hypothesis |
|---:|---:|---|---:|---|---|
| 1 | 20274901 | through | 2 | fixed | Cancel the first urgent carton while U2 is lifting it. The intake and the cart must not both claim it. |
| 2 | 20274902 | through | 2 | twoway | A request on the U2 completion second can race a label failure at the transfer. |
| 3 | 20274903 | through | 3 | oneway | Retire E1 after the first lift. A second urgent owner must not inherit the first pallet. |
| 4 | 20274904 | through | 2 | twoway | With both carrier and shared intake unavailable, check who resumes the interrupted lift after a short repair. |
| 5 | 20274905 | through | 2 | twoway | Move the carrier repair one second beyond its alarm while the intake recovers exactly on its own. |
| 6 | 20274906 | through | 3 | fixed | Drop an already collected carton at the same instant as an E1 failure. The held contents must remain accounted for. |
| 7 | 20274907 | through | 3 | oneway | A promotion during an ordinary lift must not re-route its carton across intake doors. |
| 8 | 20274908 | through | 2 | twoway | An urgent pallet with a bad label and a pending return should not export the requested carton. |
| 9 | 20274909 | through | 1 | fixed | An early urgent cancellation can release E1 just as another order gets promoted. |
| 10 | 20274910 | through | 2 | twoway | A carrier fault during docking should not consume a second exchange when priority changes. |
| 11 | 20274911 | through | 1 | fixed | Stop the only robot just as the first belt pickup starts. A retained job and a request must lead to one return. |
| 12 | 20274912 | through | 2 | twoway | A permanent failure just after the first pickup tests the split between manual custody and an outstanding return. |
| 13 | 20274913 | through | 2 | oneway | Test a service reservation when a different robot is stopped through the rescue boundary. |
| 14 | 20274914 | through | 2 | twoway | A battery at the floor may force charging while the only alternative is immobilized by a short outage. |
| 15 | 20274915 | stock | 1 | oneway | All demand converges on one vehicle near its low warning. Look for an unreleased feed reservation. |
| 16 | 20274916 | stock | 3 | twoway | Two simultaneous withdrawals and a permanent loss during retrieval can strand the head of a rack output. |
| 17 | 20274917 | through | 3 | fixed | Overlapping legacy stops leave only the vehicle approaching a closed aisle entrance. |
| 18 | 20274918 | through | 1 | twoway | Exhaust the dispatch quota with one robot, low charge, a dense batch and a delayed unreadable label. |
| 19 | 20274919 | through | 3 | oneway | An outage at the exact return of another robot can reuse a stale suffix across a newly opened corridor. |
| 20 | 20274920 | through | 2 | twoway | Two recurrent stops on one unit surround an urgent pickup. Check that no cancelled destination stays reserved. |
| 21 | 20274921 | stock | 3 | fixed | Two full receiving lanes disabled together may each hold the other's next carton after the split. |
| 22 | 20274922 | stock | 4 | twoway | Reserve the strong lane for heavy work while two ordinary receiving lanes are split by an alarm. |
| 23 | 20274923 | stock | 3 | oneway | A return on a filled lane should prevent an unsafe reciprocal pallet exchange. |
| 24 | 20274924 | stock | 4 | twoway | A priority change on the alarm second may try to take over an arm with an open deck. |
| 25 | 20274925 | through | 2 | fixed | A stopped outbound sorter and an unreadable face can leave a provisional problem-pallet pose allocated twice. |
| 26 | 20274926 | through | 3 | twoway | Cancel the entire owner while the arm is selecting a response to an unreadable carton. |
| 27 | 20274927 | through | 5 | oneway | A permanent first-arm loss after placement and simultaneous recalls test whether a sealed prefix is split only once. |
| 28 | 20274928 | through | 2 | fixed | Compare an alarm cancelled exactly at repair with a second lane requiring intervention one second later. |
| 29 | 20274929 | through | 3 | twoway | A late request on a previously sorted label should close from its existing receipt without a second removal. |
| 30 | 20274930 | through | 3 | oneway | Two simultaneous requests on one closed deck followed by a third may compete for the only recovery stand. |
| 31 | 20274931 | through | 2 | twoway | A light and heavy mix should not let K8 forget which pallet needs the only strong lane. |
| 32 | 20274932 | through | 3 | fixed | An intake alarm must reroute ordinary cartons while retaining heavy ones until U2 recovers. |
| 33 | 20274933 | through | 3 | oneway | Even an empty heavy lane cannot accept a transfer while its arm is down. Probe the first renewed admission. |
| 34 | 20274934 | through | 2 | twoway | Request the floor carton of a heavy order while the strong station starts a second pallet. |
| 35 | 20274935 | stock | 4 | twoway | A blocked ordinary input head must not block manual storage of the next accepted load after the alarm. |
| 36 | 20274936 | stock | 5 | fixed | Take two rack outputs down at nearly the same clock. Simultaneous requests can expose FIFO duplication. |
| 37 | 20274937 | stock | 1 | oneway | A single low-charge robot can hold a claim while the rack recovers and the route is closed. |
| 38 | 20274938 | through | 2 | twoway | A class promotion on a heavy order must preserve an already accepted heavy intake route. |
| 39 | 20274939 | through | 4 | fixed | At simultaneous intake recovery and heavy-rack failure check transfer priority between a waiting cart and the ordinary belt. |
| 40 | 20274940 | through | 2 | twoway | Three orders sharing one strong resource may starve the last heavy request when a light order turns urgent. |
| 41 | 20274941 | through | 2 | twoway | A cancellation at the exact recall instant must transfer the carton only once even if it is still expected. |
| 42 | 20274942 | stock | 3 | fixed | A recall after cancellation must find the kept carton rather than leave it in the shelf forever. |
| 43 | 20274943 | through | 3 | oneway | Two drops of one carton followed by a class change test idempotence at one event boundary. |
| 44 | 20274944 | through | 2 | twoway | A cart return and an ordinary cancellation can compete for the same return port. |
| 45 | 20274945 | through | 3 | twoway | A late cancellation should not erase the earlier return receipt or reopen a closed problem pallet. |
| 46 | 20274946 | through | 1 | fixed | Queue a request on every carton in one order before arrival and one after the first belt release. |
| 47 | 20274947 | through | 2 | twoway | An order that changes from urgent to ordinary while collecting should still reconcile at departure. |
| 48 | 20274948 | through | 4 | oneway | A drop while the last carton is on the feed can expose an invalid prefix in a negotiated order. |
| 49 | 20274949 | through | 4 | twoway | Remove a high-stack base and an upper carton together to exercise repeated recovery calls on a busy stand. |
| 50 | 20274950 | through | 3 | oneway | U1 repair at the exact start of U2 disruption can move a cancelled parcel between both doors. |
| 51 | 20274951 | through | 2 | oneway | A side-aisle request during pickup must not be delayed by the independent fleet charge queue. |
| 52 | 20274952 | through | 3 | twoway | Two simultaneous side loads can collide in the dispatch list when only one is recalled. |
| 53 | 20274953 | through | 1 | fixed | A side return immediately before a vehicle pause checks that the longest actual finish is used. |
| 54 | 20274954 | through | 2 | twoway | A permanent intake outage and a heavy receipt compete with the expedited lift while a side recall brakes. |
| 55 | 20274955 | through | 2 | oneway | Close the lower crossing during a low-battery return. A reserved input must keep a feasible destination. |
| 56 | 20274956 | through | 1 | twoway | A long explicit stop with a sealed neighboring pallet tests whether genuine pending work can be hidden as truck wait. |
| 57 | 20274957 | through | 1 | fixed | Keep the robot paused exactly 1800 seconds with a short intake interruption to test the quiet threshold. |
| 58 | 20274958 | stock | 7 | twoway | Dense release with multiple heavy owners can leave both ordinary lanes blocked after an outbound loss. |
| 59 | 20274959 | through | 2 | twoway | Delay the last receipt with an alarm and change priority twice while one low-charge robot is unavailable. |
| 60 | 20274960 | through | 4 | oneway | Coordinate a cart fault, a rack fault, a recall and a cancellation on one second to stress custody across all transfer types. |

## Interpretation

The source comparison is descriptive, with sixty attempted proposals per submitted panel. Case families and choices are related. No statistical advantage or general safety conclusion follows from differences in the number of findings. Remediation and replay are separate from discovery. The first observed counts remain the discovery results.
