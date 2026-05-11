# =============================================================================
# STABLE INEQUALITY SIMULATION
# =============================================================================
# A closed system where one person (the defector) overconumes resources
# beyond their fair share — but the system remains undisrupted, and others,
# while aware, do not protest because:
#
#   1. The system itself is not visibly broken
#   2. The personal cost to each individual is below their action threshold
#
# This models how stable inequality actually works in real closed systems:
# extraction happens, everyone knows, nothing changes.
#
# MECHANISMS USED:
#   A. Surplus absorption      — defector only takes from the system's buffer
#   B. Compensated extraction  — defector returns value in another form
#   C. Hidden extraction       — some consumption is obscured from others
#   D. Threshold tolerance     — disruption stays below each person's protest floor
#   E. Normalisation           — overconsumption becomes the new expected baseline
# =============================================================================


# =============================================================================
# CONSTANTS
# =============================================================================

TOTAL_RESOURCES      = 100   # finite resource pool
TOTAL_SOCIAL_SUPPORT = 80    # finite care/support pool
SURPLUS_BUFFER       = 20    # slack in the system — exists above minimum needs
                             # this is what the defector draws from primarily
DEFECTOR_OVERCONSUME = 15    # how much extra the defector takes beyond fair share
                             # designed to stay within SURPLUS_BUFFER

NORMALISATION_ROUNDS = 3     # how many rounds before overconsumption is "normal"


# =============================================================================
# THE PERSON CLASS
# =============================================================================

class Person:

    def __init__(self, name, need_level, action_threshold, is_defector=False):
        """
        Parameters:
            name             : identifier
            need_level       : genuine need, 1-10
            action_threshold : the minimum personal disruption required before
                               this person would actually do something about it.
                               Below this number, they notice but stay silent.
            is_defector      : True only for the overconsumer
        """

        self.name             = name
        self.need_level       = need_level
        self.action_threshold = action_threshold  # their personal protest floor
        self.is_defector      = is_defector

        # State variables — updated each simulation round
        self.resources         = 0
        self.social_support    = 0
        self.perceived_loss    = 0   # how much they THINK they've lost
        self.actual_loss       = 0   # how much they've ACTUALLY lost
        self.awareness         = 0.0 # 0.0 = oblivious, 1.0 = fully aware
        self.compensation_recv = 0   # value received back from defector's returns

        # Memory — tracks what they consider "normal"
        # starts at their fair share, drifts toward actual over time
        self.normalised_expectation = 0


    # -------------------------------------------------------------------------
    # STATE UPDATERS
    # -------------------------------------------------------------------------

    def receive_resources(self, amount):
        self.resources = amount

    def receive_support(self, amount):
        self.social_support = amount

    def receive_compensation(self, amount):
        """
        The defector returns some value back to the group —
        could be status, services, effort, entertainment.
        This offsets their perceived extraction.
        """
        self.compensation_recv = amount


    # -------------------------------------------------------------------------
    # AWARENESS CALCULATION
    # -------------------------------------------------------------------------

    def update_awareness(self, fair_share, hidden_fraction):
        """
        Awareness = how clearly this person can see the defector's overconsumption.

        Some extraction is hidden (obscured, reframed, or simply unmeasured).
        Awareness is partial — people rarely see the full picture.

        Parameters:
            fair_share      : what this person should have received
            hidden_fraction : 0.0-1.0, how much of the extraction is concealed
        """

        raw_loss = fair_share - self.resources

        # Only the visible portion registers as perceived loss
        self.perceived_loss = raw_loss * (1 - hidden_fraction)
        self.actual_loss    = raw_loss

        # Awareness scales with perceived loss relative to their need
        # A high-need person notices a shortfall more acutely
        if fair_share > 0:
            self.awareness = min(1.0, self.perceived_loss / fair_share)
        else:
            self.awareness = 0.0


    # -------------------------------------------------------------------------
    # NORMALISATION
    # -------------------------------------------------------------------------

    def normalise_expectation(self, rounds_elapsed):
        """
        Over time, people adjust what they consider 'normal'.
        If they keep receiving less, they stop expecting more.

        After enough rounds, their expectation drifts toward their actual,
        so the perceived loss shrinks — and with it, their awareness.

        rounds_elapsed: how many rounds the inequality has been in place
        """

        # Normalisation weight: 0.0 at round 0, approaches 1.0 over time
        # Uses a simple ratio capped at 1.0
        normalisation_weight = min(1.0, rounds_elapsed / NORMALISATION_ROUNDS)

        # Expectation shifts from what's fair toward what they're actually getting
        # At full normalisation, they expect exactly what they receive
        self.normalised_expectation = (
            (1 - normalisation_weight) * self.normalised_expectation +
            normalisation_weight       * self.resources
        )

        # Recalculate perceived loss against the normalised expectation
        # (not the original fair share)
        self.perceived_loss = max(0, self.normalised_expectation - self.resources)


    # -------------------------------------------------------------------------
    # WILL THEY PROTEST?
    # -------------------------------------------------------------------------

    def will_protest(self):
        """
        Determines whether this person crosses the line from awareness to action.

        Protest requires:
            1. Being aware enough to see the problem (awareness > 0.3)
            2. Perceived loss exceeding their personal action threshold
            3. Compensation not fully covering their loss

        If any of these conditions fail, they stay silent despite knowing.
        """

        if self.is_defector:
            return False, "N/A — is the defector"

        # Condition 1: Are they aware enough?
        if self.awareness < 0.3:
            return False, "Unaware — extraction is too hidden or too small to register"

        # Condition 2: Net perceived loss after compensation
        net_loss = self.perceived_loss - self.compensation_recv
        if net_loss <= 0:
            return False, "Aware but compensated — defector returns enough value"

        # Condition 3: Does the loss exceed their personal action threshold?
        if net_loss < self.action_threshold:
            return False, (
                f"Aware but below threshold — "
                f"loss ({net_loss:.1f}) < threshold ({self.action_threshold})"
            )

        # All conditions met — they would protest
        return True, f"Would protest — net loss ({net_loss:.1f}) exceeds threshold ({self.action_threshold})"


    # -------------------------------------------------------------------------
    # STRING REPRESENTATION
    # -------------------------------------------------------------------------

    def __repr__(self):
        will, reason = self.will_protest()
        return (
            f"{self.name:<8} | "
            f"Resources: {self.resources:>5.1f} | "
            f"Perceived Loss: {self.perceived_loss:>4.1f} | "
            f"Awareness: {self.awareness:.0%} | "
            f"Compensated: {self.compensation_recv:>4.1f} | "
            f"Protests: {'YES' if will else 'NO':<3} | "
            f"Reason: {reason}"
        )


# =============================================================================
# CREATING THE PERSONS
# =============================================================================
# action_threshold = the minimum felt disruption before they would act.
# Higher threshold = higher tolerance = harder to mobilise.
#
# This varies naturally across people based on:
#   - their personality (conflict-averse vs assertive)
#   - their dependency on the system (more dependent = higher threshold)
#   - their social position (less power = higher threshold)

persons = [
    #           name      need  threshold
    Person("Alice",    9,    12.0),   # high need, moderate threshold
    Person("Bob",      7,    15.0),   # moderate need, high tolerance
    Person("Carol",    5,    10.0),   # moderate need, lower tolerance
    Person("David",    3,    18.0),   # low need, very high tolerance
    Person("Eve",      2,    20.0),   # lowest need, highest tolerance
    Person("Frank",    8,    0,    is_defector=True),  # the defector
]

defector = next(p for p in persons if p.is_defector)
others   = [p for p in persons if not p.is_defector]


# =============================================================================
# PHASE 1: INITIALISE FAIR EXPECTATIONS
# =============================================================================
# Before any overconsumption, run one fair round so everyone has a baseline
# expectation of what they should receive.

def set_fair_expectations(persons, total_resources):
    """
    Runs one fair allocation round.
    Each person's normalised_expectation is set to their fair share.
    This becomes the reference point for all future perceived loss calculations.
    """
    total_need = sum(p.need_level for p in persons)
    for p in persons:
        fair = (p.need_level / total_need) * total_resources
        p.normalised_expectation = fair  # their mental model of "normal"
        p.receive_resources(fair)        # they actually receive it this round


print("=" * 90)
print("PHASE 1: Fair Baseline — Establishing Normal Expectations")
print("=" * 90)

set_fair_expectations(persons, TOTAL_RESOURCES)

for p in persons:
    print(f"  {p.name:<8}: Fair share = {p.resources:.1f}  →  This becomes their baseline expectation")


# =============================================================================
# PHASE 2: STABLE OVERCONSUMPTION
# =============================================================================
# Frank now overconumes — but the system is designed so that:
#
#   A. He draws primarily from the surplus buffer (not directly from others)
#   B. He gives some value back as compensation
#   C. Part of his extraction is hidden/obscured
#   D. Each person's loss stays below their action threshold
#   E. After multiple rounds, expectations normalise downward

def stable_overconsumption(
    defector, others, total_resources, surplus_buffer,
    overconsume_amount, rounds_elapsed,
    hidden_fraction=0.4,      # 40% of extraction is not visible to others
    compensation_rate=0.3     # defector returns 30% of extra taken as value
):
    """
    Runs one round of overconsumption that leaves the system stable.

    Key design:
        - The defector takes their fair share PLUS overconsume_amount
        - But overconsume_amount is drawn from the surplus buffer first
        - So others still receive close to their fair allocation
        - The remaining visible loss is partially hidden and partially compensated

    Parameters:
        hidden_fraction   : how much of the extraction others can't see (0.0-1.0)
        compensation_rate : fraction of overconsumption returned as value (0.0-1.0)
        rounds_elapsed    : used to model normalisation over time
    """

    total_need = sum(p.need_level for p in others)
    total_need_all = sum(p.need_level for p in [defector] + others)

    # --- Defector's fair share ---
    defector_fair = (defector.need_level / total_need_all) * total_resources

    # --- Defector's total consumption ---
    defector_total = defector_fair + overconsume_amount
    defector.receive_resources(defector_total)

    # --- How much of the overconsumption comes from surplus vs others ---
    # Surplus absorbs as much as possible first
    from_surplus  = min(overconsume_amount, surplus_buffer)
    from_others   = max(0, overconsume_amount - from_surplus)
    # "from_others" is what actually reduces what the rest receive

    # --- What remains for everyone else ---
    available_for_others = total_resources - defector_fair - from_others

    # --- Allocate to others proportionally by need ---
    for p in others:
        fair_share = (p.need_level / total_need) * total_resources
        actual     = (p.need_level / total_need) * available_for_others
        p.receive_resources(actual)

        # Update awareness — some of the loss is hidden
        p.update_awareness(fair_share=fair_share, hidden_fraction=hidden_fraction)

        # Normalise expectations over time (they stop expecting the full fair share)
        p.normalise_expectation(rounds_elapsed=rounds_elapsed)

    # --- Defector returns some value as compensation ---
    # This is distributed back to others proportionally
    total_compensation = overconsume_amount * compensation_rate
    for p in others:
        share = (p.need_level / total_need)
        p.receive_compensation(total_compensation * share)

    return from_surplus, from_others


# --- Run multiple rounds to show normalisation building ---

print("\n" + "=" * 90)
print("PHASE 2: Stable Overconsumption (3 rounds)")
print("=" * 90)

for round_num in range(1, 4):

    from_surplus, from_others = stable_overconsumption(
        defector         = defector,
        others           = others,
        total_resources  = TOTAL_RESOURCES,
        surplus_buffer   = SURPLUS_BUFFER,
        overconsume_amount = DEFECTOR_OVERCONSUME,
        rounds_elapsed   = round_num,
        hidden_fraction  = 0.4,
        compensation_rate = 0.3
    )

    print(f"\n  Round {round_num}:")
    print(f"    Frank takes {DEFECTOR_OVERCONSUME} extra → "
          f"{from_surplus:.1f} from surplus buffer, {from_others:.1f} from others")
    print(f"    {'Name':<8}  {'Resources':>10}  {'Perceived Loss':>14}  "
          f"{'Awareness':>9}  {'Compensation':>12}  {'Normalised Expect.':>18}")
    print(f"    {'-'*80}")
    for p in others:
        print(f"    {p.name:<8}  {p.resources:>10.1f}  {p.perceived_loss:>14.1f}  "
              f"{p.awareness:>9.0%}  {p.compensation_recv:>12.1f}  "
              f"{p.normalised_expectation:>18.1f}")


# =============================================================================
# PHASE 3: AWARENESS & PROTEST ANALYSIS
# =============================================================================
# After the rounds, assess each person:
#   - Do they know what's happening?
#   - Does their felt disruption exceed their personal action threshold?
#   - Will they act, or stay silent?

print("\n" + "=" * 90)
print("PHASE 3: Awareness & Protest Decision (after normalisation)")
print("=" * 90)

for p in persons:
    print(f"  {p}")


# =============================================================================
# PHASE 4: SYSTEM HEALTH CHECK
# =============================================================================
# Despite the overconsumption, verify the system's key metrics remain stable.
# "Stable" means no one's resources fall below their survival minimum,
# and total distribution still roughly matches total production.

print("\n" + "=" * 90)
print("PHASE 4: System Health — Is It Actually Undisrupted?")
print("=" * 90)

total_distributed = sum(p.resources for p in persons)
system_deficit    = TOTAL_RESOURCES - total_distributed

print(f"\n  Total resources distributed : {total_distributed:.1f}")
print(f"  Nominal pool                : {TOTAL_RESOURCES}")
print(f"  Surplus buffer used         : {SURPLUS_BUFFER}")
print(f"  Effective pool              : {TOTAL_RESOURCES + SURPLUS_BUFFER}")
print(f"  Remaining buffer            : {TOTAL_RESOURCES + SURPLUS_BUFFER - total_distributed:.1f}")

print(f"\n  {'Name':<8}  {'Received':>9}  {'Fair Share':>10}  {'Shortfall':>9}  {'Status'}")
print(f"  {'-'*65}")

total_need_all = sum(p.need_level for p in persons)
for p in persons:
    fair = (p.need_level / total_need_all) * TOTAL_RESOURCES
    shortfall = fair - p.resources
    status = "OK" if shortfall < 5 else "STRAINED" if shortfall < 10 else "DISRUPTED"
    print(f"  {p.name:<8}  {p.resources:>9.1f}  {fair:>10.1f}  {shortfall:>9.1f}  {status}")

print("\n  System verdict: ", end="")
all_ok = all(
    ((p.need_level / total_need_all) * TOTAL_RESOURCES) - p.resources < 10
    for p in others
)
print("STABLE — overconsumption absorbed without systemic disruption" if all_ok
      else "UNSTABLE — shortfalls exceed tolerance in some members")


# =============================================================================
# SUMMARY: WHY NO ONE PROTESTS
# =============================================================================

print("\n" + "=" * 90)
print("SUMMARY: Why Each Person Stays Silent")
print("=" * 90)

for p in others:
    will, reason = p.will_protest()
    print(f"  {p.name:<8} | Aware: {p.awareness:.0%} | {reason}")

print(f"\n  {defector.name:<8} | Role: Defector — benefits from the silence")
print("\nSimulation complete.")
