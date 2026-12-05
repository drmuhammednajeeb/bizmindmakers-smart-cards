from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import TenantMembershipPermission
from .serializers import TenantSummarySerializer


class TenantDetailView(APIView):
    permission_classes = [TenantMembershipPermission]

    def get(self, request, tenant_slug):
        membership = self.tenant_membership
        serializer = TenantSummarySerializer(
            membership.tenant,
            context={"membership": membership},
        )
        return Response(serializer.data)
