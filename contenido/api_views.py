from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .api_serializers import (
    EnviarRespuestaSerializer,
    HistorialRespuestaSerializer,
    MedioAdminSerializer,
    OpcionAdminSerializer,
    PerfilAdminSerializer,
    PerfilCuestionarioSerializer,
    PreguntaAdminSerializer,
    PreguntaCuestionarioSerializer,
    TipoAmenazaAdminSerializer,
)
from .models import Medio, Opcion, Perfil, Pregunta, RegistroRespuesta, TipoAmenaza


class APIAutenticadaMixin:
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)


class PerfilesCuestionarioAPIView(APIAutenticadaMixin, generics.ListAPIView):
    serializer_class = PerfilCuestionarioSerializer

    def get_queryset(self):
        return Perfil.objects.filter(activo=True).order_by('nombre')


class PreguntasPerfilAPIView(APIAutenticadaMixin, generics.ListAPIView):
    serializer_class = PreguntaCuestionarioSerializer

    def get_queryset(self):
        perfil = get_object_or_404(
            Perfil,
            slug=self.kwargs['slug'],
            activo=True,
        )
        return (
            Pregunta.objects.filter(perfil=perfil, activa=True)
            .annotate(
                total_opciones=Count('opciones'),
                respuestas_correctas=Count(
                    'opciones',
                    filter=Q(opciones__es_correcta=True),
                ),
            )
            .filter(total_opciones=3, respuestas_correctas=1)
            .select_related('tipo_amenaza', 'medio')
            .prefetch_related('opciones')
        )


class EnviarRespuestaAPIView(APIAutenticadaMixin, APIView):
    def post(self, request, pk):
        pregunta = get_object_or_404(Pregunta, pk=pk, activa=True)
        serializer = EnviarRespuestaSerializer(
            data=request.data,
            context={'pregunta': pregunta, 'request': request},
        )
        serializer.is_valid(raise_exception=True)
        registro = serializer.save()

        return Response(
            {
                'id': registro.pk,
                'pregunta_id': registro.pregunta_id,
                'opcion_id': registro.opcion_id,
                'correcta': registro.opcion.es_correcta,
                'retroalimentacion': registro.opcion.retroalimentacion,
                'fecha_respuesta': registro.fecha_respuesta,
            },
            status=status.HTTP_201_CREATED,
        )


class HistorialRespuestasAPIView(APIAutenticadaMixin, generics.ListAPIView):
    serializer_class = HistorialRespuestaSerializer

    def get_queryset(self):
        return (
            RegistroRespuesta.objects.filter(usuario=self.request.user)
            .select_related('pregunta', 'opcion')
            .order_by('-fecha_respuesta')
        )


class StaffViewSet(viewsets.ModelViewSet):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAdminUser,)


class PerfilAdminViewSet(StaffViewSet):
    queryset = Perfil.objects.all()
    serializer_class = PerfilAdminSerializer


class TipoAmenazaAdminViewSet(StaffViewSet):
    queryset = TipoAmenaza.objects.all()
    serializer_class = TipoAmenazaAdminSerializer


class MedioAdminViewSet(StaffViewSet):
    queryset = Medio.objects.all()
    serializer_class = MedioAdminSerializer


class PreguntaAdminViewSet(StaffViewSet):
    queryset = Pregunta.objects.all()
    serializer_class = PreguntaAdminSerializer


class OpcionAdminViewSet(StaffViewSet):
    queryset = Opcion.objects.all()
    serializer_class = OpcionAdminSerializer
