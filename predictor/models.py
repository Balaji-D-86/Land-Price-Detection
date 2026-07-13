"""
Models for Land Price Detection System
Each class = one database table
Each attribute = one column

Models:
  LandData          → Training / reference dataset used for predictions
  PredictionHistory → Stores every prediction a user makes
  LandListing       → Sample land listings shown in the gallery
"""

from django.db import models
from django.contrib.auth.models import User


# ──────────────────────────────────────────────────────────
# LAND DATA MODEL  (Training / Reference Dataset)
# Admin uploads rows of known land prices here.
# The prediction engine uses these records as reference data.
# ──────────────────────────────────────────────────────────
class LandData(models.Model):

    LAND_TYPE_CHOICES = [
        ('residential',  'Residential'),
        ('commercial',   'Commercial'),
        ('agricultural', 'Agricultural'),
        ('industrial',   'Industrial'),
    ]

    location             = models.CharField(max_length=200,
                               help_text="Area / locality name e.g. 'Banjara Hills'")
    land_size            = models.FloatField(
                               help_text="Size in square yards")
    land_type            = models.CharField(max_length=20, choices=LAND_TYPE_CHOICES,
                               default='residential')
    road_access          = models.BooleanField(default=True,
                               help_text="Does the land have direct road access?")
    near_school          = models.BooleanField(default=False)
    near_hospital        = models.BooleanField(default=False)
    near_market          = models.BooleanField(default=False)
    near_highway         = models.BooleanField(default=False)
    distance_from_city   = models.FloatField(
                               help_text="Distance from city centre in km")
    price                = models.FloatField(
                               help_text="Actual price in Indian Rupees (₹)")
    price_per_sqyard     = models.FloatField(
                               help_text="Price per square yard (auto-calculated)", default=0)
    created_at           = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Auto-calculate price per sq yard before saving
        if self.land_size and self.land_size > 0:
            self.price_per_sqyard = self.price / self.land_size
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.location} – {self.land_type} – ₹{self.price:,.0f}"

    class Meta:
        ordering    = ['location']
        verbose_name        = "Land Data Record"
        verbose_name_plural = "Land Data Records"


# ──────────────────────────────────────────────────────────
# PREDICTION HISTORY MODEL
# Every time a user submits a prediction, it is stored here.
# ──────────────────────────────────────────────────────────
class PredictionHistory(models.Model):

    LAND_TYPE_CHOICES = LandData.LAND_TYPE_CHOICES   # Reuse same choices

    user                 = models.ForeignKey(User, on_delete=models.CASCADE,
                               related_name='predictions')
    location             = models.CharField(max_length=200)
    land_size            = models.FloatField()
    land_type            = models.CharField(max_length=20, choices=LAND_TYPE_CHOICES)
    road_access          = models.BooleanField(default=True)
    near_school          = models.BooleanField(default=False)
    near_hospital        = models.BooleanField(default=False)
    near_market          = models.BooleanField(default=False)
    near_highway         = models.BooleanField(default=False)
    distance_from_city   = models.FloatField()
    predicted_price      = models.FloatField(
                               help_text="System's estimated price in ₹")
    price_per_sqyard     = models.FloatField(default=0,
                               help_text="Estimated price per sq yard used")
    confidence_level     = models.CharField(max_length=20, default='Medium',
                               help_text="Low / Medium / High – based on dataset match quality")
    predicted_at         = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} – {self.location} – ₹{self.predicted_price:,.0f}"

    class Meta:
        ordering    = ['-predicted_at']
        verbose_name        = "Prediction Record"
        verbose_name_plural = "Prediction History"


# ──────────────────────────────────────────────────────────
# LAND LISTING MODEL
# Sample / curated listings shown in the gallery section.
# Admin adds these via the admin panel.
# ──────────────────────────────────────────────────────────
class LandListing(models.Model):

    LAND_TYPE_CHOICES = LandData.LAND_TYPE_CHOICES

    title                = models.CharField(max_length=200,
                               help_text="Listing headline e.g. 'Prime Residential Plot'")
    location             = models.CharField(max_length=200)
    area                 = models.FloatField(help_text="Area in square yards")
    land_type            = models.CharField(max_length=20, choices=LAND_TYPE_CHOICES,
                               default='residential')
    price                = models.FloatField(help_text="Asking price in ₹")
    road_access          = models.BooleanField(default=True)
    description          = models.TextField(blank=True, default='')
    image                = models.ImageField(upload_to='land_images/',
                               blank=True, null=True)
    is_featured          = models.BooleanField(default=False,
                               help_text="Show on home page featured section")
    contact_number       = models.CharField(max_length=15, blank=True, default='')
    created_at           = models.DateTimeField(auto_now_add=True)

    def price_per_sqyard(self):
        """Returns calculated price per square yard."""
        if self.area and self.area > 0:
            return self.price / self.area
        return 0

    def __str__(self):
        return f"{self.title} – {self.location} – ₹{self.price:,.0f}"

    class Meta:
        ordering    = ['-is_featured', '-created_at']
        verbose_name        = "Land Listing"
        verbose_name_plural = "Land Listings"
