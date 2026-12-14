# Poster presentation — Team UG5

[Open the official poster and follow along](UG5%20Poster%20Official.pdf)

Imagine you're standing in front of our poster at the research exhibition. I'll present it to you from the beginning, assuming you have no previous knowledge of EEG, neuroscience, or machine learning.

---

## 1. Background — Why did we conduct this research?

Hello everyone, we are Team UG5, and today I'd like to introduce our research on **brain-state dynamics in Parkinson's disease using EEG microstates across rest and three cognitive tasks.**

Let me start with a question.

**Can we understand someone's cognitive ability simply by observing their brain's electrical activity?**

When we think about Parkinson's disease, or PD, we usually think about physical symptoms such as hand tremors, slow movement, and muscle stiffness.

However, Parkinson's disease can also affect cognitive abilities, including attention, memory, and decision-making.

To assess cognition, researchers commonly use a test called the **Montreal Cognitive Assessment (MoCA)**.

It is a 30-point cognitive screening test. In our study, we divided participants into two categories.

| MoCA score | Classification |
|---|---|
| 26–30 | Above the impairment screening cutoff |
| Below 26 | Possible cognitive impairment |

We wanted to investigate whether brain activity could help us identify people who score below this threshold.

To do that, we used EEG.

### What is EEG?

EEG stands for **electroencephalography**.

Imagine placing 64 small electrodes across someone's scalp. Each electrode continuously measures electrical voltage.

At any particular moment, we can combine these 64 measurements to create a map of electrical activity across the scalp.

If we observe these maps over time, something interesting happens.

The electrical patterns remain relatively stable for approximately 100 milliseconds before switching to another pattern.

These recurring patterns are called **EEG microstates**.

Imagine watching a video of brain activity frame by frame.

```text
Time →      0 ms       100 ms      200 ms      300 ms      400 ms

Pattern       A           C           C           E           B

              ──────────── Brain activity ────────────
```

Instead of analyzing millions of individual voltage measurements, we can summarize brain activity as a sequence of recurring patterns.

This makes the data easier to interpret and compare between people.

### What is our research gap?

Previous research on Parkinson's disease microstates has primarily investigated resting-state EEG.

However, cognitive difficulties might become more apparent when someone is actively performing a task.

That motivated our central research question.

> **Do EEG microstates recorded during cognitive tasks provide additional information about cognitive impairment beyond resting EEG, behavioral performance, age, sex, and Parkinson's diagnosis?**

---

## 2. Data and pipeline — How did we conduct the experiment?

*Let's move to the top-right section of our poster.*

We used a publicly available EEG dataset from the University of Iowa, containing 149 participants.

| Group | Participants |
|---|---:|
| Parkinson's disease | 100 |
| Healthy controls | 49 |
| **Total** | **149** |

Participants underwent four recording conditions.

### Condition 1 — Resting state

Participants relaxed with their eyes open.

This provides a baseline measurement of brain activity when they are not actively performing a cognitive task.

### Condition 2 — Simon task

This task investigates how people handle conflicting information.

Imagine that I give you the following instructions.

- When you see a **red square**, press the left button.
- When you see a **blue square**, press the right button.
- Ignore where the square appears.

Now consider these two situations.

```text
Congruent trial                 Incongruent trial

┌─────────────────┐             ┌─────────────────┐
│                 │             │                 │
│  🟥      +      │             │        +    🟥  │
│                 │             │                 │
└─────────────────┘             └─────────────────┘

Press LEFT                      Press LEFT
Location agrees                 Location conflicts
with the correct response       with the correct response
```

In both cases, you must press left.

However, in the second situation, the square appears on the right, which may automatically encourage you to press the wrong button.

Your brain must resolve this conflict.

This allows us to investigate **cognitive control**.

### Condition 3 — Oddball task

Participants encounter frequent stimuli and occasional unusual stimuli.

Imagine hearing the following sequence.

```text
Beep — Beep — Beep — Beep — BOOP — Beep — Beep
                              ↑
                         Rare stimulus
```

This task investigates how the brain responds to unexpected information.

### Condition 4 — Interval Timing task

Participants estimate time intervals.

This allows us to investigate brain activity associated with time perception and estimation.

Together, these tasks allow us to examine different aspects of cognitive processing.

---

### How did we process the EEG?

Now, look at the pipeline at the top right.

```text
Rest + Simon EEG
       ↓
    GFP peaks
       ↓
 Modified K-means
       ↓
 Five microstate maps
       ↓
 Apply to all four conditions
       ↓
 Extract numerical features
       ↓
 Statistics and machine learning
```

Let me explain each step.

**Step 1. Identify GFP peaks**

GFP stands for Global Field Power.

It measures how much the electrical voltage varies across the electrodes at a particular moment.

We selected moments when the electrical field was particularly strong, making the spatial patterns easier to identify.

**Step 2. Perform modified K-means clustering**

We collected these scalp maps and asked an algorithm to group similar-looking patterns together.

This is called **unsupervised learning** because we don't tell the algorithm which patterns belong to patients or healthy controls.

The algorithm discovers recurring patterns from the EEG itself.

**Step 3. Back-fitting**

After discovering our representative patterns, we compared every moment of EEG against them and assigned it to the most similar pattern.

We used the same templates across all four recording conditions.

This is important because it allows us to compare the same brain-state patterns across different tasks.

**Step 4. Calculate coverage**

Coverage is one of the most important concepts for understanding this poster.

It means the percentage of recording time spent in a particular microstate.

For example, imagine a 100-second recording.

| Microstate | Time spent | Coverage |
|---|---:|---:|
| A | 15 seconds | 15% |
| B | 25 seconds | 25% |
| C | 30 seconds | 30% |
| D | 10 seconds | 10% |
| E | 20 seconds | 20% |

If someone spends 20 seconds in state E during a 100-second recording, their E coverage is 20%.

We can now compare these numerical measurements across participants and tasks.

After quality control, we had 139 participants for our main Rest and Simon comparison, 136 for the conflict analysis, and 135 for cognitive prediction.

---

## 3. Unsupervised learning — How many brain states should we use?

*Let's move to the large middle section of the poster.*

Before we could compare patients and controls, we had to answer an important methodological question.

**How many recurring brain-state patterns should we identify?**

In K-means clustering, **K represents the number of clusters** we ask the algorithm to discover.

For example,

- K = 4 gives us four representative patterns.
- K = 5 gives us five representative patterns.
- K = 6 gives us six representative patterns.

We ultimately selected five microstates.

### Understanding the five maps

![Five EEG microstate templates](figures/print/fig_templates_K5.png)

Each circle represents a view of the head from above.

The colors represent the spatial distribution of electrical voltage across the scalp.

The letters A, B, C, D, and E are simply names assigned to recurring patterns.

An important clarification is that the red and blue colors represent voltage polarity. A red region does not automatically mean that a brain region is more active.

Similarly, we cannot directly conclude that state A means memory, state B means attention, or state C means decision-making.

Their exact cognitive functions require further investigation.

### Why did we choose five states when four had a better score?

This is one of the most interesting methodological findings in our project.

We initially evaluated cluster quality using a metric called the **silhouette score**.

It measures how well separated different clusters are.

| Number of states | Silhouette score |
|---|---:|
| K = 4 | **0.642** |
| K = 5 | 0.500 |

A higher score indicates better cluster separation.

Based on this metric alone, we would select four states.

However, we discovered a problem.

### Look at the three rows of scalp maps on the poster

| Experiment | States recovered |
|---|---|
| Initial 15 participants, K = 4 | A, B, C, D |
| Full dataset, K = 4 | A, B, C, E |
| Full dataset, K = 5 | A, B, C, D, E |

When we increased the number of participants, the identity of the fourth pattern changed.

Sometimes we recovered D, and sometimes we recovered E.

In the full combined dataset, D was absorbed into C.

This raised an important concern about whether four clusters could adequately preserve the distinct patterns.

### How did we investigate this?

![Subset stability analysis](figures/print/fig_subset_stability.png)

We repeatedly sampled different numbers of participants.

For each sample size, we created ten random subsets and repeated the clustering.

#### Left graph — What happens with K = 4?

Look at the horizontal axis, which represents the number of participants.

When we used 15 participants with combined Rest and Simon data,

- Six out of ten experiments recovered an E-like pattern.
- Four out of ten experiments recovered a D-like pattern.

As the sample increased, the combined solution consistently selected E.

However, when we analyzed Rest and Simon separately, the full-sample solutions favored D.

Therefore, the fourth map depended on which recordings we included.

#### Right graph — What happens with K = 5?

Here, the vertical axis represents spatial similarity to our full-dataset reference maps.

A value close to 1 means that the recovered pattern closely resembles the reference pattern.

We defined 0.90 as our recovery threshold.

Starting from 90 participants, both D and E exceeded this threshold in every combined subset we tested.

We also compared state E against a previously published microstate template from Zanesco and colleagues in 2020.

The spatial correlation was **0.868**, providing additional support for retaining E.

Therefore, although K = 4 had better cluster separation, we selected **K = 5 because it allowed us to reproducibly preserve both D and E**.

This doesn't establish that five is universally optimal. It was the most appropriate choice for our research objectives.

---

## 4. Finding 1 — State E across cognitive tasks

*Now that we have established our five brain states, let's move to our first major scientific finding.*

We wanted to answer two questions.

1. How does brain activity change when people perform cognitive tasks?
2. How does brain activity differ between Parkinson's patients and healthy controls?

![Microstate coverage across tasks](figures/print/fig_E_across_tasks.png)

Let me explain how to read these graphs.

The horizontal axis contains our five microstates.

The different shapes represent different tasks.

- ● Circle — Simon
- ■ Square — Oddball
- ▲ Triangle — Interval Timing

The vertical bars represent 95% confidence intervals, which communicate uncertainty around our estimates.

Filled markers indicate findings that remained statistically significant after correcting for multiple comparisons.

### Left graph — Task minus Rest

Here, we compare each participant with themselves.

For example, imagine someone has the following state E coverage.

| Condition | State E coverage |
|---|---:|
| Rest | 20% |
| Simon | 22% |

The difference is 22% − 20% = **+2 percentage points**.

On the graph, any value above zero means that participants spent more time in that state during the task.

Now, please focus on the purple markers on the far right, representing state E.

All three markers are above zero.

| Task | Average change in E coverage |
|---|---:|
| Simon | +1.80 pp |
| Oddball | +2.73 pp |
| Interval Timing | +1.73 pp |

All three results were statistically significant after correction.

This means that **participants spent more time in state E during every cognitive task compared with rest.**

This is interesting because these tasks involve different cognitive processes.

One possible interpretation is that E is associated with a general process shared across tasks, such as sustained attention or task engagement.

However, that remains a hypothesis.

### Right graph — Parkinson's patients versus controls

Now we ask a different question.

When Parkinson's patients and healthy controls perform the same task, do they spend different amounts of time in each microstate?

Again, focus on the purple markers.

This time, all three are below zero.

| Task | PD minus healthy controls, state E |
|---|---:|
| Simon | −4.03 pp |
| Oddball | −6.16 pp |
| Interval Timing | −3.73 pp |

After adjusting for age and sex, Parkinson's patients spent approximately four to six percentage points less time in state E.

We also observed higher state B coverage among Parkinson's patients during Simon and Oddball. Timing showed the same direction but narrowly missed statistical significance after correction.

### How can E increase during tasks but be lower in Parkinson's patients?

These two findings might initially sound contradictory.

Let me give you a hypothetical example.

| Group | Rest | Simon | Change |
|---|---:|---:|---:|
| Healthy controls | 20% | 22% | +2 pp |
| Parkinson's patients | 16% | 18% | +2 pp |

Both groups increase their E coverage during the task.

However, Parkinson's patients still have four percentage points less E coverage during Simon.

These two findings can coexist.

The left graph compares conditions within individuals, while the right graph compares groups performing the same task.

### What does this finding mean?

Our first major finding is that state E appears consistently associated with task engagement and differs between Parkinson's patients and controls.

This raises the possibility that Parkinson's disease is associated with altered organization of brain states involved in cognitive processing.

We then wanted to investigate this at a much shorter timescale.

---

## 5. Finding 2 — What happens when the brain experiences conflict?

*Let's move to the bottom-left section.*

In Section 4, we analyzed entire recordings, which lasted minutes.

Here, we're zooming into a fraction of a second.

Remember the Simon task?

A red square appearing on the right creates conflict because you need to press the left button.

We wanted to investigate what happens in the brain immediately after that conflicting information appears.

### What is the N2 window?

```text
Stimulus appears
       ↓
       0 ms       200 ms       350 ms           500 ms
       │────────────│============│────────────────│
                    └────────────┘
                      N2 window
```

The N2 window is an early period associated with conflict processing, approximately 200–350 milliseconds after the stimulus appears.

During this period, we measured how often participants occupied microstate C.

We then calculated the difference between conflicting and matching trials.

**ΔC = C occupancy during incongruent trials − C occupancy during congruent trials**

For example,

| Trial type | State C occupancy |
|---|---:|
| Congruent | 30% |
| Incongruent | 27% |
| Difference | −3 pp |

A negative value means the participant spent less time in C when experiencing conflict.

### What did we find?

![Conflict effect on state C](figures/print/fig_conflict_N2_by_group.png)

Each small dot represents one participant.

The larger circles represent group averages.

The blue dots are healthy controls, and the orange dots are Parkinson's patients.

| Group | Participants | Average change in C |
|---|---:|---:|
| Healthy controls | 47 | **−1.96 pp** |
| Parkinson's patients | 89 | **+0.44 pp** |

Healthy controls showed a clear reduction in state C during conflict.

Parkinson's patients showed no clear reduction.

After adjusting for age and sex, the difference between the groups was **2.46 percentage points**, with a corrected p-value of **0.004**.

This was our strongest conflict-related statistical finding.

### How reliable is this result?

We conducted three additional robustness checks.

| Check | Why we performed it | Result |
|---|---|---:|
| Remove state E | Could E be artificially changing C? | +2.43 pp |
| Exclude recordings with potential blink contamination | Could eye movements explain the result? | +2.47 pp |
| Adjust for background EEG characteristics | Could other electrical differences explain it? | +2.70 pp |

The finding remained statistically significant in all three checks shown on the poster.

### What does this mean biologically?

Our results suggest that Parkinson's patients exhibit a different early brain-state response when processing conflicting information.

Healthy controls temporarily reduce their occupancy of state C, while Parkinson's patients do not show the same clear reduction.

We cannot yet conclude exactly what state C represents or whether this difference causes behavioral difficulties.

However, we have identified a specific brain-state difference occurring within a precise period of cognitive processing.

---

## 6. Prediction — Can we use these findings to predict cognitive impairment?

*Now we arrive at the most important question of our study.*

So far, we've discovered that Parkinson's patients have

- Lower state E coverage across cognitive tasks.
- Higher state B coverage during certain tasks.
- A different state C response during conflict.

The natural next question is whether these differences can help us predict someone's cognitive status.

### How did we define our prediction problem?

We had 135 participants available for prediction.

| Cognitive screening outcome | Participants |
|---|---:|
| MoCA below 26 | 57 |
| MoCA of 26 or above | 78 |

We trained machine learning models to predict which category a participant belonged to.

### How do we evaluate prediction performance?

We used a metric called **AUC**, or Area Under the Receiver Operating Characteristic Curve.

| AUC | Interpretation |
|---|---|
| 0.50 | Chance-level discrimination |
| 0.70 | Moderate discrimination |
| 0.80 | Good discrimination |
| 1.00 | Perfect discrimination |

For example, an AUC of 0.723 means that when we randomly select one participant below the MoCA cutoff and one above it, the model ranks the participant below the cutoff as higher risk approximately 72.3% of the time.

AUC is different from classification accuracy.

### Our four prediction models

We added information progressively to determine whether each additional measurement improved prediction.

| Model | Information available | AUC |
|---|---|---:|
| M0 | Age, sex, PD diagnosis | **0.723** |
| M1 | M0 + behavioral performance | 0.719 |
| M2 | M1 + resting EEG microstates | 0.707 |
| M3 | M2 + task EEG microstates | 0.696 |

We evaluated these models using five-fold cross-validation repeated 20 times.

Essentially, we repeatedly trained the model on some participants and evaluated it on participants it had not seen during training.

We expected prediction performance to improve as we provided more information.

Surprisingly, it did not.

```text
M0   Age, sex, diagnosis    ██████████████████████  0.723
M1   + Behavior             █████████████████████▉  0.719
M2   + Rest EEG             █████████████████████▌  0.707
M3   + Task EEG             █████████████████████   0.696
```

The primary comparison was between M3 and M2.

Adding task EEG changed AUC by −0.011.

The 95% confidence interval ranged from −0.051 to +0.028.

Because this interval includes zero, we found no statistically reliable improvement. A small benefit remains possible.

### What if our machine learning model was too simple?

We investigated that possibility by testing several different approaches.

![Machine learning model comparison](figures/print/fig_model_comparison_v2.png)

| Approach | What it analyzes |
|---|---|
| Logistic regression | Manually extracted EEG features |
| Microstate models | Recurring spatial brain patterns |
| Spectral analysis | EEG frequency characteristics |
| EEGNet | A neural network learning from EEG signals |
| LaBraM | A pretrained EEG transformer |
| Cz delta | Low-frequency activity at a central electrode |

These approaches examine EEG from different perspectives.

Some use features designed by researchers, while others learn representations automatically from the signals.

Yet none demonstrated a reliable improvement in cognitive screening prediction over age, sex, and diagnosis.

### But did our EEG actually contain useful information?

To investigate this, we changed the prediction question.

Instead of predicting cognitive impairment, we asked the models to distinguish Parkinson's patients from healthy controls.

Look at the right-hand prediction graph on the poster.

In the matched model comparison, we obtained the following results using Simon EEG alone.

| Model | Parkinson's classification AUC |
|---|---:|
| Microstates | 0.741 |
| EEGNet | **0.806** |
| LaBraM | 0.749 |

These results indicate that the EEG contained information associated with Parkinson's diagnosis.

The difficulty was translating that information into additional predictive value for cognitive screening.

---

## 7. How can we find significant brain differences but fail to predict cognition?

This is arguably the most important lesson from our entire project.

Imagine two groups of people whose average heights differ significantly.

Even if we establish a reliable difference between their averages, individual heights may still overlap considerably.

The same principle applies to our EEG findings.

Furthermore, Parkinson's diagnosis and cognitive impairment are two different outcomes.

A person with Parkinson's can have relatively preserved cognitive function. A healthy control can also score below the MoCA cutoff.

Our EEG features may capture disease-related differences that provide limited additional information about individual cognitive status, particularly when the prediction model already knows the person's diagnosis.

Another possible explanation is that state E reflects a specific cognitive process, such as attention, whereas MoCA measures several abilities, including memory, language, orientation, and executive function.

This could explain why we observe meaningful group differences without improving global cognitive screening prediction.

---

## 8. Limitations and future work

Before concluding, I would like to acknowledge several limitations.

**First, our sample size was relatively small.** We had only 135 participants for prediction, including 57 below the cognitive screening cutoff. This is particularly challenging for deep learning.

**Second, medication may influence our results.** Parkinson's patients were taking levodopa, which could affect brain activity.

**Third, task order was partly unknown.** Fatigue and time spent in the experimental session could contribute to differences between resting and task recordings.

**Fourth, MoCA is a screening instrument.** It does not provide a definitive clinical diagnosis of cognitive impairment, and our study did not measure cognitive decline over time.

**Finally, several machine learning analyses were exploratory.** They require independent replication.

In future research, we would like to

- Combine larger EEG datasets.
- Predict continuous MoCA scores instead of using a binary cutoff.
- Investigate attention-specific cognitive assessments.
- Fine-tune pretrained EEG models.
- Validate our findings in independent populations.

---

## 9. Conclusion — What should you remember?

*Let me finish by returning to the title of our poster.*

Our study produced three main findings.

| Finding | Main interpretation |
|---|---|
| **State E** | Higher coverage during all three tasks, consistently lower in Parkinson's patients. |
| **State C** | Healthy controls showed early conflict-related suppression, while Parkinson's patients showed no clear suppression. |
| **Cognitive prediction** | Adding EEG features did not reliably improve prediction beyond basic demographic and diagnostic information. |

Our research demonstrates that EEG microstates can reveal differences in how the brain organizes its electrical activity during cognitive tasks in Parkinson's disease.

However, those differences did not translate into improved cognitive screening prediction in our cohort.

**That is the central message behind our poster's title, “Brain-state dynamics in Parkinson's disease track the disease, not cognition.”**

We found evidence that these EEG patterns carry information about Parkinson's disease, while their usefulness for predicting individual cognitive impairment remains unproven.

Thank you for listening. I'm happy to take any questions.
