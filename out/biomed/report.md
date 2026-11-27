# Hypothesis Engine — Report

**Corpus:** `biomed` · **Documents analyzed:** 73

_Method: BM25 retrieval over the corpus, relational claim extraction (subject→verb→object with polarity), co-occurrence analysis, then hypothesis synthesis and evidence-weighted scoring._

**Hypothesis mix:** causal=11, contested=3

## Ranked hypotheses

### H001 · [contested] The effect of "dysbiosis" on "microbial" is contested
- **Confidence:** 0.516 · **Novelty:** 0.833 · **Research value:** 0.683
- **Support:** 2 docs · 2 directional claims (raise=1, lower=1, assoc=1)
- **Rationale:** 1 raising vs 1 lowering statement(s) across 2 source(s).
- **Evidence:**
  - [pm_41010510] (-) "Individuals with ASD commonly exhibit gut dysbiosis characterized by reduced microbial diversity (notably lower Bifidobacterium and Firmicutes) and overpresentation of potentially pathogenic taxa (e.g., Clostridia, Desulfovibrio, Enterobacteriaceae)."
  - [pm_41010510] (0) "Dysbiosis is associated with increased intestinal permeability ("leaky gut") and newly activated and altered microbial metabolite profiles, such as short-chain fatty acids (SCFAs) and lipopolysaccharides (LPSs)."
  - [pm_41010510] (+) "Dysbiosis is associated with increased intestinal permeability ("leaky gut") and newly activated and altered microbial metabolite profiles, such as short-chain fatty acids (SCFAs) and lipopolysaccharides (LPSs)."
- **Falsification test:** Design a head-to-head experiment holding context constant; the contested relation resolves to whichever direction replicates.

### H002 · [contested] The effect of "amyloid-beta" on "memory" is contested
- **Confidence:** 0.422 · **Novelty:** 1.0 · **Research value:** 0.681
- **Support:** 1 docs · 2 directional claims (raise=1, lower=1, assoc=0)
- **Rationale:** 1 raising vs 1 lowering statement(s) across 1 source(s).
- **Evidence:**
  - [pm_16541076] (-) "A specific amyloid-beta protein assembly in the brain impairs memory."
  - [pm_16541076] (+) "We found that memory deficits in middle-aged Tg2576 mice are caused by the extracellular accumulation of a 56-kDa soluble amyloid-beta assembly, which we term Abeta 56 (Abeta star 56)."
- **Falsification test:** Design a head-to-head experiment holding context constant; the contested relation resolves to whichever direction replicates.

### H003 · [contested] The effect of "nervous system" on "neurodegenerative diseases" is contested
- **Confidence:** 0.727 · **Novelty:** 0.167 · **Research value:** 0.55
- **Support:** 6 docs · 2 directional claims (raise=1, lower=1, assoc=0)
- **Rationale:** 1 raising vs 1 lowering statement(s) across 6 source(s).
- **Evidence:**
  - [pm_37269968] (+) "Misfolded proteins in the central nervous system can induce oxidative damage, which can contribute to neurodegenerative diseases in the mitochondria."
  - [pm_37269968] (-) "Misfolded proteins in the central nervous system can induce oxidative damage, which can contribute to neurodegenerative diseases in the mitochondria."
- **Falsification test:** Design a head-to-head experiment holding context constant; the contested relation resolves to whichever direction replicates.

### H004 · [causal] "abeta" suppresses "memory"
- **Confidence:** 0.222 · **Novelty:** 1.0 · **Research value:** 0.549
- **Support:** 1 docs · 2 directional claims (raise=0, lower=2, assoc=0)
- **Rationale:** 2 directional statement(s) across 1 source(s); net polarity -.
- **Evidence:**
  - [pm_16541076] (-) "Abeta 56 purified from the brains of impaired Tg2576 mice disrupts memory when administered to young rats."
  - [pm_16541076] (-) "We propose that Abeta 56 impairs memory independently of plaques or neuronal loss, and may contribute to cognitive deficits associated with Alzheimer's disease."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H005 · [causal] "autophagy" suppresses "hippocampal"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.523
- **Support:** 1 docs · 1 directional claims (raise=0, lower=1, assoc=0)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity -.
- **Evidence:**
  - [pm_39097923] (-) "In hippocampal neuronal AD model, HKL increased neuronal activity, attenuated neuronal apoptosis and Aβ aggregation, activated SIRT3 and mitochondrial autophagy, reduced mitochondrial and neuronal ROS, and elevated mitochondrial membrane potential."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H006 · [causal] "autophagy" suppresses "neuronal damage"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.519
- **Support:** 1 docs · 1 directional claims (raise=0, lower=1, assoc=0)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity -.
- **Evidence:**
  - [pm_39097923] (-) "HKL activates SIRT3-mediated mitochondrial autophagy to mitigate hippocampal neuronal damage in AD."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H007 · [causal] "complement system" promotes "synapses"
- **Confidence:** 0.266 · **Novelty:** 0.833 · **Research value:** 0.516
- **Support:** 2 docs · 1 directional claims (raise=1, lower=0, assoc=0)
- **Rationale:** 1 directional statement(s) across 2 source(s); net polarity +.
- **Evidence:**
  - [pm_40713246] (+) "In AD, dysregulation of the complement system contributes to excessive microglial phagocytosis of synapses, with such synaptic loss representing the major correlate to cognitive decline in the course of the disease."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H008 · [causal] "mutations" promotes "tauopathy"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.515
- **Support:** 1 docs · 1 directional claims (raise=1, lower=0, assoc=0)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity +.
- **Evidence:**
  - [pm_30742061] (+) "However, large gaps in our knowledge remain regarding how various FTDP-17-linked tau mutations promote tau aggregation and neurodegeneration, and, more generally, how the tauopathy is linked to neurodegeneration."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H009 · [causal] "mitochondria" suppresses "mutations"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.515
- **Support:** 1 docs · 1 directional claims (raise=0, lower=1, assoc=0)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity -.
- **Evidence:**
  - [tau_35063084] (-) "We showed that FTD mutations impair bioenergetics and markedly diminished Tau's interaction with mitochondria proteins, which were downregulated in AD brains of multiple cohorts and correlated with disease severity."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H010 · [causal] "gene" promotes "lipid"
- **Confidence:** 0.266 · **Novelty:** 0.833 · **Research value:** 0.512
- **Support:** 2 docs · 1 directional claims (raise=1, lower=0, assoc=0)
- **Rationale:** 1 directional statement(s) across 2 source(s); net polarity +.
- **Evidence:**
  - [pm_41224653] (+) "We review emerging APOE-related therapeutic strategies designed to address these mechanisms directly, including structure correctors to restore normal protein folding, agents that enhance lipidation and receptor-mediated lipid transport, approaches that modulate downstream inflammatory responses, an"
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H011 · [causal] "gene" promotes "tauopathy"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.511
- **Support:** 1 docs · 1 directional claims (raise=1, lower=0, assoc=1)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity +.
- **Evidence:**
  - [pm_30742061] (0) "Mutations in the MAPT gene that encodes tau can cause frontotemporal dementia with parkinsonism linked to chromosome 17 (FTDP-17), providing the clearest evidence that tauopathy plays a causal role in neurodegeneration."
  - [pm_30742061] (+) "The hypothesized mechanisms by which mutations in the MAPT gene promote tauopathy are quite varied and may not provide definitive insights into how tauopathy arises in the absence of mutation."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H012 · [causal] "cognitive impairment" promotes "fibrils"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.511
- **Support:** 1 docs · 1 directional claims (raise=1, lower=0, assoc=0)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity +.
- **Evidence:**
  - [pm_35552614] (+) "Injection of the tau-modified α-synuclein fibrils into the striatum of mice induces more severe α-synuclein pathology, motor dysfunction and cognitive impairment when compared with the mice injected with pure α-synuclein fibrils."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H013 · [causal] "innate immune" suppresses "lipid"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.511
- **Support:** 1 docs · 1 directional claims (raise=0, lower=1, assoc=0)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity -.
- **Evidence:**
  - [pm_37805344] (-) "A growing collection of studies in iPSC models, knock-in mice, and human postmortem brain tissue have demonstrated that APOE4 expression in astrocytes and microglia is associated with the accumulation of cytoplasmic lipid droplets, defects in endolysosomal trafficking, impaired mitochondrial metabol"
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.

### H014 · [causal] "lipid" promotes "vascular"
- **Confidence:** 0.172 · **Novelty:** 1.0 · **Research value:** 0.511
- **Support:** 1 docs · 1 directional claims (raise=1, lower=0, assoc=0)
- **Rationale:** 1 directional statement(s) across 1 source(s); net polarity +.
- **Evidence:**
  - [pm_41224653] (+) "These changes disrupt lipid homeostasis, increase risk of chronic unresolved neuroinflammation and vascular inflammation, and cause breakdown of the blood-brain barrier (BBB), thus increasing neuronal vulnerability to disease pathology and elevating risk for Alzheimer's disease (AD)."
- **Falsification test:** Perturb the subject (knock-down / over-express / dose) and measure the object in a controlled assay; the claim fails if the effect is absent.
