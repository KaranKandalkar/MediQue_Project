from rest_framework import viewsets
from .models import QueueToken, Consultation
from .serializers import QueueTokenSerializer, ConsultationSerializer
from rest_framework.permissions import IsAuthenticated


class QueueTokenViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = QueueToken.objects.all().order_by('-token_date', '-token_number')
    serializer_class = QueueTokenSerializer
    permission_classes = [IsAuthenticated]


class ConsultationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Consultation.objects.all().order_by('-start_time')
    serializer_class = ConsultationSerializer
    permission_classes = [IsAuthenticated]
