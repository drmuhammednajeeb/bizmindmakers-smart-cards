import base64
import secrets

from django.conf import settings


class ContentSecurityPolicyMiddleware:
    """Attach the configured Content-Security-Policy to every response."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        nonce = base64.b64encode(secrets.token_bytes(18)).decode("ascii")
        request.csp_nonce = nonce
        response = self.get_response(request)
        policy = getattr(settings, "CONTENT_SECURITY_POLICY", "")
        if policy:
            response["Content-Security-Policy"] = policy.replace("{nonce}", nonce)
        return response
