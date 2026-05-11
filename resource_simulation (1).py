# =============================================================================
# RESOURCE ALLOCATION & PROTEST SIMULATION
# =============================================================================
# This programme models a closed system with finite resources and persons.
# Each person has a need level. Normally, resources are distributed by need,
# and those who receive less get more social support (care/love) to compensate.
#
# One person (the defector) breaks the norm and grabs more than their share.
# This disrupts the system, and everyone else responds with some form of protest.
# The programme predicts WHAT TYPE of protest each person is likely to show.
# =============================================================================

import random  # not used in core logic but available for future extensions


# =============================================================================
# CONSTANTS — the finite limits of the system
# =============================================================================

TOTAL_RESOURCES     = 100   # the total pool of resources available (finite)
TOTAL_SOCIAL_SUPPORT = 80   # the total pool of care/love available (also finite)
DEFECTOR_GRAB       = 35    # how much the defector takes (well above their fair share)


# =============================================================================
# THE PERSON CLASS
# =============================================================================
# A class is a blueprint. Each Person object created from this blueprint
# represents one individual in the system with their own attributes.

class Person:

    def __init__(self, name, need_level, is_defector=False):
        """
        Called automatically when a new Person is created.
        Sets up the starting state for that individual.

        Parameters:
            name        : the person's identifier
            need_level  : integer 1-10, how much this person genuinely needs
            is_defector : True only for the one who breaks the norm
        """

        self.name         = name
        self.need_level   = need_level
        self.is_defector  = is_defector

        # These start at 0 and get filled in during each simulation phase
        self.resources      = 0   # how much resource they actually received
        self.social_support = 0   # how much care/love they received
        self.frustration    = 0   # emotional state — rises when they're shortchanged


    # -------------------------------------------------------------------------
    # SETTERS — methods that update the person's state
    # -------------------------------------------------------------------------

    def receive_resources(self, amount):
        """Assigns this person their resource allocation for this phase."""
        self.resources = amount

    def receive_support(self, amount):
        """Assigns this person their social support for this phase."""
        self.social_support = amount


    # -------------------------------------------------------------------------
    # FRUSTRATION CALCULATION
    # -------------------------------------------------------------------------

    def calculate_frustration(self, expected_resources):
        """
        Frustration = how angry/distressed a person becomes.

        It rises with the GAP between what they expected and what they got
        (the shortfall), but is partially offset by social support.

        Formula:
            frustration = (shortfall × 1.5) - (social_support × 0.5)

        Why these weights?
            - Shortfall hurts more than support helps (1.5 vs 0.5)
              because losing something you need feels worse than being comforted
            - max(0, ...) ensures frustration never goes negative
        """

        shortfall = expected_resources - self.resources
        self.frustration = max(0, shortfall * 1.5 - self.social_support * 0.5)


    # -------------------------------------------------------------------------
    # PROTEST PREDICTION
    # -------------------------------------------------------------------------

    def protest_type(self):
        """
        Uses frustration, social support, and resources to predict
        which type of protest this person is likely to show.

        Think of it as a decision tree:
            High frustration + strong social bonds  → Collective Organising
            High frustration + weak social bonds    → Vocal / Expressive
            Medium frustration + low resources      → Withdrawal
            Medium frustration + okay resources     → Passive Resistance
            Low frustration                         → Resignation
        """

        # The defector has no grievance — they got what they wanted
        if self.is_defector:
            return "None (defector)"

        # Shorthand variables for readability
        f = self.frustration
        s = self.social_support
        r = self.resources

        # --- Decision tree ---

        if f > 20 and s > 10:
            # Very angry AND still connected to others → group action
            return "Collective Organising"

        elif f > 20 and s <= 10:
            # Very angry AND socially isolated → loud individual outburst
            return "Vocal / Expressive Protest"

        elif 10 < f <= 20 and r < 5:
            # Moderately frustrated AND resource-starved → shut down, disengage
            return "Withdrawal / Isolation"

        elif 10 < f <= 20 and r >= 5:
            # Moderately frustrated but surviving → subtle non-cooperation
            return "Passive Resistance"

        elif f <= 10:
            # Low frustration, possibly due to high support offsetting loss
            return "Resignation / Acceptance"

        else:
            return "Undecided"


    # -------------------------------------------------------------------------
    # STRING REPRESENTATION
    # -------------------------------------------------------------------------

    def __repr__(self):
        """
        Defines how a Person prints when you do print(person).
        Returns a formatted summary line of all their current stats.
        """
        return (
            f"{self.name:<8} | "
            f"Need: {self.need_level}  | "
            f"Resources: {self.resources:>5.1f} | "
            f"Support: {self.social_support:>5.1f} | "
            f"Frustration: {self.frustration:>5.1f} | "
            f"Protest: {self.protest_type()}"
        )


# =============================================================================
# CREATING THE PERSONS
# =============================================================================
# This is the population of the finite system.
# need_level reflects genuine need (higher = needs more to function well).
# Frank is the defector — he will break the allocation norm.

persons = [
    Person("Alice",  need_level=9),
    Person("Bob",    need_level=7),
    Person("Carol",  need_level=5),
    Person("David",  need_level=3),
    Person("Eve",    need_level=2),
    Person("Frank",  need_level=8, is_defector=True),  # <-- the defector
]

# Separate the defector from the rest for easier handling later
defector = next(p for p in persons if p.is_defector)
others   = [p for p in persons if not p.is_defector]


# =============================================================================
# PHASE 1: NORMAL ALLOCATION
# =============================================================================
# This is how the system is SUPPOSED to work before disruption.
#
# Resources: distributed proportionally by need level
#            (higher need → more resources)
#
# Social support: distributed inversely to resources
#            (lower resources → more care, to compensate)

def allocate_normally(persons, total_resources, total_support):
    """
    Runs the healthy, undisrupted allocation round.
    Everyone gets a fair share based on their need.
    """

    # Sum all need levels — this is the denominator for proportional splitting
    # e.g. if needs are [9,7,5,3,2,8], total_need = 34
    total_need = sum(p.need_level for p in persons)

    # --- Allocate resources proportionally ---
    # Each person's share = (their need / total need) × total resources
    # Person with need 9 out of 34 gets: (9/34) × 100 = 26.5 units
    for p in persons:
        p.receive_resources((p.need_level / total_need) * total_resources)

    # --- Allocate social support inversely ---
    # Those with fewer resources get more care
    # support_share = 1 - (own resources / max resources in group)
    # The person with the most resources gets share ≈ 0 (least support)
    # The person with the fewest gets share ≈ 1 (most support)
    max_res = max(p.resources for p in persons)
    for p in persons:
        support_share = (1 - p.resources / max_res)
        p.receive_support(support_share * total_support)


# --- Run Phase 1 and display results ---

print("=" * 70)
print("PHASE 1: Normal System — Fair Allocation")
print("=" * 70)

allocate_normally(persons, TOTAL_RESOURCES, TOTAL_SOCIAL_SUPPORT)

for p in persons:
    print(f"  {p.name:<8}: Resources = {p.resources:.1f},  Support = {p.social_support:.1f}")


# =============================================================================
# PHASE 2: DISRUPTION — THE DEFECTOR ACTS
# =============================================================================
# Frank ignores the norm and grabs DEFECTOR_GRAB units (35) instead of
# his fair share (~23.5). This leaves less for everyone else.
#
# Consequences:
#   - Others get less resources than they were supposed to
#   - The social support network is weakened (trust is damaged)
#   - Frustration builds in everyone who was shortchanged

def disrupt_system(defector, others, total_resources, defector_grab):
    """
    Simulates the defector's over-consumption and its ripple effects.
    """

    # The defector takes their self-assigned amount
    defector.receive_resources(defector_grab)

    # What remains after the defector's grab
    remaining_resources = total_resources - defector_grab

    # --- Redistribute the leftovers among the others ---
    # Each person SHOULD have got a fair share of the full 100
    # Instead they split only what's left after Frank's grab
    total_need_others = sum(p.need_level for p in others)

    for p in others:
        # What they SHOULD have received in a fair system
        fair_share = (p.need_level / total_need_others) * total_resources

        # What they ACTUALLY receive after disruption
        actual = (p.need_level / total_need_others) * remaining_resources
        p.receive_resources(actual)

        # Frustration is calculated from the GAP between fair and actual
        p.calculate_frustration(expected_resources=fair_share)

    # --- Social support also shrinks ---
    # Defection damages trust and emotional bandwidth in the group.
    # Only 60% of the normal support pool is now available.
    remaining_support = TOTAL_SOCIAL_SUPPORT * 0.6

    # Support is still distributed inversely to resources (same logic as before)
    max_res = max(p.resources for p in others)
    for p in others:
        support_share = (1 - p.resources / max_res)
        p.receive_support(support_share * remaining_support)

    # The defector receives no social support — the group withdraws care from them
    defector.receive_support(0)


# --- Run Phase 2 and display disruption results ---

print("\n" + "=" * 70)
print(f"PHASE 2: Disruption — {defector.name} grabs {DEFECTOR_GRAB} units (norm broken)")
print("=" * 70)

disrupt_system(defector, others, TOTAL_RESOURCES, DEFECTOR_GRAB)

for p in persons:
    print(f"  {p.name:<8}: Resources = {p.resources:.1f},  "
          f"Support = {p.social_support:.1f},  "
          f"Frustration = {p.frustration:.1f}")


# =============================================================================
# PHASE 3: PROTEST PREDICTIONS
# =============================================================================
# Now we read each person's frustration, support, and resource levels
# and predict what kind of protest behaviour they are likely to show.
# The protest_type() method on each Person handles this logic.

print("\n" + "=" * 70)
print("PHASE 3: Protest Predictions")
print("=" * 70)

for p in persons:
    print(f"  {p}")


# =============================================================================
# SUMMARY — count how many of each protest type emerged
# =============================================================================

print("\n" + "=" * 70)
print("SUMMARY: Protest Type Distribution")
print("=" * 70)

# Build a dictionary counting occurrences of each protest type
# Keys = protest type strings, Values = count of persons with that type
protest_counts = {}

for p in persons:
    ptype = p.protest_type()

    # If this protest type hasn't been seen yet, initialise its count to 0
    if ptype not in protest_counts:
        protest_counts[ptype] = 0

    # Increment the count for this protest type
    protest_counts[ptype] += 1

# Print the tally
for protest_type, count in protest_counts.items():
    print(f"  {protest_type:<30}: {count} person(s)")

print("\nSimulation complete.")
