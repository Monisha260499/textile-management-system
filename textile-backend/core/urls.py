from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

router = DefaultRouter()
router.register(r'suppliers', views.SupplierViewSet)
router.register(r'textiles', views.TextileViewSet)
router.register(r'orders', views.OrderViewSet)
router.register(r'sales', views.SaleViewSet, basename='sale')
router.register(r'payments', views.PaymentViewSet)
router.register(r'customers', views.CustomerViewSet, basename='customer')

urlpatterns = [
    # Authentication URLs
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/profile/', views.user_profile_view, name='user_profile'),
    
    # Dashboard URLs
    path('dashboard/admin/', views.admin_dashboard_stats, name='admin_dashboard'),
    path('dashboard/customer/', views.customer_dashboard_stats, name='customer_dashboard'),

    # Password reset
    path('auth/password-reset/', views.password_reset_request, name='password_reset_request'),
    path('auth/password-reset-confirm/', views.password_reset_confirm, name='password_reset_confirm'),
    path('auth/password-reset-direct/', views.password_reset_direct, name='password_reset_direct'),
    
    # Router URLs
    path('', include(router.urls)),
]
