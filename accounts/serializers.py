from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import CustomerProfile


User = get_user_model()


def calculate_age(date_of_birth):
    """Calculate age from date of birth"""
    if not date_of_birth:
        return None
    today = date.today()
    age = today.year - date_of_birth.year - (
        (today.month, today.day) < (date_of_birth.month, date_of_birth.day)
    )
    return age


class RegisterSerializer(serializers.ModelSerializer):
    """
    Register with: username, email, first_name, last_name, password,
    date_of_birth (must be >= 16 years), gender.
    """

    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "date_of_birth",
            "gender",
        )
        extra_kwargs = {
            "username": {"required": True},
            "email": {"required": True},
            "date_of_birth": {"required": True},
            "gender": {"required": False},
        }

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def validate_date_of_birth(self, value: date) -> date:
        if not value:
            return value
        today = date.today()
        age = today.year - value.year - (
            (today.month, today.day) < (value.month, value.day)
        )
        if age < 16:
            raise serializers.ValidationError("User must be at least 16 years old.")
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()

        # Create empty profile for future contact fields
        CustomerProfile.objects.create(user=user)
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Allow login with either username or email + password.
    Client should send "username" and "password" fields; "username"
    may be the actual username or the email.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        return token

    def validate(self, attrs):
        identifier = attrs.get("username")
        password = attrs.get("password")

        if identifier is None or password is None:
            raise serializers.ValidationError("Must include 'username' and 'password'.")

        # Check if user exists first
        try:
            user = User.objects.get(Q(username__iexact=identifier) | Q(email__iexact=identifier))
        except User.DoesNotExist:
            # User doesn't exist - return specific error
            raise serializers.ValidationError("No account found with the given credentials.")

        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError("Your account has been deactivated. Please contact support.")

        # User exists and is active, now check password
        # Set username to actual username for parent validation
        attrs["username"] = user.username
        
        try:
            # Let the parent class handle password check
            return super().validate(attrs)
        except AuthenticationFailed:
            # Password is wrong - user exists but password doesn't match
            raise serializers.ValidationError("Invalid credentials.")
        except Exception as e:
            # Re-raise other exceptions as-is
            raise e


class UserSerializer(serializers.ModelSerializer):
    profile_image_url = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "role",
            "date_of_birth",
            "gender",
            "profile_image",
            "profile_image_url",
            "age",
            "created_at",
        )
    
    def get_profile_image_url(self, obj):
        """Return absolute URL for profile image"""
        if obj.profile_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
        return None
    
    def get_age(self, obj):
        """Calculate age from date of birth"""
        return calculate_age(obj.date_of_birth)

