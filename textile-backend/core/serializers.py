from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, Supplier, Textile, Order, Sale, Payment
from datetime import timedelta


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password_confirm', 'first_name', 'last_name', 'phone', 'address')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'address', 'date_joined')
        read_only_fields = ('id', 'role', 'date_joined')


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            # First try standard auth
            user = authenticate(username=username, password=password)
            # Fallback: case-insensitive username/email lookup + password check
            if not user:
                try:
                    from .models import User
                    # Try by username (case-insensitive)
                    u = User.objects.filter(username__iexact=username).first()
                    if not u:
                        # Try by email (case-insensitive)
                        u = User.objects.filter(email__iexact=username).first()
                    if u and u.check_password(password):
                        user = u
                except Exception:
                    user = None
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include username and password')


class SupplierSerializer(serializers.ModelSerializer):
    textiles_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Supplier
        fields = '__all__'
    
    def get_textiles_count(self, obj):
        return obj.textiles.count()


class TextileSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    # Map external name image_url to model field image_data_url for base64 data URL
    image_url = serializers.CharField(source='image_data_url', allow_blank=True, allow_null=True, required=False)
    
    class Meta:
        model = Textile
        fields = '__all__'


class TextileListSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    image_url = serializers.CharField(source='image_data_url', read_only=True)
    
    class Meta:
        model = Textile
        fields = ('id', 'name', 'type', 'price', 'quantity', 'supplier', 'supplier_name', 'is_in_stock', 'description', 'image_url')


class OrderSerializer(serializers.ModelSerializer):
    textile_name = serializers.CharField(source='textile.name', read_only=True)
    textile_type = serializers.CharField(source='textile.type', read_only=True)
    total_cost = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = Order
        fields = '__all__'


class SaleSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    textile_name = serializers.CharField(source='textile.name', read_only=True)
    textile_type = serializers.CharField(source='textile.type', read_only=True)
    
    class Meta:
        model = Sale
        fields = '__all__'
        read_only_fields = ('user', 'total_price')
    
    def validate(self, attrs):
        textile = attrs.get('textile')
        quantity = attrs.get('quantity')
        
        if textile and quantity:
            if textile.quantity < quantity:
                raise serializers.ValidationError(f'Insufficient stock. Available: {textile.quantity}')
        
        return attrs


class SaleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
        fields = ('id', 'textile', 'quantity')
        read_only_fields = ('id',)
    
    def validate(self, attrs):
        textile = attrs.get('textile')
        quantity = attrs.get('quantity')
        
        if textile and quantity:
            if textile.quantity < quantity:
                raise serializers.ValidationError(f'Insufficient stock. Available: {textile.quantity}')
        
        return attrs
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        validated_data['total_price'] = validated_data['textile'].price * validated_data['quantity']
        return super().create(validated_data)


class PaymentSerializer(serializers.ModelSerializer):
    sale_id = serializers.IntegerField(source='sale.id', read_only=True)
    customer_name = serializers.CharField(source='sale.user.username', read_only=True)
    
    class Meta:
        model = Payment
        fields = '__all__'


class CustomerSaleSerializer(serializers.ModelSerializer):
    textile_name = serializers.CharField(source='textile.name', read_only=True)
    textile_type = serializers.CharField(source='textile.type', read_only=True)
    payment = PaymentSerializer(read_only=True)
    delivery_date = serializers.SerializerMethodField()
    
    class Meta:
        model = Sale
        fields = ('id', 'textile_name', 'textile_type', 'quantity', 'total_price', 'status', 'sale_date', 'delivery_date', 'payment')
        read_only_fields = ('id', 'textile_name', 'textile_type', 'quantity', 'total_price', 'sale_date', 'delivery_date')

    def get_delivery_date(self, obj):
        # Estimated delivery: 5 days from sale_date; if delivered, return sale_date as delivered date for simplicity
        try:
            if obj.status == 'delivered':
                return obj.updated_at
            return obj.sale_date + timedelta(days=5)
        except Exception:
            return None
