"""URL patterns for the predictor app."""
from django.urls import path
from . import views

urlpatterns = [
    path('',               views.home,              name='home'),

    # Auth
    path('register/',      views.register_view,     name='register'),
    path('login/',         views.login_view,         name='login'),
    path('logout/',        views.logout_view,        name='logout'),

    # Prediction
    path('predict/',       views.predict_form,       name='predict_form'),
    path('predict/result/',views.predict_result,     name='predict_result'),

    # Listings
    path('listings/',           views.listings,        name='listings'),
    path('listings/<int:listing_id>/', views.listing_detail, name='listing_detail'),

    # Dashboard
    path('dashboard/',     views.dashboard,          name='dashboard'),
    path('dashboard/delete/<int:pk>/', views.delete_prediction, name='delete_prediction'),
]
