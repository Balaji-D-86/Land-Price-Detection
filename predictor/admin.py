"""Admin configuration for Land Price Detection System."""
from django.contrib import admin
from .models import LandData, PredictionHistory, LandListing


@admin.register(LandData)
class LandDataAdmin(admin.ModelAdmin):
    list_display  = ['location', 'land_type', 'land_size', 'price', 'price_per_sqyard', 'road_access']
    list_filter   = ['land_type', 'road_access']
    search_fields = ['location']
    ordering      = ['location']

    fieldsets = [
        ('Location',  {'fields': ['location', 'distance_from_city']}),
        ('Land Info', {'fields': ['land_size', 'land_type', 'road_access']}),
        ('Facilities',{'fields': ['near_school', 'near_hospital', 'near_market', 'near_highway']}),
        ('Pricing',   {'fields': ['price']}),
    ]


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display  = ['user', 'location', 'land_type', 'land_size', 'predicted_price', 'confidence_level', 'predicted_at']
    list_filter   = ['land_type', 'confidence_level']
    search_fields = ['user__username', 'location']
    readonly_fields = ['predicted_at']
    ordering      = ['-predicted_at']


@admin.register(LandListing)
class LandListingAdmin(admin.ModelAdmin):
    list_display  = ['title', 'location', 'land_type', 'area', 'price', 'is_featured', 'created_at']
    list_filter   = ['land_type', 'is_featured']
    search_fields = ['title', 'location']
    ordering      = ['-is_featured', '-created_at']


admin.site.site_header  = '🏡 Land Price Detection – Admin'
admin.site.site_title   = 'Land Price Admin'
admin.site.index_title  = 'Site Management Dashboard'
