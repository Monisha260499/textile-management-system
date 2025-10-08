from rest_framework import generics, status, viewsets, filters
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.auth.password_validation import validate_password
from django.core.mail import send_mail
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.db.models import Sum
from .models import User, Supplier, Textile, Order, Sale, Payment
from .serializers import (
    UserRegistrationSerializer, UserSerializer, LoginSerializer,
    SupplierSerializer, TextileSerializer, TextileListSerializer,
    OrderSerializer, SaleSerializer, SaleCreateSerializer,
    PaymentSerializer, CustomerSaleSerializer
)
from .permissions import IsAdminUser, IsCustomerUser, IsOwnerOrAdmin, IsAdminOrReadOnly


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    user = serializer.validated_data['user']
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'user': UserSerializer(user).data,
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    })


@api_view(['GET', 'PUT', 'PATCH', 'POST'])
@permission_classes([IsAuthenticated])
def user_profile_view(request):
    """
    Get or update the authenticated user's profile.
    - GET: return current user's data
    - PUT/PATCH/POST: partial update of current user's data
    """
    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    # For updates, allow partial updates so clients can send only changed fields
    serializer = UserSerializer(request.user, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'contact_email']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']


class TextileViewSet(viewsets.ModelViewSet):
    queryset = Textile.objects.all()
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'supplier']
    search_fields = ['name', 'type', 'description']
    ordering_fields = ['name', 'price', 'created_at']
    ordering = ['name']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return TextileListSerializer
        return TextileSerializer
    
    def get_queryset(self):
        queryset = Textile.objects.select_related('supplier')
        
        # Filter by availability if requested
        in_stock = self.request.query_params.get('in_stock', None)
        if in_stock is not None:
            if in_stock.lower() == 'true':
                queryset = queryset.filter(quantity__gt=0)
            elif in_stock.lower() == 'false':
                queryset = queryset.filter(quantity=0)
        
        return queryset


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'textile']
    search_fields = ['textile__name']
    ordering_fields = ['order_date', 'status']
    ordering = ['-order_date']


class SaleViewSet(viewsets.ModelViewSet):
    serializer_class = SaleSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'textile']
    search_fields = ['user__username', 'textile__name']
    ordering_fields = ['sale_date', 'status']
    ordering = ['-sale_date']
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Sale.objects.select_related('user', 'textile').all()
        else:
            return Sale.objects.select_related('textile').filter(user=self.request.user)
    
    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [IsCustomerUser]
        elif self.action in ['list', 'retrieve', 'my_orders']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAdminUser]
        
        return [permission() for permission in permission_classes]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return SaleCreateSerializer
        elif self.request.user.role == 'customer':
            return CustomerSaleSerializer
        return SaleSerializer
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_orders(self, request):
        """Get current user's orders"""
        sales = Sale.objects.filter(user=request.user).select_related('textile')
        serializer = CustomerSaleSerializer(sales, many=True)
        return Response(serializer.data)


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'method']
    search_fields = ['sale__user__username', 'transaction_id']
    ordering_fields = ['payment_date', 'status']
    ordering = ['-payment_date']
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Payment.objects.select_related('sale__user').all()
        else:
            return Payment.objects.filter(sale__user=self.request.user)


class CustomerViewSet(viewsets.ReadOnlyModelViewSet):
    """Admin-only viewset to list or retrieve customer users"""
    queryset = User.objects.filter(role='customer').order_by('username')
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone']
    ordering_fields = ['username', 'date_joined']
    ordering = ['username']


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_dashboard_stats(request):
    """Get dashboard statistics for admin"""
    from django.db.models import Sum, Count
    
    stats = {
        'total_suppliers': Supplier.objects.count(),
        'total_textiles': Textile.objects.count(),
        'total_orders': Order.objects.count(),
        'total_sales': Sale.objects.count(),
        'total_revenue': Sale.objects.filter(status__in=['ordered', 'shipped', 'delivered']).aggregate(
            total=Sum('total_price')
        )['total'] or 0,
        'pending_orders': Order.objects.filter(status='pending').count(),
        'recent_sales': Sale.objects.count(),
        'low_stock_textiles': Textile.objects.filter(quantity__lt=10).count(),
    }
    
    return Response(stats)


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request(request):
    """Request a password reset link to be emailed to the user"""
    email = request.data.get('email', '').strip().lower()
    if not email:
        return Response({'detail': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email__iexact=email)
    except User.DoesNotExist:
        # Do not reveal email existence
        return Response({'detail': 'If the email exists, a reset link has been sent.'})

    token_gen = PasswordResetTokenGenerator()
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    token = token_gen.make_token(user)

    # Frontend reset URL (query params)
    reset_url = f"{settings.FRONTEND_BASE_URL}/reset-password?uid={uidb64}&token={token}"

    subject = 'Password Reset Request'
    message = f"Hello {user.username},\n\nUse the link below to reset your password:\n{reset_url}\n\nIf you did not request this, you can ignore this email."
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)

    return Response({'detail': 'If the email exists, a reset link has been sent.'})


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm(request):
    """Confirm a password reset with uid and token and set new password"""
    uidb64 = request.data.get('uid')
    token = request.data.get('token')
    new_password = request.data.get('password')

    if not all([uidb64, token, new_password]):
        return Response({'detail': 'uid, token and password are required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except Exception:
        return Response({'detail': 'Invalid link'}, status=status.HTTP_400_BAD_REQUEST)

    token_gen = PasswordResetTokenGenerator()
    if not token_gen.check_token(user, token):
        return Response({'detail': 'Invalid or expired token'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        validate_password(new_password, user=user)
    except Exception as e:
        return Response({'detail': 'Password invalid', 'errors': [str(x) for x in (e.messages if hasattr(e, 'messages') else [e])]}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(new_password)
    user.save()
    return Response({'detail': 'Password has been reset successfully'})


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_direct(request):
    """
    Directly reset a user's password by username without email/token.
    WARNING: This should only be used in development or behind admin approval.
    Body: { "username": "...", "password": "..." }
    """
    username = request.data.get('username')
    new_password = request.data.get('password')
    if not username or not new_password:
        return Response({'detail': 'username and password are required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    # Validate password strength
    try:
        validate_password(new_password, user=user)
    except Exception as e:
        return Response({'detail': 'Password invalid', 'errors': [str(x) for x in (e.messages if hasattr(e, 'messages') else [e])]}, status=status.HTTP_400_BAD_REQUEST)
    user.set_password(new_password)
    user.save()
    return Response({'detail': 'Password has been reset'})


@api_view(['GET'])
@permission_classes([IsCustomerUser])
def customer_dashboard_stats(request):
    """Get dashboard statistics for customer"""
    user_sales = Sale.objects.filter(user=request.user)
    
    stats = {
        'total_orders': user_sales.count(),
        'pending_orders': user_sales.filter(status='ordered').count(),
        'shipped_orders': user_sales.filter(status='shipped').count(),
        'delivered_orders': user_sales.filter(status='delivered').count(),
        'total_spent': user_sales.filter(status__in=['ordered', 'shipped', 'delivered']).aggregate(total=Sum('total_price'))['total'] or 0,
    }
    
    return Response(stats)
