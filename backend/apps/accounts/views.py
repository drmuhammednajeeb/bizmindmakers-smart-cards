from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import IntegrityError
from django.http import Http404
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from apps.platform.audit import record_audit
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle
from rest_framework.views import APIView

from .serializers import (
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordChangeSerializer,
    AccountProfileUpdateSerializer,
    PasswordResetRequestSerializer,
    RegistrationSerializer,
)

User = get_user_model()
EMAIL_VERIFICATION_SALT = "bizmindmakers.accounts.email-verification.v1"


def _frontend_link(path, params):
    base = settings.AUTH_FRONTEND_URL.rstrip("/")
    query = {"flow": path.strip("/"), **params}
    return f"{base}/dashboard/?{urlencode(query)}"


def _send_verification_email(user):
    token = signing.dumps(
        {"user_id": user.pk, "email": user.email},
        salt=EMAIL_VERIFICATION_SALT,
    )
    link = _frontend_link("verify-email", {"token": token})
    send_mail(
        subject="Verify your BizmindMakers Smart Cards account",
        message=(
            f"Hello {user.display_name or user.email},\n\n"
            f"Verify your email within 24 hours using this link:\n{link}\n\n"
            "If you did not create this account, ignore this message."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def _send_password_reset_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    link = _frontend_link("reset-password", {"uid": uid, "token": token})
    send_mail(
        subject="Reset your BizmindMakers Smart Cards password",
        message=(
            f"Hello {user.display_name or user.email},\n\n"
            f"Use this link to choose a new password:\n{link}\n\n"
            "If you did not request this, ignore this message."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfTokenView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response({"detail": "CSRF cookie is ready."})


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "register"
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        if User.objects.filter(email__iexact=email).exists():
            return Response(
                {"detail": "If registration can proceed, verification instructions will be sent."},
                status=status.HTTP_202_ACCEPTED,
            )

        try:
            user = User.objects.create_user(
                email=email,
                password=serializer.validated_data["password"],
                display_name=serializer.validated_data["display_name"],
            )
        except IntegrityError:
            return Response(
                {"detail": "If registration can proceed, verification instructions will be sent."},
                status=status.HTTP_202_ACCEPTED,
            )

        try:
            _send_verification_email(user)
        except Exception:
            user.delete()
            return Response(
                {"detail": "Registration email could not be sent. Please try again later."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {"detail": "If registration can proceed, verification instructions will be sent."},
            status=status.HTTP_202_ACCEPTED,
        )


@method_decorator(csrf_protect, name="dispatch")
class ResendVerificationView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "resend_verification"
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        user = User.objects.filter(
            email__iexact=email,
            is_active=True,
            email_verified_at__isnull=True,
        ).first()
        if user:
            try:
                _send_verification_email(user)
            except Exception:
                pass
        return Response({
            "detail": "If an unverified account exists, a new verification email will be sent."
        })


@method_decorator(csrf_protect, name="dispatch")
class VerifyEmailView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token = request.data.get("token", "")
        if not isinstance(token, str) or not token:
            return Response({"detail": "Invalid or expired verification link."}, status=400)
        try:
            payload = signing.loads(token, salt=EMAIL_VERIFICATION_SALT, max_age=86400)
            user = User.objects.get(
                pk=payload["user_id"],
                email=payload["email"],
                is_active=True,
            )
        except (signing.BadSignature, signing.SignatureExpired, KeyError, TypeError, ValueError, User.DoesNotExist):
            return Response({"detail": "Invalid or expired verification link."}, status=400)

        if user.email_verified_at is None:
            user.email_verified_at = timezone.now()
            user.save(update_fields=["email_verified_at"])
        return Response({"detail": "Email verified. You can now sign in."})


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "login"
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        user = authenticate(
            request,
            email=email,
            password=serializer.validated_data["password"],
        )
        if user is None:
            return Response({"detail": "Email or password is incorrect."}, status=400)
        if user.email_verified_at is None:
            # Keep the response indistinguishable from invalid credentials to avoid account enumeration.
            return Response({"detail": "Email or password is incorrect."}, status=400)
        login(request, user)
        return Response({
            "id": user.pk,
            "email": user.email,
            "display_name": user.display_name,
            "email_verified": True,
        })


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


@method_decorator(csrf_protect, name="dispatch")
class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.pk,
            "email": request.user.email,
            "display_name": request.user.display_name,
            "email_verified": request.user.email_verified_at is not None,
        })

    def patch(self, request):
        serializer = AccountProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.display_name = serializer.validated_data["display_name"]
        request.user.save(update_fields=["display_name", "updated_at"])
        record_audit(
            actor=request.user,
            action="user.profile_updated",
            target_type="user",
            target_id=request.user.pk,
            metadata={"updated_fields": ["display_name"]},
        )
        return Response({
            "id": request.user.pk,
            "email": request.user.email,
            "display_name": request.user.display_name,
            "email_verified": request.user.email_verified_at is not None,
        })


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetRequestView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "password_reset"
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        user = User.objects.filter(
            email__iexact=email,
            is_active=True,
            email_verified_at__isnull=False,
        ).first()
        if user:
            try:
                _send_password_reset_email(user)
            except Exception:
                # Keep the public response identical to avoid account enumeration.
                pass
        return Response({
            "detail": "If an eligible account exists, password reset instructions will be sent."
        }, status=status.HTTP_200_OK)


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetConfirmView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "password_reset_confirm"
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user_id = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=user_id, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"detail": "Invalid or expired password reset link."}, status=400)

        token = serializer.validated_data["token"]
        if not default_token_generator.check_token(user, token):
            return Response({"detail": "Invalid or expired password reset link."}, status=400)

        try:
            validate_password(serializer.validated_data["new_password"], user=user)
        except ValidationError as exc:
            return Response({"new_password": list(exc.messages)}, status=400)

        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        record_audit(
            actor=user,
            action="user.password_reset",
            target_type="user",
            target_id=str(user.pk),
        )
        return Response({"detail": "Password updated. You can now sign in."})



@method_decorator(csrf_protect, name="dispatch")
class PasswordChangeView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "password_change"
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        update_session_auth_hash(request, request.user)
        record_audit(
            actor=request.user,
            action="user.password_changed",
            target_type="user",
            target_id=str(request.user.pk),
        )
        return Response({"detail": "Password changed successfully."})
