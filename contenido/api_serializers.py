from rest_framework import serializers
from urllib.parse import urlparse

from .models import (
    Medio,
    Opcion,
    Perfil,
    Pregunta,
    RegistroRespuesta,
    TipoAmenaza,
)


class PerfilCuestionarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Perfil
        fields = ('id', 'nombre', 'slug', 'descripcion')


class OpcionCuestionarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Opcion
        fields = ('id', 'texto', 'orden')


class PreguntaCuestionarioSerializer(serializers.ModelSerializer):
    tipo_amenaza = serializers.CharField(source='tipo_amenaza.nombre', read_only=True)
    medio = serializers.CharField(source='medio.nombre', read_only=True)
    opciones = OpcionCuestionarioSerializer(many=True, read_only=True)

    class Meta:
        model = Pregunta
        fields = (
            'id',
            'tipo_amenaza',
            'medio',
            'enunciado',
            'mensaje_simulado',
            'puntos',
            'opciones',
        )


class EnviarRespuestaSerializer(serializers.Serializer):
    opcion = serializers.PrimaryKeyRelatedField(queryset=Opcion.objects.all())

    def validate_opcion(self, opcion):
        pregunta = self.context['pregunta']
        if opcion.pregunta_id != pregunta.pk:
            raise serializers.ValidationError(
                'La opción seleccionada no pertenece a esta pregunta.'
            )
        return opcion

    def create(self, validated_data):
        return RegistroRespuesta.objects.create(
            usuario=self.context['request'].user,
            pregunta=self.context['pregunta'],
            **validated_data,
        )


class HistorialRespuestaSerializer(serializers.ModelSerializer):
    pregunta_id = serializers.IntegerField(read_only=True)
    pregunta_enunciado = serializers.CharField(source='pregunta.enunciado', read_only=True)
    opcion_id = serializers.IntegerField(read_only=True)
    opcion_texto = serializers.CharField(source='opcion.texto', read_only=True)
    correcta = serializers.BooleanField(source='opcion.es_correcta', read_only=True)

    class Meta:
        model = RegistroRespuesta
        fields = (
            'id',
            'pregunta_id',
            'pregunta_enunciado',
            'opcion_id',
            'opcion_texto',
            'correcta',
            'fecha_respuesta',
        )


class PerfilAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Perfil
        fields = '__all__'


class TipoAmenazaAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoAmenaza
        fields = '__all__'


class MedioAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medio
        fields = '__all__'


class PreguntaAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pregunta
        fields = '__all__'


class OpcionAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Opcion
        fields = '__all__'

    def validate(self, attrs):
        attrs = super().validate(attrs)
        pregunta = attrs.get(
            'pregunta',
            self.instance.pregunta if self.instance else None,
        )
        es_correcta = attrs.get(
            'es_correcta',
            self.instance.es_correcta if self.instance else False,
        )

        if pregunta:
            opciones = Opcion.objects.filter(pregunta=pregunta)
            if self.instance:
                opciones = opciones.exclude(pk=self.instance.pk)

            if opciones.count() >= 3:
                raise serializers.ValidationError(
                    {'pregunta': 'Esta pregunta ya tiene tres alternativas.'}
                )

            if es_correcta and opciones.filter(es_correcta=True).exists():
                raise serializers.ValidationError(
                    {'es_correcta': 'Esta pregunta ya tiene una respuesta correcta.'}
                )

        return attrs


class AnalisisURLSerializer(serializers.Serializer):
    url = serializers.URLField(max_length=2048)

    def validate_url(self, url):
        partes = urlparse(url)

        if partes.scheme not in ['http', 'https']:
            raise serializers.ValidationError('Debes ingresar una URL válida.')

        if not partes.hostname:
            raise serializers.ValidationError('Debes ingresar una URL válida.')

        if partes.username or partes.password:
            raise serializers.ValidationError('No se permiten URLs con credenciales.')

        return url