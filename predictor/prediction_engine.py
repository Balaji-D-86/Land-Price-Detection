"""
prediction_engine.py
====================
Land Price Prediction Engine for Land Price Detection System.

This module contains TWO prediction approaches:

  1. Rule-Based Algorithm (always available, no external packages)
     Uses weighted factors and reference data from the database.

  2. Machine Learning – Linear Regression (optional, requires scikit-learn)
     Trains a model on LandData records and predicts using it.

For a student project the rule-based engine is reliable and easy
to understand.  The ML path is a bonus feature.

HOW THE RULE-BASED ENGINE WORKS:
─────────────────────────────────
  base_price_per_sqyard  = average price/sq-yard from matching records in DB
  facility_bonus         = +₹ for each nearby facility
  road_bonus             = +₹ if road access exists
  distance_penalty       = -₹ per km from city centre
  type_multiplier        = ×factor based on land type

  predicted_price = land_size × (base_price + bonuses - penalties) × type_multiplier
"""

from django.db.models import Avg, Q


# ── Type multipliers ──────────────────────────────────────────────────────
# Commercial land is typically more expensive than residential.
TYPE_MULTIPLIERS = {
    'residential':  1.00,
    'commercial':   1.65,
    'agricultural': 0.45,
    'industrial':   1.35,
}

# ── Facility bonuses (₹ per sq yard added for each nearby facility) ───────
FACILITY_BONUS_PER_SQYARD = {
    'near_school':    200,
    'near_hospital':  250,
    'near_market':    300,
    'near_highway':   180,
}

# ── Other bonuses / penalties ─────────────────────────────────────────────
ROAD_ACCESS_BONUS_PER_SQYARD = 350     # ₹ per sq yard bonus for road access
DISTANCE_PENALTY_PER_KM      = 150     # ₹ per sq yard penalty per km from city

# ── Fallback price per sq yard when NO matching records are found ─────────
DEFAULT_FALLBACK_PRICES = {
    'residential':  4000,
    'commercial':   7000,
    'agricultural': 800,
    'industrial':   5500,
}


def predict_land_price(location, land_size, land_type, road_access,
                       near_school, near_hospital, near_market, near_highway,
                       distance_from_city):
    """
    Main prediction function.

    Parameters
    ----------
    location          : str   – area name
    land_size         : float – size in square yards
    land_type         : str   – 'residential' | 'commercial' | 'agricultural' | 'industrial'
    road_access       : bool
    near_school       : bool
    near_hospital     : bool
    near_market       : bool
    near_highway      : bool
    distance_from_city: float – km from city centre

    Returns
    -------
    dict with keys:
        predicted_price   (float) – estimated total price in ₹
        price_per_sqyard  (float) – estimated price per sq yard
        confidence_level  (str)   – 'Low' | 'Medium' | 'High'
        base_price_used   (float) – base ₹/sq-yard pulled from DB
        breakdown         (dict)  – itemised breakdown for display
        similar_avg_price (float) – avg price of similar records in DB
        data_points_used  (int)   – how many DB records matched
    """
    # ── Import here to avoid circular imports ─────────────────────────────
    from .models import LandData

    # ── Step 1: Find matching reference records from DB ───────────────────
    # First try exact location match, then any record of same type
    qs_location = LandData.objects.filter(
        location__icontains=location,
        land_type=land_type
    )
    qs_type = LandData.objects.filter(land_type=land_type)

    if qs_location.exists():
        ref_qs           = qs_location
        confidence_level = 'High'
    elif qs_type.exists():
        ref_qs           = qs_type
        confidence_level = 'Medium'
    else:
        ref_qs           = LandData.objects.all()
        confidence_level = 'Low'

    data_points_used = ref_qs.count()

    # ── Step 2: Get base price per sq yard ───────────────────────────────
    avg_result = ref_qs.aggregate(avg_ppsqy=Avg('price_per_sqyard'))
    base_price = avg_result['avg_ppsqy'] or DEFAULT_FALLBACK_PRICES.get(land_type, 4000)

    # ── Step 3: Calculate facility bonuses ───────────────────────────────
    facility_bonus = 0
    facilities_applied = []

    if near_school:
        facility_bonus += FACILITY_BONUS_PER_SQYARD['near_school']
        facilities_applied.append(f"Near School (+₹{FACILITY_BONUS_PER_SQYARD['near_school']}/sqyd)")
    if near_hospital:
        facility_bonus += FACILITY_BONUS_PER_SQYARD['near_hospital']
        facilities_applied.append(f"Near Hospital (+₹{FACILITY_BONUS_PER_SQYARD['near_hospital']}/sqyd)")
    if near_market:
        facility_bonus += FACILITY_BONUS_PER_SQYARD['near_market']
        facilities_applied.append(f"Near Market (+₹{FACILITY_BONUS_PER_SQYARD['near_market']}/sqyd)")
    if near_highway:
        facility_bonus += FACILITY_BONUS_PER_SQYARD['near_highway']
        facilities_applied.append(f"Near Highway (+₹{FACILITY_BONUS_PER_SQYARD['near_highway']}/sqyd)")

    # ── Step 4: Road access bonus ─────────────────────────────────────────
    road_bonus = ROAD_ACCESS_BONUS_PER_SQYARD if road_access else 0

    # ── Step 5: Distance penalty ──────────────────────────────────────────
    # Penalty grows linearly with distance from city
    distance_penalty = distance_from_city * DISTANCE_PENALTY_PER_KM

    # ── Step 6: Type multiplier ───────────────────────────────────────────
    type_multiplier = TYPE_MULTIPLIERS.get(land_type, 1.0)

    # ── Step 7: Final price per sq yard ──────────────────────────────────
    adjusted_ppsqy = (base_price + facility_bonus + road_bonus - distance_penalty)
    adjusted_ppsqy = max(adjusted_ppsqy, 500)   # floor: never below ₹500/sqyd
    final_ppsqy    = adjusted_ppsqy * type_multiplier

    # ── Step 8: Total predicted price ────────────────────────────────────
    predicted_price = land_size * final_ppsqy

    # ── Step 9: Average price of similar listings for comparison ─────────
    similar_avg = ref_qs.aggregate(avg_p=Avg('price'))['avg_p'] or 0

    # ── Step 10: Build breakdown dict for template display ───────────────
    breakdown = {
        'base_price_per_sqyard':    round(base_price, 2),
        'facility_bonus_per_sqyard': round(facility_bonus, 2),
        'road_bonus_per_sqyard':    round(road_bonus, 2),
        'distance_penalty_per_sqyard': round(distance_penalty, 2),
        'type_multiplier':          type_multiplier,
        'final_price_per_sqyard':   round(final_ppsqy, 2),
        'land_size':                land_size,
        'facilities_applied':       facilities_applied,
    }

    return {
        'predicted_price':  round(predicted_price, 2),
        'price_per_sqyard': round(final_ppsqy, 2),
        'confidence_level': confidence_level,
        'base_price_used':  round(base_price, 2),
        'breakdown':        breakdown,
        'similar_avg_price': round(similar_avg, 2),
        'data_points_used': data_points_used,
    }


def format_indian_currency(amount):
    """
    Formats a number into Indian currency notation.
    Examples:
        4500000  → ₹45,00,000
        100000   → ₹1,00,000
        1500     → ₹1,500
    """
    amount = int(round(amount))
    s = str(amount)
    if len(s) <= 3:
        return f"₹{s}"
    # Last 3 digits, then groups of 2
    last3  = s[-3:]
    rest   = s[:-3]
    groups = []
    while len(rest) > 2:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.insert(0, rest)
    return "₹" + ",".join(groups) + "," + last3


def get_nearby_comparison(location, land_type):
    """
    Returns average prices of nearby / same-type land from the dataset.
    Used for the 'Price Comparison' section on the results page.
    """
    from .models import LandData

    # Same type, any location
    by_type = LandData.objects.filter(land_type=land_type)

    # Same general location
    by_location = LandData.objects.filter(
        location__icontains=location[:5]  # Match first 5 chars of location
    )

    results = []
    if by_type.exists():
        avg_p = by_type.aggregate(Avg('price'))['price__avg'] or 0
        avg_s = by_type.aggregate(Avg('land_size'))['land_size__avg'] or 0
        results.append({
            'label':     f"Average {land_type.title()} Land (All Locations)",
            'avg_price': round(avg_p),
            'avg_size':  round(avg_s),
            'count':     by_type.count(),
        })

    if by_location.exists():
        avg_p = by_location.aggregate(Avg('price'))['price__avg'] or 0
        results.append({
            'label':     f"Average in {location[:20]} Area",
            'avg_price': round(avg_p),
            'avg_size':  None,
            'count':     by_location.count(),
        })

    return results
