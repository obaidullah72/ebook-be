from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import CustomUser, CustomerProfile


class CustomerProfileInline(admin.StackedInline):
    """Inline admin for CustomerProfile"""
    model = CustomerProfile
    can_delete = False
    verbose_name_plural = "Customer Profile"
    fields = ("phone", "address", "city")
    extra = 0


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    
    # Modern list display with custom methods
    list_display = (
        "id",
        "username",
        "email",
        "full_name_display",
        "role_badge",
        "status_badge",
        "date_joined",
        "last_login",
    )
    
    list_filter = (
        "role",
        "is_staff",
        "is_superuser",
        "is_active",
        "gender",
        "date_joined",
        "last_login",
    )
    
    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
    )
    
    ordering = ("-date_joined",)
    date_hierarchy = "date_joined"
    
    readonly_fields = (
        "last_login",
        "date_joined",
        "created_at",
    )
    
    # Organized fieldsets
    fieldsets = (
        (
            "Authentication",
            {
                "fields": ("username", "email", "password"),
                "classes": ("wide",),
            },
        ),
        (
            "Personal Information",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "date_of_birth",
                    "gender",
                ),
            },
        ),
        (
            "Role & Permissions",
            {
                "fields": (
                    "role",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Important Dates",
            {
                "fields": (
                    "created_at",
                    "date_joined",
                    "last_login",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    add_fieldsets = (
        (
            "Account Information",
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "password1",
                    "password2",
                ),
            },
        ),
        (
            "Personal Information",
            {
                "classes": ("wide",),
                "fields": (
                    "first_name",
                    "last_name",
                    "date_of_birth",
                    "gender",
                ),
            },
        ),
        (
            "Role",
            {
                "classes": ("wide",),
                "fields": ("role",),
            },
        ),
    )
    
    # Admin actions
    actions = [
        "make_active",
        "make_inactive",
        "make_admin",
        "make_customer",
    ]
    
    inlines = [CustomerProfileInline]
    
    # Custom display methods
    def full_name_display(self, obj):
        """Display full name"""
        if obj.first_name or obj.last_name:
            return f"{obj.first_name} {obj.last_name}".strip()
        return "-"
    full_name_display.short_description = "Full Name"
    full_name_display.admin_order_field = "first_name"
    
    def role_badge(self, obj):
        """Display role with colored badge"""
        colors = {
            "ADMIN": "red",
            "CUSTOMER": "green",
        }
        color = colors.get(obj.role, "gray")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-weight: bold; font-size: 11px;">{}</span>',
            color,
            obj.get_role_display(),
        )
    role_badge.short_description = "Role"
    role_badge.admin_order_field = "role"
    
    def status_badge(self, obj):
        """Display account status with badges"""
        badges = []
        
        if obj.is_active:
            badges.append(
                '<span style="background-color: #28a745; color: white; padding: 2px 6px; '
                'border-radius: 3px; font-size: 10px; margin-right: 3px;">Active</span>'
            )
        else:
            badges.append(
                '<span style="background-color: #dc3545; color: white; padding: 2px 6px; '
                'border-radius: 3px; font-size: 10px; margin-right: 3px;">Inactive</span>'
            )
        
        if obj.is_staff:
            badges.append(
                '<span style="background-color: #007bff; color: white; padding: 2px 6px; '
                'border-radius: 3px; font-size: 10px;">Staff</span>'
            )
        
        if obj.is_superuser:
            badges.append(
                '<span style="background-color: #6f42c1; color: white; padding: 2px 6px; '
                'border-radius: 3px; font-size: 10px;">Superuser</span>'
            )
        
        return format_html("".join(badges))
    status_badge.short_description = "Status"
    
    # Admin actions
    def make_active(self, request, queryset):
        """Activate selected users"""
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f"{updated} user(s) have been activated.",
        )
    make_active.short_description = "Activate selected users"
    
    def make_inactive(self, request, queryset):
        """Deactivate selected users"""
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f"{updated} user(s) have been deactivated.",
        )
    make_inactive.short_description = "Deactivate selected users"
    
    def make_admin(self, request, queryset):
        """Make selected users admin"""
        updated = queryset.update(role=CustomUser.Role.ADMIN)
        self.message_user(
            request,
            f"{updated} user(s) have been assigned ADMIN role.",
        )
    make_admin.short_description = "Assign ADMIN role to selected users"
    
    def make_customer(self, request, queryset):
        """Make selected users customer"""
        updated = queryset.update(role=CustomUser.Role.CUSTOMER)
        self.message_user(
            request,
            f"{updated} user(s) have been assigned CUSTOMER role.",
        )
    make_customer.short_description = "Assign CUSTOMER role to selected users"


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    """Modern admin for CustomerProfile"""
    
    list_display = (
        "user_link",
        "phone",
        "city",
        "has_address",
        "created_at",
    )
    
    list_filter = (
        "city",
        "created_at",
    )
    
    search_fields = (
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
        "phone",
        "city",
        "address",
    )
    
    readonly_fields = ("created_at", "user_link")
    
    fieldsets = (
        (
            "User",
            {
                "fields": ("user_link", "user"),
            },
        ),
        (
            "Contact Information",
            {
                "fields": (
                    "phone",
                    "address",
                    "city",
                ),
            },
        ),
        (
            "Metadata",
            {
                "fields": ("created_at",),
                "classes": ("collapse",),
            },
        ),
    )
    
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    
    def user_link(self, obj):
        """Display user as clickable link"""
        if obj.user:
            url = reverse("admin:accounts_customuser_change", args=[obj.user.pk])
            return format_html(
                '<a href="{}">{}</a>',
                url,
                obj.user.username,
            )
        return "-"
    user_link.short_description = "User"
    user_link.admin_order_field = "user__username"
    
    def has_address(self, obj):
        """Display if address exists"""
        return bool(obj.address)
    has_address.short_description = "Has Address"
    has_address.boolean = True
