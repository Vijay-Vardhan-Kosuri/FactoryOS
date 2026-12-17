from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import decorators, permissions, response, status, views, viewsets
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.services import log_audit_event
from apps.rbac.models import Role, RoleAssignmentHistory, UserRole
from apps.rbac.permissions import HasModulePermission

from .models import Department, User, UserActivityHistory
from .serializers import (
    ChangePasswordSerializer,
    DepartmentSerializer,
    LoginSerializer,
    UserActivityHistorySerializer,
    UserSerializer,
)


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        password = serializer.validated_data["password"]

        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        ip_address = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")

        try:
            user_obj = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            log_audit_event(
                action="LOGIN_FAILED",
                module="accounts",
                actor_email=email,
                entity_type="User",
                changes={"reason": "User not found"},
                severity="WARNING",
                ip_address=ip_address,
            )
            return response.Response(
                {"error": "Invalid email or password.", "code": "INVALID_CREDENTIALS"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if user_obj.is_locked():
            log_audit_event(
                action="LOGIN_FAILED",
                module="accounts",
                actor=user_obj,
                entity_type="User",
                entity_id=user_obj.id,
                changes={"reason": "Account locked"},
                severity="CRITICAL",
                ip_address=ip_address,
            )
            return response.Response(
                {
                    "error": "Account is temporarily locked due to multiple failed login attempts.",
                    "code": "ACCOUNT_LOCKED",
                },
                status=status.HTTP_423_LOCKED,
            )

        if not user_obj.is_active:
            return response.Response(
                {"error": "Account is deactivated.", "code": "ACCOUNT_INACTIVE"},
                status=status.HTTP_403_FORBIDDEN,
            )

        user = authenticate(request, email=user_obj.email, password=password)
        if user is None:
            user_obj.failed_login_attempts += 1
            max_attempts = getattr(settings, "ACCOUNT_LOCKOUT_MAX_ATTEMPTS", 5)
            if user_obj.failed_login_attempts >= max_attempts:
                lock_mins = getattr(settings, "ACCOUNT_LOCKOUT_DURATION_MINUTES", 15)
                user_obj.locked_until = timezone.now() + timedelta(minutes=lock_mins)
            user_obj.save(update_fields=["failed_login_attempts", "locked_until"])
            log_audit_event(
                action="LOGIN_FAILED",
                module="accounts",
                actor=user_obj,
                entity_type="User",
                entity_id=user_obj.id,
                changes={"failed_attempts": user_obj.failed_login_attempts},
                severity="WARNING",
                ip_address=ip_address,
            )
            return response.Response(
                {"error": "Invalid email or password.", "code": "INVALID_CREDENTIALS"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = timezone.now()
        user.last_login_ip = ip_address
        user.save(update_fields=["failed_login_attempts", "locked_until", "last_login", "last_login_ip"])

        refresh = RefreshToken.for_user(user)
        UserActivityHistory.objects.create(
            user=user,
            action="LOGIN",
            module="accounts",
            description="User signed in via JWT",
            ip_address=ip_address,
        )
        log_audit_event(
            action="LOGIN_SUCCESS",
            module="accounts",
            actor=user,
            entity_type="User",
            entity_id=user.id,
            entity_repr=user.email,
            ip_address=ip_address,
        )

        return response.Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        log_audit_event(
            action="LOGOUT",
            module="accounts",
            actor=request.user,
            entity_type="User",
            entity_id=request.user.id,
            entity_repr=request.user.email,
        )
        return response.Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class ProfileView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return response.Response(UserSerializer(request.user).data)

    def patch(self, request):
        allowed = {"first_name", "last_name", "phone", "emergency_contact", "shift_preference"}
        data = {k: v for k, v in request.data.items() if k in allowed}
        serializer = UserSerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return response.Response(serializer.data)


class ChangePasswordView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["old_password"]):
            return response.Response(
                {"error": "Current password is incorrect.", "code": "INVALID_PASSWORD"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        log_audit_event(
            action="UPDATE",
            module="accounts",
            actor=request.user,
            entity_type="User",
            entity_id=request.user.id,
            changes={"password_changed": True},
            severity="WARNING",
        )
        return response.Response({"detail": "Password updated successfully."})


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.select_related("manager").all()
    serializer_class = DepartmentSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "departments.view",
        "POST": "departments.create",
        "PUT": "departments.update",
        "PATCH": "departments.update",
        "DELETE": "departments.delete",
    }
    filterset_fields = ["is_active"]
    search_fields = ["code", "name", "cost_center_code"]

    def perform_create(self, serializer):
        dept = serializer.save()
        log_audit_event(
            action="CREATE",
            module="departments",
            actor=self.request.user,
            entity_type="Department",
            entity_id=dept.id,
            entity_repr=dept.name,
        )


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("department").all()
    serializer_class = UserSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "users.view",
        "POST": "users.create",
        "PUT": "users.update",
        "PATCH": "users.update",
        "DELETE": "users.delete",
    }
    filterset_fields = ["department", "employment_status", "is_active", "shift_preference"]
    search_fields = ["email", "employee_id", "first_name", "last_name", "designation"]

    def perform_create(self, serializer):
        user = serializer.save()
        role_ids = self.request.data.get("role_ids", [])
        for rid in role_ids:
            role = Role.objects.filter(id=rid).first()
            if role:
                UserRole.objects.get_or_create(user=user, role=role, defaults={"assigned_by": self.request.user})
                RoleAssignmentHistory.objects.create(
                    target_user=user, role=role, action="ASSIGNED", performed_by=self.request.user
                )
        log_audit_event(
            action="CREATE",
            module="users",
            actor=self.request.user,
            entity_type="User",
            entity_id=user.id,
            entity_repr=user.email,
        )

    @decorators.action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.employment_status = "ACTIVE"
        user.locked_until = None
        user.failed_login_attempts = 0
        user.save(update_fields=["is_active", "employment_status", "locked_until", "failed_login_attempts"])
        log_audit_event(
            action="STATUS_CHANGE",
            module="users",
            actor=request.user,
            entity_type="User",
            entity_id=user.id,
            entity_repr=user.email,
            changes={"is_active": True},
        )
        return response.Response(UserSerializer(user).data)

    @decorators.action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user.id == request.user.id:
            return response.Response(
                {"error": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = False
        user.save(update_fields=["is_active"])
        log_audit_event(
            action="STATUS_CHANGE",
            module="users",
            actor=request.user,
            entity_type="User",
            entity_id=user.id,
            entity_repr=user.email,
            changes={"is_active": False},
            severity="WARNING",
        )
        return response.Response(UserSerializer(user).data)

    @decorators.action(detail=True, methods=["get"])
    def activity(self, request, pk=None):
        user = self.get_object()
        qs = UserActivityHistory.objects.filter(user=user)[:50]
        return response.Response(UserActivityHistorySerializer(qs, many=True).data)
