# logic_engine.py
# IT3012 - Intelligent Agents | Practical 04
# Declarative Knowledge Base + Forward Chaining Inference Engine


class KnowledgeBase:
    """
    A propositional Knowledge Base that stores:
      - facts : set of unique propositional strings currently believed TRUE
      - rules : list of Horn clauses represented as (premises[], conclusion)
    """

    def __init__(self):
        # Set ensures idempotency: telling the same fact twice is a no-op
        self.facts = set()
        # List preserves insertion order, which makes inference deterministic
        self.rules = []

    # ---------- Knowledge Acquisition (TELL) ----------

    def tell_fact(self, fact_string):
        """Assert a ground propositional fact into the KB."""
        self.facts.add(fact_string)

    def tell_rule(self, premise_list, conclusion_string):
        """
        Assert a Horn clause: (p1 ∧ p2 ∧ ... ∧ pn) → conclusion
        Stored internally as a tuple so it is hashable / immutable.
        """
        self.rules.append((list(premise_list), conclusion_string))

    def clear_facts(self):
        """Wipe dynamic percepts between decisions without losing rules."""
        self.facts.clear()

    # ---------- Inference (ASK via Forward Chaining) ----------

    def forward_chain(self):
        """
        Data-Driven Forward Chaining.
        Repeatedly applies Modus Ponens on every rule until a fixpoint is
        reached (a full sweep over all rules yields no new deductions).
        """
        new_facts_added = True

        while new_facts_added:
            new_facts_added = False

            for premises, conclusion in self.rules:
                # Skip if conclusion is already known (avoid redundant work)
                if conclusion in self.facts:
                    continue

                # Modus Ponens: if every premise P_i is in facts, infer Q
                if all(p in self.facts for p in premises):
                    self.facts.add(conclusion)
                    new_facts_added = True