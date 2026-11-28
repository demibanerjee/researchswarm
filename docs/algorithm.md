# Adaptive selection protocol

Let G(t) be the directed source graph visible before iteration t. One iteration consumes up to B acquisition requests, including failed requests and verification fetches. At each draw form E from currently known, policy-approved, due nodes with remaining budget. Exclude sources already reserved this iteration. Stop if E is empty.

Each new node starts with τ = 1. Track visit count nᵢ and last visited iteration. Set age aᵢ to the number of iterations since last visit, capped at 10 (use 10 for unseen nodes). Let rᵢ = (1 + successful verifications)/(2 + verification attempts). Define ηᵢ = (1 + aᵢ/10) rᵢ. These initial smoothing choices are experimental.

For diversity, use the four dimensions country, discipline, opportunity type and institution. Each visit contributes one unit per dimension, divided equally across its distinct labels (unknown gets the full unit for a missing dimension). Let c(d,l) sum this fractional visit mass for label l over the last 50 draws. Within each dimension average 1/(1+c(d,l)) over the candidate’s distinct labels, then average the four dimension scores to obtain Dᵢ. This reduces to the original single-label formula for single-label sources. Positive weights preserve access to every eligible node.

For each draw use a Bernoulli switch with exploration probability ε. A scout samples with weights Dᵢ/(1+nᵢ). A forager samples with weights wᵢ = τᵢ^α (ηᵢ Dᵢ)^β. Divide each weight by the sum over E for that branch. Store the selected node, branch, probability, visible candidate IDs, iteration and seed. Newly observed permitted edges become available in the following iteration. All agents read the same graph and cumulative reward history.

Let Uᵢ be the set of first-seen, verified, open, canonical opportunities credited to source i at the end of the iteration. Assign a cross-source duplicate once, to the earliest successful observation, breaking exact ties by stable source ID. Let vⱼ be verification confidence in [0,1], fⱼ = 2^(-age_in_days/30) for a known publication date, and fⱼ = 0.5 when unknown. Quarantine future publication dates. With request cost kᵢ including attributable verification requests, use

    Qᵢ = rᵢ Σ(j in Uᵢ) vⱼ fⱼ / max(1, kᵢ)
    τᵢ(t+1) = clip((1−ρ)τᵢ(t) + Qᵢ, τ_min, τ_max).

Apply evaporation once per completed iteration to every node, including unvisited nodes. Empty reward sets contribute zero. Store reward components to audit selection bias. Failed runs do not advance the iteration. Defaults ε=0.25, ρ=0.10, α=β=1, bounds [0.1,10] are hypotheses. The simulation configuration exposes these values, the age cap, the diversity window and the freshness half-life. The Phase 2 report includes one-factor sensitivity checks.
