"""
Views for Land Price Detection System
Each function handles one page / URL of the website.

Flow:
  Request → urls.py → view function → query DB → render template → Response
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Avg, Count, Q

from .models import LandData, PredictionHistory, LandListing
from .prediction_engine import predict_land_price, format_indian_currency, get_nearby_comparison


# ──────────────────────────────────────────────────────────
# HOME PAGE
# ──────────────────────────────────────────────────────────
def home(request):
    """
    Landing page: hero section + featured listings + quick stats.
    """
    featured_listings = LandListing.objects.filter(is_featured=True)[:6]
    recent_listings   = LandListing.objects.all()[:6]

    # Stats for display
    total_listings    = LandListing.objects.count()
    total_predictions = PredictionHistory.objects.count()
    total_data_points = LandData.objects.count()
    locations_covered = LandData.objects.values('location').distinct().count()

    context = {
        'featured_listings':  featured_listings,
        'recent_listings':    recent_listings,
        'total_listings':     total_listings,
        'total_predictions':  total_predictions,
        'total_data_points':  total_data_points,
        'locations_covered':  locations_covered,
    }
    return render(request, 'predictor/home.html', context)


# ──────────────────────────────────────────────────────────
# USER REGISTRATION
# ──────────────────────────────────────────────────────────
def register_view(request):
    """Handle new user registration."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account is ready. 🏡')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


# ──────────────────────────────────────────────────────────
# LOGIN
# ──────────────────────────────────────────────────────────
def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}! 👋')
                return redirect(request.GET.get('next', 'dashboard'))
        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


# ──────────────────────────────────────────────────────────
# LOGOUT
# ──────────────────────────────────────────────────────────
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


# ──────────────────────────────────────────────────────────
# LAND PRICE PREDICTION  (Input form)
# ──────────────────────────────────────────────────────────
@login_required
def predict_form(request):
    """
    GET  → Show the land detail input form.
    POST → Run prediction and redirect to result page.
    """
    # Build a list of known locations for the autocomplete datalist
    locations = LandData.objects.values_list('location', flat=True).distinct().order_by('location')

    context = {'locations': locations}
    return render(request, 'predictor/predict_form.html', context)


# ──────────────────────────────────────────────────────────
# PREDICTION RESULT
# ──────────────────────────────────────────────────────────
@login_required
def predict_result(request):
    """
    Accepts POST from the prediction form, runs the prediction engine,
    saves to PredictionHistory, and shows the result page.
    """
    if request.method != 'POST':
        return redirect('predict_form')

    # ── Read form values ──────────────────────────────────────────────────
    location           = request.POST.get('location', '').strip()
    land_size          = float(request.POST.get('land_size', 0) or 0)
    land_type          = request.POST.get('land_type', 'residential')
    road_access        = request.POST.get('road_access') == 'yes'
    near_school        = 'school'   in request.POST.getlist('facilities')
    near_hospital      = 'hospital' in request.POST.getlist('facilities')
    near_market        = 'market'   in request.POST.getlist('facilities')
    near_highway       = 'highway'  in request.POST.getlist('facilities')
    distance_from_city = float(request.POST.get('distance_from_city', 5) or 5)

    # ── Basic validation ──────────────────────────────────────────────────
    if not location or land_size <= 0:
        messages.error(request, 'Please enter a valid location and land size.')
        return redirect('predict_form')

    # ── Run the prediction engine ─────────────────────────────────────────
    result = predict_land_price(
        location=location,
        land_size=land_size,
        land_type=land_type,
        road_access=road_access,
        near_school=near_school,
        near_hospital=near_hospital,
        near_market=near_market,
        near_highway=near_highway,
        distance_from_city=distance_from_city,
    )

    # ── Save to prediction history ─────────────────────────────────────────
    history = PredictionHistory.objects.create(
        user               = request.user,
        location           = location,
        land_size          = land_size,
        land_type          = land_type,
        road_access        = road_access,
        near_school        = near_school,
        near_hospital      = near_hospital,
        near_market        = near_market,
        near_highway       = near_highway,
        distance_from_city = distance_from_city,
        predicted_price    = result['predicted_price'],
        price_per_sqyard   = result['price_per_sqyard'],
        confidence_level   = result['confidence_level'],
    )

    # ── Build comparison data ─────────────────────────────────────────────
    comparison = get_nearby_comparison(location, land_type)

    # ── Format currency for display ───────────────────────────────────────
    formatted_price    = format_indian_currency(result['predicted_price'])
    formatted_ppsqy    = format_indian_currency(result['price_per_sqyard'])
    formatted_similar  = format_indian_currency(result['similar_avg_price'])

    context = {
        'result':           result,
        'history':          history,
        'formatted_price':  formatted_price,
        'formatted_ppsqy':  formatted_ppsqy,
        'formatted_similar': formatted_similar,
        'comparison':       comparison,
        'location':         location,
        'land_size':        land_size,
        'land_type':        land_type,
        'road_access':      road_access,
        'near_school':      near_school,
        'near_hospital':    near_hospital,
        'near_market':      near_market,
        'near_highway':     near_highway,
        'distance_from_city': distance_from_city,
    }
    return render(request, 'predictor/predict_result.html', context)


# ──────────────────────────────────────────────────────────
# LAND LISTINGS GALLERY
# ──────────────────────────────────────────────────────────
def listings(request):
    """
    Shows all land listings with optional filter by land type.
    """
    land_type = request.GET.get('type', '')
    search    = request.GET.get('search', '')

    qs = LandListing.objects.all()

    if land_type:
        qs = qs.filter(land_type=land_type)

    if search:
        qs = qs.filter(
            Q(title__icontains=search) | Q(location__icontains=search)
        )

    context = {
        'listings':      qs,
        'filter_type':   land_type,
        'search':        search,
        'type_choices':  LandListing.LAND_TYPE_CHOICES,
    }
    return render(request, 'predictor/listings.html', context)


# ──────────────────────────────────────────────────────────
# LISTING DETAIL
# ──────────────────────────────────────────────────────────
def listing_detail(request, listing_id):
    """Show full details of a single land listing."""
    listing = get_object_or_404(LandListing, id=listing_id)
    similar = LandListing.objects.filter(
        land_type=listing.land_type
    ).exclude(id=listing_id)[:4]

    context = {
        'listing': listing,
        'similar': similar,
        'price_per_sqyard': format_indian_currency(listing.price_per_sqyard()),
    }
    return render(request, 'predictor/listing_detail.html', context)


# ──────────────────────────────────────────────────────────
# USER DASHBOARD
# ──────────────────────────────────────────────────────────
@login_required
def dashboard(request):
    """
    Personal dashboard: recent predictions + quick stats for the user.
    """
    predictions = PredictionHistory.objects.filter(
        user=request.user
    ).order_by('-predicted_at')[:10]

    # Aggregate stats for this user
    stats = PredictionHistory.objects.filter(user=request.user).aggregate(
        total=Count('id'),
        avg_price=Avg('predicted_price'),
    )

    # All-time site stats
    site_stats = {
        'total_listings':    LandListing.objects.count(),
        'total_predictions': PredictionHistory.objects.count(),
        'total_data':        LandData.objects.count(),
    }

    context = {
        'predictions': predictions,
        'stats':       stats,
        'site_stats':  site_stats,
    }
    return render(request, 'predictor/dashboard.html', context)


# ──────────────────────────────────────────────────────────
# DELETE PREDICTION FROM HISTORY
# ──────────────────────────────────────────────────────────
@login_required
def delete_prediction(request, pk):
    """Allow user to remove a prediction from their history."""
    obj = get_object_or_404(PredictionHistory, pk=pk, user=request.user)
    obj.delete()
    messages.success(request, 'Prediction removed from history.')
    return redirect('dashboard')
