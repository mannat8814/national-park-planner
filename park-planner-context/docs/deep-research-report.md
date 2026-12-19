# Literature Review and Formulation Critique for a National-Park Itinerary Optimizer

## Executive assessment

The current design is already much stronger than a generic “AI itinerary generator.” It has a clear separation between routing data, optimization, validation, and presentation; models activity selection, variants, day assignment, sequencing, timing, and resource caps jointly; distinguishes protected commitments from preference; preserves proof status; and requires independent validation plus exhaustive tiny-case oracles. Those are unusually disciplined choices for an early prototype. fileciteturn2file0 fileciteturn2file1

Mathematically, the problem is best viewed as a **rich multi-period orienteering / tourist trip design problem**, not primarily as a conventional VRPTW. Classical OP chooses a profitable subset of locations subject to a route-duration budget; TOP extends that to several routes, and TOPTW adds service times and time windows. TTDP literature commonly builds on those structures while adding personalization, multiple days, transportation modes, attraction categories, budgets, user preferences, and other tourism-specific constraints. citeturn730697search20turn730697search0turn470451search0turn470451search4

Your design is therefore conceptually well aligned with the research literature. The important weaknesses are **not** that the basic route formulation is wrong. They are that the current objective function does not yet model human trip quality very well, service-duration flexibility has the wrong economic meaning, zero-cost unknown endpoints can distort assignment, arbitrary waiting is under-controlled, and a strict proof-gated lexicographic/fallback process may spend the 10-second budget proving something users care less about than receiving a good schedule. fileciteturn2file0

The most consequential recommendation from this review is to make a conceptual distinction between:

\[
\boxed{\text{feasibility}}
\quad\neq\quad
\boxed{\text{tourist utility}}
\quad\neq\quad
\boxed{\text{schedule comfort}}
\]

The present formulation handles feasibility carefully. Its utility model is still intentionally crude, and “comfort” is almost absent. Research on tourism and outdoor recreation suggests that travelers care not only about attraction priority, but also about accessibility, desired activity mix, pace, physical effort, weather, crowds, waiting, scenery, breaks, schedule flexibility, and whether the itinerary feels rushed. citeturn973137search0turn973137search6turn973137search2turn344313search0turn973137search5

For the **first standalone Python prototype with roughly 40 candidate activities, seven days, and a 10-second budget**, I would still start with CP-SAT, as your decision log proposes. But I would change the mathematical formulation before implementation in five places: priority scoring, variant utility, schedule slack, day activation/endpoints, and objective-stage budgeting. CP-SAT should then be benchmarked against OR-Tools Routing and at least one heuristic/metaheuristic baseline rather than assumed superior. fileciteturn2file1 citeturn446145search0turn446145search4

A useful target formulation for the MVP is:

\[
\textbf{maximize experience value}
\rightarrow
\textbf{maximize schedule robustness/comfort}
\rightarrow
\textbf{minimize travel}
\rightarrow
\textbf{minimize duration deviation}
\]

subject to hard user commitments, daily availability, access feasibility, time windows, and physical limits.

That is somewhat different from the present:

\[
\textbf{maximize categorical priority}
\rightarrow
\textbf{minimize travel}
\rightarrow
\textbf{minimize duration deviation}.
\]

The distinction matters because tourism literature repeatedly treats itinerary design as a **utility-maximization problem under constraints**, rather than merely a shortest-route problem with prizes. citeturn973137search10turn740584search24turn973137search1


## What the research literature suggests the mathematical model should contain

### The standard OP/TOPTW backbone

The classical TOPTW formulation is remarkably close to your existing structure. Published formulations normally include a binary visit/route assignment variable, arc-use variables, arrival/service-start times, fixed service durations, attraction profits, time windows, and maximum route durations. The objective is usually to maximize collected profit. citeturn470451search4turn740584search4turn812516search19

A convenient generalized notation is:

\[
x_{ijd} =
\begin{cases}
1 & \text{if day } d \text{ moves from } i \text{ to } j,\\
0 & \text{otherwise}
\end{cases}
\]

\[
y_{ivd} =
\begin{cases}
1 & \text{if variant }v\text{ of activity }i\text{ is performed on day }d,\\
0 & \text{otherwise}
\end{cases}
\]

\[
z_i=\sum_{v,d} y_{ivd},
\]

with continuous/integer scheduling variables

\[
t_{ivd}=\text{service start time},\qquad
s_{ivd}=\text{service duration}.
\]

Your existing \(y,z,t,s,x\) structure is consequently well founded. fileciteturn2file0

The standard time-propagation constraint is:

\[
t_j \ge t_i + s_i + \tau_{ij} - M(1-x_{ij}),
\]

or, in CP-SAT, an implication conditioned on \(x_{ij}=1\). Your implication

\[
x_{a,b,d}=1
\Rightarrow
t_{b,d}\ge t_{a,d}+s_{a,d}+c_{a,b}
\]

is a clean CP-SAT equivalent. fileciteturn2file0

TOPTW also normally permits early arrival followed by waiting until a time window opens. OR-Tools' own VRPTW formulation explicitly models a time dimension with slack for waiting. citeturn446145search3turn446145search8

### Variables missing from the present design

The literature suggests several variables that are worth introducing eventually, but not all should be MVP variables.

| Variable | Interpretation | Literature basis | Recommendation |
|---|---|---|---|
| \(u_{iv}\) | utility of a particular activity variant | TTDP and variable-profit OP models distinguish value, not merely selection citeturn812516search0turn812516search20 | **MVP** |
| \(w_{ivd}\) | explicit waiting before activity | TOPTW/VRPTW time-window models permit waiting citeturn446145search3turn470451search4 | **MVP** |
| \(h_d\) | day-active indicator | common route-activation concept; useful to distinguish unused day from required relocation | **MVP** |
| \(b_d\) | unused/free schedule buffer | robustness concept; slack reduces sensitivity to delay | **MVP** |
| \(r_{id}\) | attraction-specific time window | fundamental TOPTW feature citeturn470451search4 | MVP shortly after baseline |
| \(m_{ijd}\) | transportation mode | time-dependent/multimodal TTDP work explicitly models mode choice citeturn470451search5turn812516search1 | Future |
| \(q_{id}\) | time-dependent/crowding-adjusted utility | TTDP research supports time-varying recommendation/profit citeturn470451search3turn812516search13 | Future |
| \(f_d\) | accumulated physical-fatigue state | physical-exertion evidence supports cumulative effects, though tourism optimization literature is less standardized here citeturn973137search11 | Future |
| \(\omega\) | uncertainty scenario | stochastic TTDP/orienteering formulations use scenario or probabilistic travel times citeturn730697search36turn730697search37 | Future |
| \(c_i\) | admission/activity cost | multi-period TTDP commonly includes budget restrictions citeturn470451search8 | Future / optional |

The important observation is that **not every variable people care about needs to enter the solver immediately**. Some can first appear as filters or metadata. That distinction will keep the MVP tractable.

### Activity time and flexible duration

Your current design lets \(s_{ivd}\) vary between minimum, preferred, and maximum values but gives every duration the same parent-level utility. fileciteturn2file0

That is mathematically problematic.

Consider a viewpoint with:

\[
s\in[10,60],\qquad s^{pref}=45.
\]

Under the current objectives, visiting it for 10 minutes yields the same first-stage reward as visiting for 45 minutes. If the 35 saved minutes allow another activity, the solver will naturally truncate the visit, because the preferred-duration penalty is only the third lexicographic objective. That behavior is not a solver bug; it follows directly from the utility definition. fileciteturn2file0

Research has explicitly studied **orienteering with service-time-dependent profit**, where the reward obtained from a location depends on how long the traveler spends there. citeturn812516search20turn812516search13turn812516search0

A simple MVP approximation would use a piecewise utility:

\[
U_i(s)=
\begin{cases}
0 & s<s_i^{min},\\
p_i\frac{s-s_i^{min}}
{s_i^{pref}-s_i^{min}} & s_i^{min}\le s<s_i^{pref},\\
p_i & s\ge s_i^{pref}.
\end{cases}
\]

For example, if the full experience is worth 10 and \(s^{min}=20,\ s^{pref}=60\), then a 40-minute visit receives:

\[
U(40)=10\frac{40-20}{60-20}=5.
\]

This reflects diminishing benefit from prematurely leaving the experience.

A more user-friendly MVP is even simpler: **fixed preferred duration by default**, with flexibility used only when the user explicitly says shortening is acceptable. Your present input contract already leans in this direction. fileciteturn2file0

For hikes, I strongly support the existing explicit-variant policy rather than continuous partial completion. A 3-mile partial route and a 6-mile full route differ in geometry, elevation, destination value, and potentially safety; duration alone should not manufacture a partial hike. Your design already says route changes require distinct variants with their own metrics. fileciteturn2file0

### Variant-specific utility

The current parent activity score

\[
P=\sum_i p_i z_i
\]

gives the same reward to every variant of the same activity. fileciteturn2file0

That will systematically favor variants that consume fewer scarce resources.

Suppose:

- short hike: 2 mi, 1 hr, misses waterfall;
- full hike: 6 mi, 3 hr, reaches waterfall.

If both satisfy the same parent activity \(i\), the optimizer receives identical reward from either. The short variant therefore weakly dominates unless the longer version somehow decreases travel.

A better model is:

\[
P=
\sum_{i,v,d} u_{iv}y_{ivd},
\]

where

\[
u_{iv}=p_i q_{iv},
\qquad 0<q_{iv}\le 1.
\]

Here \(q_{iv}\) represents experience completeness or variant quality.

For example:

\[
q_{\text{short}}=.6,\qquad
q_{\text{full}}=1.
\]

Service-time-dependent profit research provides a strong conceptual basis for making utility sensitive to how much of the experience is actually obtained. citeturn812516search13turn812516search20

**Recommendation: MVP.** This is a small structural change with a large effect on itinerary quality.


## The human factors that matter when people actually plan park trips

This is the most important expansion prompted by your follow-up. A mathematically efficient itinerary can still be a poor vacation.

Tourism and outdoor-recreation studies indicate that travelers make trade-offs involving attraction desirability, accessibility, time, cost, preferred pace, physical capacity, weather, crowding, activity type, trail properties, transportation convenience, and the amount of time available. Multi-day personalization research also explicitly incorporates travel style, expected time at POIs, effort, activity-category diversity, and traveler pace. citeturn973137search0turn973137search6turn470451search8

For hiking specifically, empirical research identifies trail length, elevation gradient, difficulty, terrain/surface, natural attractions, environmental attractiveness, physical limits, and route obstacles among factors affecting trail choice. citeturn344313search0turn344313search6

National-park transportation studies additionally show that parking availability, entrance waits, traffic, shuttle use, and trail crowding influence visitor choices. citeturn344313search3turn344313search8

Weather should not be treated as merely cosmetic metadata. Experimental and observational research shows that expected weather affects tourism choices, particularly outdoor activities; thunderstorms, precipitation, and temperature can change activity or route selection. citeturn973137search3turn344313search13

Crowding is likewise not reducible to “number of people.” Recreation research treats perceived crowding as partly subjective and context dependent, and real-time crowd information can cause travelers to change planned schedules. citeturn973137search4turn973137search5turn344313search21

I would therefore organize trip-quality factors into four classes:

| Class | Examples | Mathematical treatment |
|---|---|---|
| **Hard feasibility** | permit, closure, opening window, exact reservation, physical prohibition, impossible transport | Constraint |
| **Personal capability** | maximum miles, elevation, difficulty, scrambling/exposure tolerance | Constraint initially; soft preference later |
| **Experience utility** | favorite activity types, scenic value, novelty, wildlife, historical interests, desired variants | Objective reward |
| **Comfort/style** | pace, breaks, crowd avoidance, not feeling rushed, exertion balance, spare time | Soft objective / penalties |

That is more robust than trying to put everything into a single “priority” field.

### Replace only-three priority levels with preference dimensions

Your agreed 10/5/2 categorical priority scheme is understandable as an MVP simplification. fileciteturn2file1

But mathematically it has an important property that may not match user intent:

\[
5\times \text{low}=10=\text{one high}.
\]

Similarly,

\[
3\times\text{low}=6>\text{one medium}.
\]

Therefore the system does **not** mean “always favor high over medium over low.” It means “these are additive cardinal utilities with values 10, 5, and 2.”

If that is intentional, fine.

If the intended semantics are categorical tiers, then the objective should instead be hierarchical:

\[
\max N_{\text{high}},
\]

then

\[
\max N_{\text{medium}},
\]

then

\[
\max N_{\text{low}}.
\]

Alternatively, let the user supply utility values.

Tourism research generally treats preference as user-specific utility rather than assuming universal categorical scores. citeturn740584search24turn973137search10turn470451search6

**Recommendation: change before MVP implementation.** Keep the friendly labels in the UI, but make their mathematical semantics explicit.

### Diversity and diminishing marginal utility

A schedule containing six overlooks may technically have high priority, but many travelers would prefer a mixture of hikes, viewpoints, museums, wildlife, and meals.

Research has modeled multi-day itinerary satisfaction with diversity objectives and count-dependent profit, and sightseeing-tour choice research has explored diminishing marginal rewards across similar attractions. citeturn470451search6turn973137search13

A simple later objective is:

\[
U_{\text{cat}}=
\sum_{c}
g_c(n_c),
\]

where \(n_c\) is the number of selected activities in category \(c\), and \(g_c\) is concave.

For example:

\[
g_c(n)=a_c(1-e^{-bn}).
\]

The first scenic overlook produces substantial utility; the sixth contributes less.

**Recommendation: future, but design the schema now** by retaining activity categories.

### Schedule density

One of the biggest missing human factors is **how packed the schedule feels**.

The current objective does not penalize a day that uses every available minute. fileciteturn2file0

Define daily free buffer:

\[
b_d=
A_d-
(F_d-B_d),
\]

where \(A_d\) is the user's available outing window.

A simple comfort objective could maximize minimum daily buffer:

\[
\max \min_d b_d,
\]

or penalize schedules below a preferred reserve \(R_d\):

\[
q_d=\max(0,R_d-b_d)
\]

and

\[
\min \sum_d q_d.
\]

This would directly encode “I don't want every day scheduled down to the minute.”

**Recommendation: MVP as an optional soft preference.** Even a 30-minute desired reserve is likely to improve perceived realism substantially.


## Critical assessment of the current formulation

### The CP-SAT daily circuit is sound, but expensive

The forced \(E\rightarrow S\) bookkeeping arc plus inactive self-loops is a standard way to use a circuit constraint to represent a path with optional nodes. Your formulation also wisely excludes the bookkeeping arc from cost and time. fileciteturn2file0 OR-Tools provides `AddCircuit` support in CP-SAT, including production examples using circuit variables. citeturn446145search5

For \(n\) possible visit nodes and \(D\) days, a dense arc formulation has approximately

\[
O(Dn^2)
\]

arc binaries.

At \(n=40,D=7\):

\[
7(40^2)\approx11{,}200
\]

potential visit-to-visit arc variables before pruning.

That size is not inherently unreasonable for CP-SAT, but 10-second behavior cannot be predicted from variable count alone; propagation strength, optionality, time domains, variants, and symmetry matter substantially. OR-Tools itself cautions that general routing problems become computationally difficult rapidly and may produce good but unproven solutions under finite budgets. citeturn446145search4

Your proposed 15/3, 25/5, and 40/7 empirical benchmark ladder is therefore exactly the right attitude. fileciteturn2file0

### Travel as the second lexicographic objective is too dominant

Current:

\[
\max P
\rightarrow
\min T
\rightarrow
\min D.
\]

fileciteturn2file0

This means **one minute less driving always beats any improvement in schedule comfort, waiting, variant quality, or preferred duration**, provided optional priority is tied.

That is mathematically consistent but not necessarily psychologically realistic.

Multi-objective tourism studies explicitly consider conflicting goals such as satisfaction and time/cost rather than treating transportation minimization as an absolute second-level priority. citeturn973137search1turn470451search7turn973137search10

I would instead recommend:

\[
\max U
\]

then, within equal or near-equal \(U\),

\[
\max R
\]

then

\[
\min T,
\]

where \(R\) represents robustness/comfort.

A stronger later model would permit a small utility sacrifice for a large travel improvement through an \(\epsilon\)-constraint:

\[
U\ge U^*-\epsilon_U
\]

followed by

\[
\min T.
\]

For example, if the optimal utility is 100, a user could allow:

\[
U\ge98
\]

and ask for the least-travel itinerary within 2% of maximum experience value.

That is often more intuitive than exact lexicographic equality.

### Waiting is currently unconstrained enough to create strange schedules

Your time propagation uses:

\[
t_b\ge t_a+s_a+c_{ab}
\]

so the difference can become waiting. fileciteturn2file0

Waiting is necessary for opening times and reservations. The problem is that, absent those reasons, the solver can insert arbitrary internal idle time because waiting has no objective cost.

The literature has explicitly examined waiting in TTDP and found that adding waiting can increase model complexity without necessarily improving route quality when time-dependent utility does not justify it. citeturn470451search1turn470451search3

Introduce:

\[
w_{ab,d}
=
t_b-(t_a+s_a+c_{ab})
\]

when arc \(a\rightarrow b\) is active.

Then distinguish:

\[
w^{necessary}
\]

from

\[
w^{discretionary}.
\]

For the MVP, simply minimizing total waiting after higher-priority goals is sufficient:

\[
W=\sum w_{ab,d}.
\]

Even better, canonicalize schedules by choosing the earliest feasible start times after the visit sequence has been chosen.

**Recommendation: MVP.**

### Unknown endpoints currently create a hidden optimization bias

The design currently assigns zero access cost when a start or end location is unknown and warns that totals omit it. fileciteturn2file0

That is transparent in reporting, but it still affects optimization.

Suppose:

- Day A has a known hotel 45 minutes from a trail.
- Day B has unknown start location.

The model sees:

\[
c_{\text{start,A},i}=45,
\qquad
c_{\text{start,B},i}=0.
\]

It may therefore assign the trail to Day B solely because missing data looks cheaper.

That is not missing-data neutrality; it is **optimistic imputation**.

I recommend three modes:

\[
\texttt{known endpoint}
\]

→ include access travel;

\[
\texttt{open endpoint}
\]

→ intentionally free start/end selected by user;

\[
\texttt{unknown endpoint}
\]

→ schedule may be generated, but endpoint access must not participate in cross-day travel comparisons.

Practically, if any compared day's endpoint is unknown, either disable boundary travel from the travel objective or report travel minimization as partial.

**Recommendation: MVP.**

### Empty-day semantics need an explicit binary variable

The design currently allows an empty day via \(S\rightarrow E\), and if both endpoints are known, that movement is charged. fileciteturn2file0

There are actually two different semantic cases:

1. **Unused calendar day:** traveler does nothing; no relocation should occur.
2. **Transit day:** traveler must move from one endpoint to another even with no selected attractions.

Add:

\[
h_d\in\{0,1\}
\]

for “itinerary day active,” plus perhaps

\[
r_d^{endpoint}\in\{0,1\}
\]

for “endpoint relocation required.”

Then an unused day can be genuinely empty while an arrival/departure day can still require transit.

**Recommendation: MVP schema decision.**

### Unknown-data withholding is defensible but should evolve toward interval uncertainty

Your current policy withholds an activity/day pair when an active hard restriction cannot be checked and carefully restricts proof claims. fileciteturn2file0

For safety-related hard limits, this is prudent.

But unknown data should ideally have three representations:

\[
\text{known exact},
\qquad
\text{known interval},
\qquad
\text{unknown}.
\]

If hiking gain is known only to lie in:

\[
g_i\in[400,550],
\]

and remaining daily capacity is 700 m, the activity is safely admissible. If remaining capacity is 450 m, feasibility is uncertain.

This produces a natural robust constraint:

\[
\sum_i g_i^{max}y_i\le G_d
\]

when the user requests conservative planning.

**Recommendation: interval support is future work; preserve current withholding behavior for MVP.**

### The fallback policy is logically clean but operationally too strict

Your fallback only runs after **proven infeasibility**, and shares the same 10-second global deadline. fileciteturn2file0 fileciteturn2file1

That protects semantics beautifully: a timeout cannot be mislabeled infeasible.

However, under a hard real-time budget, the consequence may be:

> no original plan proved feasible/infeasible, no fallback attempted.

That is correct but poor UX.

I would separate epistemic status from alternative generation:

- **Original:** unknown.
- **Best-effort alternative:** generated under a clearly relaxed model.
- **Claim:** “This is not evidence that the original requirements are infeasible.”

You can therefore generate a relaxed candidate without asserting that relaxation was necessary.

Mathematically:

\[
\max \sum_{i\in M} z_i
\]

subject to all protected constraints, exactly as your fallback currently proposes. fileciteturn2file0

The only change is the trigger.

**Recommendation: revisit before product release; acceptable to keep proof-gated fallback for the first educational prototype.**

### Sequential lexicographic proof is the biggest 10-second implementation risk

Your current procedure requires objective stage 1 to be **proven optimal** before fixing its value and moving to stage 2. The same shared 10-second deadline also funds fallback. fileciteturn2file0

CP-SAT distinguishes OPTIMAL, FEASIBLE, INFEASIBLE, and UNKNOWN; reaching a time limit can leave a good incumbent without proof of optimality. citeturn446145search0turn446145search1

Consequently, a difficult first objective might consume nearly the entire budget, meaning travel optimization never occurs.

There are three reasonable approaches.

**Sequential exact lexicographic**

\[
\max f_1
\rightarrow
f_1=f_1^*
\rightarrow
\min f_2.
\]

Advantages: transparent proofs.

Disadvantage: stage-budget starvation.

**Single safely scaled objective**

If valid bounds are known, define:

\[
\max \;
M_1 f_1-M_2f_2-f_3
\]

with

\[
M_1>\max(M_2f_2+f_3).
\]

That mathematically reproduces lexicographic preference in one solve.

For example, if total travel can never exceed 10,000 min and duration deviation never exceeds 3,000:

\[
M_1>13{,}000
\]

is sufficient for a one-unit improvement in \(f_1\) to dominate everything below it.

Advantages: solver searches all criteria in one run.

Disadvantages: larger coefficients and less intuitive stage-specific bounds.

**\(\epsilon\)-constraint optimization**

First obtain a high-quality utility solution \(\hat U\), then require:

\[
U\ge \hat U-\epsilon
\]

and optimize travel.

This gives a controlled quality/travel trade-off but no longer represents strict lexicographic optimality unless \(\epsilon=0\).

**Recommendation:** benchmark sequential lexicographic versus safely scaled single-objective CP-SAT on your synthetic suite. Do not commit to shared-stage sequencing before seeing the empirical results.


## Physical effort, uncertainty, and realistic park behavior

### Distance and elevation are insufficient measures of hiking difficulty

Your present physical model uses:

\[
\sum distance_i y_i\le D_d,
\]

\[
\sum gain_i y_i\le G_d,
\]

\[
\sum hikeTime_i y_i\le H_d.
\]

fileciteturn2file0

These are excellent first constraints because they are interpretable.

But physiological research shows that walking energy expenditure depends on grade and can differ substantially between level, uphill, and downhill walking. Validated energy-expenditure equations incorporate terrain slope, walking speed, body/load characteristics, and grade. citeturn730697search22turn730697search30

Trail-choice research also finds terrain gradient, surface, difficulty, obstacles, and environmental characteristics relevant to hikers' choices. citeturn344313search0

A later physical-cost metric could therefore be:

\[
E_i=
\sum_{e\in route_i}
MET(v_e,g_e,L)\Delta t_e,
\]

where:

- \(v_e\): speed on route segment \(e\),
- \(g_e\): grade,
- \(L\): carried load,
- \(\Delta t_e\): duration.

Then constrain:

\[
\sum_i E_i y_{id}\le E_d^{max}.
\]

This would eventually be superior to elevation gain alone.

However, it requires good trail geometry, elevation profiles, speed assumptions, and personal calibration.

**Recommendation: do not put metabolic modeling in MVP.** Keep distance/gain/time caps and collect the data needed to support a future energy model.

### Cumulative fatigue and recovery

Repeated multi-day hiking can produce measurable fatigue-related changes; one four-day hiking study found progressive/post-exercise effects consistent with local and general fatigue and neuromuscular adaptation. citeturn973137search11

A simple future state model is:

\[
F_{d+1}=
\rho F_d+
\sum_i e_i y_{id},
\]

where:

- \(F_d\): fatigue entering day \(d\),
- \(e_i\): exertion generated by activity \(i\),
- \(0\le\rho\le1\): fraction of fatigue retained after overnight recovery.

Then impose:

\[
F_d\le F^{max}
\]

or penalize:

\[
\sum_d F_d.
\]

This captures the intuition that:

> two 4,000-ft days back-to-back may feel different from the same two hikes separated by an easy day.

A more robust user-facing implementation may simply classify days as light/moderate/strenuous and discourage consecutive strenuous days before attempting physiological calibration.

**Recommendation: future; begin with an exertion-balance soft penalty rather than claiming a medical fatigue model.**

### Schedule robustness and uncertain durations

Static deterministic durations are a substantial simplification. Real trips experience variable hiking pace, parking delays, shuttle waits, queues, meal overruns, weather, and traffic.

Research has formulated orienteering with both time-dependent and stochastic travel times, including scenario-based models and chance constraints. citeturn730697search36turn730697search27turn730697search37

If travel duration is random:

\[
\tilde \tau_{ij},
\]

a chance constraint can require:

\[
P(F_d\le L_d)\ge1-\alpha.
\]

For \(\alpha=0.05\), the plan should finish on time with at least 95% modeled probability.

A simpler MVP robustness mechanism is deterministic buffering:

\[
\tau_{ij}^{plan}
=
\tau_{ij}+\beta_{ij},
\]

and

\[
s_i^{plan}=s_i+\gamma_i.
\]

For example:

\[
\beta_{ij}=10\text{ min}
\]

for parking-sensitive transfers.

Another useful metric is schedule slack:

\[
Slack_d=L_d-F_d.
\]

Maximizing minimum slack:

\[
\max \min_d Slack_d
\]

makes the plan less brittle.

**Recommendation: MVP should support a simple user-selected buffer or target free-time reserve. Stochastic optimization should wait until empirical distributions exist.**

### Time-dependent travel

Static travel is appropriate for the synthetic-first phase, and your design correctly labels it as such. fileciteturn2file0

But park transportation can depend strongly on departure time, particularly with scheduled shuttles.

Then:

\[
\tau_{ij}=\tau_{ij}(t_i).
\]

Research on personalized tourist guides has explicitly modeled public-transit waiting and time-dependent travel in TD-TOPTW formulations. citeturn470451search5turn812516search5

This eventually allows the optimizer to represent:

\[
\text{walk to stop}
+
\text{wait}
+
\text{shuttle ride}
+
\text{walk to trailhead}.
\]

**Recommendation: future, after static single-mode optimization is validated.**

### Weather, daylight, crowds, and safety

These should initially enter as **time-dependent eligibility and utility modifiers**, not as one giant “difficulty score.”

For attraction \(i\) at time \(t\):

\[
u_i(t)
=
u_i^0
+
q_i^{sunset}(t)
-
q_i^{crowd}(t)
-
q_i^{weather}(t).
\]

Research on time-dependent TTDP already models attraction profit as a function of visit timing, while crowding studies show that perceived crowding can alter tourist behavior and satisfaction. citeturn470451search3turn973137search5

Hard safety closure:

\[
y_{id}=0.
\]

Soft poor-weather preference:

\[
u_{id}^{weather}<u_i^0.
\]

This distinction is important: thunderstorms may make some hikes unacceptable, whereas cloudy skies may merely reduce sunset-viewpoint utility.

**Recommendation: later.** Keep closures/permits as hard availability data before introducing probabilistic weather utility.


## Solver technologies, scaling, and validation

### Solver comparison

| Approach | Strengths for this problem | Weaknesses | Recommendation |
|---|---|---|---|
| **CP-SAT** | Excellent Boolean logic, optional activities, exact locks, resources, circuit constraints, integer timing; strong feasibility reasoning | Dense routing arcs; strict lexicographic staging can consume budget | **Primary MVP candidate** citeturn446145search0turn446145search5 |
| **OR-Tools Routing** | Mature VRP/TW machinery, dimensions, dropped visits, route-focused local search | Complex variant logic, service-dependent utility and bespoke hierarchical constraints can be awkward | **Required baseline** citeturn446145search3turn446145search4 |
| **MILP/MIP** | Very transparent mathematical model; strong bounds; rich exact-method literature | Big-M timing formulations can be weak; commercial solvers may outperform open-source options | Research comparison / later citeturn730697search4 |
| **Classical CP** | Natural scheduling semantics | OR-Tools recommends CP-SAT as its primary CP technology; old CP remains mainly under Routing citeturn446145search6turn446145search7 | Not primary |
| **ILS/VNS/Tabu** | Historically very strong for TOPTW and real-time TTDP; flexible neighborhoods | No simple proof of optimality; harder validation of complex hard logic | **Strong future performance baseline** citeturn470451search4turn812516search19turn812516search13 |
| **ALNS** | Effective for rich routing variants and scalable neighborhoods | Implementation complexity and no proof | Future large instances |
| **Hybrid/matheuristic** | Can separate selection/routing from scheduling; variable-duration OP literature shows success | More engineering | Future if CP-SAT scaling disappoints citeturn812516search20 |
| **Exhaustive enumeration** | Ground truth for tiny cases | Exponential growth | **Keep exactly as planned** fileciteturn2file0 |

There is no research basis for declaring CP-SAT universally superior to specialized TOPTW heuristics at your target size. TOPTW literature has repeatedly obtained strong real-time performance from iterated local search, variable-neighborhood search, tabu search, and related heuristics. citeturn470451search4turn812516search19turn730697search0

CP-SAT remains an excellent first choice here because your educational objective values inspectable constraints and proof status, and because the model contains many Boolean logical rules beyond plain routing. That is a **design recommendation**, not a literature-derived performance claim.

### Clustering and decomposition

For much larger geographic problems, decomposition becomes attractive. The Vacation Planning Problem literature uses multi-level clustering for broad geographic regions, and personalized multi-day research commonly groups attractions geographically before constructing routes. citeturn730697search35turn973137search6

A simple decomposition is:

\[
\text{candidate POIs}
\rightarrow
\text{geographic clusters/day candidates}
\rightarrow
\text{within-cluster route solve}.
\]

But this can miss global optima: an attraction near the boundary may belong on another day.

At only 40 activities over seven days, **I would not cluster for the first model**. Use it later if benchmark data show scaling problems.

### Public benchmarks

You have several strong validation sources.

The KU Leuven Orienteering Problem test library provides OPTW/TOPTW instances derived from Solomon VRPTW and Cordeau datasets, along with references, generators, and best-known results. citeturn740584search4

The broader OPLIB resource collects orienteering variants and benchmarks. citeturn740584search2

Solomon VRPTW instances remain foundational benchmarking data for time-window routing research. citeturn730697search18turn730697search4

A recent public TOPTW repository contains benchmark instances and implementations of GA, simulated annealing, tabu search, GRASP, ant colony optimization, and particle swarm optimization; I would treat it as a reproducible engineering comparison source rather than primary academic authority. citeturn740584search0turn740584search1

Open-source research implementations also exist for branch-and-cut OP methods and specialized orienteering variants. citeturn740584search16turn740584search6

For realistic TTDP validation, published work includes real instances for Granada, San Sebastián, Athens, Shiraz, Tenerife, Tehran, and multiple U.S. cities, though data availability varies by study. citeturn740584search23turn470451search5turn812516search5turn812516search13turn812516search1turn470451search6turn470451search8

### Recommended benchmark ladder

Your existing synthetic sizes should remain:

\[
15/3,\qquad25/5,\qquad40/7
\]

at both 10 and 30 seconds. fileciteturn2file0

I would add four benchmark families:

| Family | Purpose |
|---|---|
| Tiny exhaustive \(4\!-\!9\) activities | correctness and true lexicographic optimum |
| Published TOPTW instances | external comparison |
| Adversarial synthetic cases | expose objective pathologies |
| Real Zion subset | ecological validity |

Adversarial cases should intentionally test:

- five low priorities versus one high;
- short versus full variants;
- arbitrary waiting;
- unknown versus known endpoint;
- exact reservation splitting a day;
- long travel to a very high-value POI;
- three strenuous hikes across consecutive days;
- two nearly equal utility schedules with radically different slack;
- missing physical data on a protected hike;
- infeasible mandatory set under a short deadline.

Those cases will tell you much more about product quality than average random instances.


## Prioritized changes and research bibliography

### Prioritized formulation changes

My recommended order, distinguishing changes to **agreed decisions** from the **proposed defaults** still under review, is:

| Priority | Change | Why | Status relative to current design |
|---|---|---|---|
| **P0** | Clarify whether 10/5/2 are additive utilities or strict priority tiers | Current arithmetic can let multiple lows beat a high | Revisits an agreed decision fileciteturn2file1 |
| **P0** | Give variants distinct utility/completeness values | Otherwise shortest variant tends to dominate | Extends agreed variant design |
| **P0** | Add explicit waiting/slack accounting | Prevent arbitrary idle schedules | New variable |
| **P0** | Distinguish unknown endpoint from intentionally open endpoint | Prevent zero-cost missing-data bias | Improves a proposed default fileciteturn2file0 |
| **P0** | Introduce explicit inactive-day semantics | Separates rest day from required relocation | Resolves an open question fileciteturn2file1 |
| **P1** | Benchmark sequential lexicographic versus safely scaled single solve | Shared 10-second staging may starve lower objectives | Revisits a proposed default |
| **P1** | Add schedule-reserve/comfort objective | Travelers care about pace, not just travel time | New |
| **P1** | Make flexible duration utility-dependent or fixed by default | Avoid pathological truncation | Refines agreed flexibility |
| **P1** | Add generic activity time windows | Fundamental TTDP realism | Already deferred |
| **P1** | Keep hard distance/gain/time caps but record terrain/slope data | Supports future effort modeling | Existing caps retained |
| **P2** | Add diversity/diminishing-return utility | Avoid repetitive high-score itineraries | Future |
| **P2** | Add exertion balance across days | Improves multi-day realism | Already conceptually deferred |
| **P2** | Add deterministic schedule buffers | Cheap robustness | Future but early |
| **P3** | Add time-dependent travel/shuttle routing | High real-world value, high data complexity | Deferred |
| **P3** | Add crowd/weather/time-dependent utility | Valuable but requires reliable temporal data | Deferred |
| **P3** | Add stochastic/chance-constrained scheduling | Requires calibrated uncertainty distributions | Deferred |
| **Exclude from MVP** | Physiological metabolic/fatigue prediction | Data/personalization burden too high for early value | Future research only |
| **Exclude from MVP** | Geographic clustering | 40 candidates is small enough to test direct optimization first | Later scaling tool |

The existing independent validator, tiny exhaustive oracle, proof-status reporting, source provenance, candidate withholding, and “feasible does not mean safe” stance should all remain. They are some of the strongest parts of the current specification. fileciteturn2file0

### Revised MVP objective

I would test this formulation first:

\[
\boxed{
\max U
}
\]

where

\[
U=\sum_{i,v,d}u_{iv}y_{ivd}.
\]

Subject to the same hard requirements already specified.

Then:

\[
\boxed{
\max B
}
\]

where \(B\) is either total usable reserve or minimum-day reserve.

Then:

\[
\boxed{
\min(T+\lambda W)
}
\]

where:

- \(T\): transportation minutes,
- \(W\): discretionary waiting.

Finally:

\[
\boxed{
\min D
}
\]

where:

\[
D=\sum |s_{ivd}-s_{iv}^{pref}y_{ivd}|.
\]

Whether these should be exact lexicographic stages, safe scalarization, or \(\epsilon\)-constraint stages should be decided empirically through the benchmark harness rather than philosophically.

### Selected bibliography

**Core orienteering and TTDP**

Vansteenwegen, P., Souffriau, W., & Van Oudheusden, D. “The orienteering problem: A survey.” *European Journal of Operational Research* 209(1), 1–10. DOI: [10.1016/j.ejor.2010.03.045](https://doi.org/10.1016/j.ejor.2010.03.045). citeturn730697search20

Gunawan, A., Lau, H. C., & Vansteenwegen, P. “Orienteering Problem: A survey of recent variants, solution approaches and applications.” *European Journal of Operational Research* 255(2), 315–332. DOI: [10.1016/j.ejor.2016.04.059](https://doi.org/10.1016/j.ejor.2016.04.059). citeturn730697search29

Ruiz-Meza, J., & Montoya-Torres, J. R. “A systematic literature review for the tourist trip design problem: Extensions, solution techniques and future research lines.” *Operations Research Perspectives* 9, 100228. DOI: [10.1016/j.orp.2022.100228](https://doi.org/10.1016/j.orp.2022.100228). citeturn470451search0

Vansteenwegen, P., Souffriau, W., Vanden Berghe, G., & Van Oudheusden, D. “Iterated local search for the team orienteering problem with time windows.” *Computers & Operations Research* 36(12), 3281–3290. DOI: [10.1016/j.cor.2009.03.008](https://doi.org/10.1016/j.cor.2009.03.008). citeturn470451search4

Kotiloglu, S., Lappas, T., Pelechrinis, K., & Repoussis, P. P. “Personalized multi-period tour recommendations.” *Tourism Management* 62. DOI: [10.1016/j.tourman.2017.03.005](https://doi.org/10.1016/j.tourman.2017.03.005). citeturn470451search8

**Variable service duration and utility**

Yu, Q., Fang, K., Zhu, N., & Ma, S. “A matheuristic approach to the orienteering problem with service time dependent profits.” *European Journal of Operational Research* 273(2), 488–503. DOI: [10.1016/j.ejor.2018.08.007](https://doi.org/10.1016/j.ejor.2018.08.007). citeturn812516search20

Khodadadian et al. “Time dependent orienteering problem with time windows and service time dependent profits.” *Computers & Operations Research* 143, 105794. DOI: [10.1016/j.cor.2022.105794](https://doi.org/10.1016/j.cor.2022.105794). citeturn812516search13

“Solving the tourist trip design problem with time windows and variable profit using incremental local search.” *Applied Soft Computing* 155, 111399. DOI: [10.1016/j.asoc.2024.111399](https://doi.org/10.1016/j.asoc.2024.111399). citeturn812516search0

**Time-dependent and stochastic routing**

“Integrating public transportation in personalised electronic tourist guides.” *Computers & Operations Research*. DOI: [10.1016/j.cor.2011.03.020](https://doi.org/10.1016/j.cor.2011.03.020). citeturn470451search5

“Heuristics for the time dependent team orienteering problem: Application to tourist route planning.” *Computers & Operations Research* 62, 36–50. DOI: [10.1016/j.cor.2015.03.016](https://doi.org/10.1016/j.cor.2015.03.016). citeturn812516search5

“Solving the stochastic time-dependent orienteering problem with time windows.” *European Journal of Operational Research*. citeturn730697search36

“The data-driven time-dependent orienteering problem with soft time windows.” *EURO Journal on Transportation and Logistics*. DOI: [10.1016/j.ejtl.2023.100112](https://doi.org/10.1016/j.ejtl.2023.100112). citeturn730697search27

**Human-centered tourist utility**

Rodríguez et al. “Interactive design of personalised tourism routes.” *Tourism Management* 33(4), 926–940. DOI: [10.1016/j.tourman.2011.09.014](https://doi.org/10.1016/j.tourman.2011.09.014). citeturn973137search1

Ghobadi et al. “An integrated recommender system for multi-day tourist itinerary.” *Applied Soft Computing*. DOI: [10.1016/j.asoc.2023.110942](https://doi.org/10.1016/j.asoc.2023.110942). citeturn470451search6

Porras, C., Pérez-Cañedo, B., Pelta, D. A., & Verdegay, J. L. “A Critical Analysis of a Tourist Trip Design Problem with Time-Dependent Recommendation Factors and Waiting Times.” *Electronics* 11(3), 357. DOI: [10.3390/electronics11030357](https://doi.org/10.3390/electronics11030357). citeturn470451search3

Shen, K. et al. “Calibration of sightseeing tour choices considering multiple decision criteria with diminishing reward.” citeturn740584search24

**Outdoor recreation and hiking**

Lontai-Szilágyi et al. “The Preference Analysis for Hikers’ Choice of Hiking Trail.” *Sustainability* 14(11), 6795. DOI: [10.3390/su14116795](https://doi.org/10.3390/su14116795). citeturn344313search0

Peterson, B. A., Brownlee, M. T., & Marion, J. L. “Mapping the relationships between trail conditions and experiential elements of long-distance hiking.” *Landscape and Urban Planning* 180, 60–75. DOI: [10.1016/j.landurbplan.2018.06.010](https://doi.org/10.1016/j.landurbplan.2018.06.010). citeturn344313search6

Vieira, M. F. et al. “Effects of four days hiking on postural control.” *PLOS ONE*. DOI: [10.1371/journal.pone.0123214](https://doi.org/10.1371/journal.pone.0123214). citeturn973137search11

“Estimating Energy Expenditure during Level, Uphill, and Downhill Walking.” *Medicine & Science in Sports & Exercise*. DOI: [10.1249/MSS.0000000000002002](https://doi.org/10.1249/MSS.0000000000002002). citeturn730697search22

Scarf, P. “Route choice in mountain navigation, Naismith's rule, and the equivalence of distance and climb.” *Journal of Sports Sciences*. DOI: [10.1080/02640410600874906](https://doi.org/10.1080/02640410600874906). citeturn730697search38

**Visitor behavior, crowding, and weather**

Wanner, A., Mostegl, N., & Pröbstl-Haider, U. “Walking on sunshine: Application of a choice experiment to understand impacts of climate change on tourism attractions.” *Journal of Outdoor Recreation and Tourism*. DOI: [10.1016/j.jort.2024.100837](https://doi.org/10.1016/j.jort.2024.100837). citeturn973137search3

Chang, J. H., & Lee, C. H. “The effect of real-time crowding information on tourists’ procrastination of planned travel schedule.” *Journal of Hospitality and Tourism Management*. DOI: [10.1016/j.jhtm.2023.06.001](https://doi.org/10.1016/j.jhtm.2023.06.001). citeturn973137search5

Nemeth, N., Adams, V. M., & Byrne, J. A. “Factors affecting the preparedness of overnight hikers in national parks.” *Journal of Outdoor Recreation and Tourism*. DOI: [10.1016/j.jort.2021.100388](https://doi.org/10.1016/j.jort.2021.100388). citeturn973137search7

**Benchmarks and implementations**

KU Leuven, *The Orienteering Problem: Test Instances*, including OPTW/TOPTW instances and generators. citeturn740584search4

SMU OPLIB, *The Orienteering Problem Library*. citeturn740584search2

OR-Tools official CP-SAT documentation. citeturn446145search0turn446145search1

OR-Tools official VRPTW and routing documentation. citeturn446145search3turn446145search4

The main evidence limitation is that the TTDP literature is much richer for **urban sightseeing POIs** than for national-park hiking networks. Variables such as terrain exposure, parking scarcity, trailhead access, shuttle dependency, weather risk, repeated hiking fatigue, and shared trail geometry are not standardized in one mature park-itinerary model. The hiking physiology literature can inform those extensions, but translating population-level equations into individualized itinerary constraints would require empirical calibration and should not be presented as a safety model. citeturn730697search22turn973137search11turn344313search0

The strongest near-term path is consequently to build a **clean deterministic rich-TOPTW prototype**, but make its utility and schedule-comfort model more realistic before adding stochasticity or physiological complexity. Your requirements already anticipate many of the later factors—work blocks, transport modes, pace, meals, permits, daylight, weather, closures, history-aware duration estimates, and exertion balancing—so the product architecture is directionally compatible with this progression. fileciteturn2file2