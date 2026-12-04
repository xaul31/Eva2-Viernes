from django.urls import path
from rest_framework.routers import DefaultRouter


from .api_views import (
    EnviarRespuestaAPIView,
    HistorialRespuestasAPIView,
    MedioAdminViewSet,
    OpcionAdminViewSet,
    PerfilAdminViewSet,
    PerfilesCuestionarioAPIView,
    PreguntaAdminViewSet,
    PreguntasPerfilAPIView,
    TipoAmenazaAdminViewSet,
    AnalisisURLAPIView,
    ConsultarAnalisisAPIView,
)

app_name = 'contenido_api'

router = DefaultRouter()
router.register('admin/perfiles', PerfilAdminViewSet, basename='admin-perfiles')
router.register('admin/amenazas', TipoAmenazaAdminViewSet, basename='admin-amenazas')
router.register('admin/medios', MedioAdminViewSet, basename='admin-medios')
router.register('admin/preguntas', PreguntaAdminViewSet, basename='admin-preguntas')
router.register('admin/opciones', OpcionAdminViewSet, basename='admin-opciones')

urlpatterns = [
    path('perfiles/', PerfilesCuestionarioAPIView.as_view(), name='perfiles'),
    path(
        'perfiles/<slug:slug>/preguntas/',
        PreguntasPerfilAPIView.as_view(),
        name='preguntas-perfil',
    ),
    path('analizador/', AnalisisURLAPIView.as_view(), name='analizador'),
    path('analizador/<str:analysis_id>/', ConsultarAnalisisAPIView.as_view(), name='consultar-analisis'),
    path(
        'preguntas/<int:pk>/responder/',
        EnviarRespuestaAPIView.as_view(),
        name='responder-pregunta',
    ),
    path('historial/', HistorialRespuestasAPIView.as_view(), name='historial'),
] + router.urls
