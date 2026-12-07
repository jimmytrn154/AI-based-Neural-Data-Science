Parkinson's disease is mainly known as a movement disorder, but many patients also develop cognitive problems, and we lack cheap ways to track them. EEG is cheap and widely available. So we asked: do differences in brain dynamics between rest and task tell us anything about cognition in Parkinson's, beyond what simpler measures already tell us?

We used a public dataset from the University of Iowa: 100 people with Parkinson's and 49 healthy older adults, with EEG recorded at rest and during three cognitive tasks.

We analysed the EEG as microstates: the brain's electrical activity switches among a few recurring scalp patterns, each lasting about a tenth of a second. We found five, A to E.

Three findings. First, state E becomes more frequent whenever people do a task, compared with rest. This held in all three tasks. Second, people with Parkinson's use state E less than controls, at rest and in every task. They also spend more time in state B. Third, when a task creates conflict, healthy people briefly suppress state C about 200–350 ms after the stimulus. People with Parkinson's don't. This was our most robust result in permutation testing.

Then the key question: do these patterns predict cognitive impairment? We tested whether rest–task differences improve prediction of an impaired cognitive screening score beyond age, sex, diagnosis, task performance and resting EEG. They didn't. A deep learning model, EEGNet, trained on the raw EEG, couldn't either. As a check, EEGNet could tell Parkinson's patients from controls, so the pipeline works.

So our conclusion: microstates capture real differences in how the Parkinsonian brain engages with tasks, but in this cohort they track the disease, not cognitive status.

Limitations: the task order isn't recorded, so rest–task differences may partly reflect time in the session. Patients were on medication. And 135 people is small for prediction.

Next, we'd test pretrained EEG foundation models and larger cohorts.

New
"Neither our microstates, spectral features, a deep network, nor a pretrained EEG model predicted cognitive impairment better than age, sex and diagnosis. But all of them could tell Parkinson's patients from controls. So in this cohort, these EEG measures track the disease more than cognition."

Across four EEG representations (microstate features, spectral parameters, a CNN trained from scratch, and a pretrained transformer), none predicted MoCA < 26 better than demographics and diagnosis (M0, AUC 0.71); the pretrained model showed at most a weak signal (AUC 0.61). Microstates, EEGNet and LaBraM all detected PD. A previously published method tuned on this cohort reported higher accuracy (Anjum et al., 2024), so cognitive information may require more specialized or tuned features.