from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Medio, Opcion, Perfil, Pregunta, RegistroRespuesta, TipoAmenaza


class CiberDuoAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='estudiante', password='clave-segura')
        self.profile = Perfil.objects.create(
            nombre='Estudiante',
            slug='estudiante',
            descripcion='Perfil de prueba',
            activo=True,
        )
        self.threat = TipoAmenaza.objects.create(
            nombre='Phishing',
            descripcion='Amenaza de prueba',
        )
        self.medium = Medio.objects.create(nombre='Correo', orden=1)

    def crear_pregunta(
        self,
        enunciado='Pregunta de prueba',
        activa=True,
        total_opciones=3,
        respuestas_correctas=1,
    ):
        pregunta = Pregunta.objects.create(
            perfil=self.profile,
            tipo_amenaza=self.threat,
            medio=self.medium,
            enunciado=enunciado,
            mensaje_simulado='Mensaje simulado',
            explicacion='Explicación interna',
            puntos=10,
            activa=activa,
        )
        opciones = [
            Opcion.objects.create(
                pregunta=pregunta,
                texto=f'Opción {indice}',
                es_correcta=(indice <= respuestas_correctas),
                retroalimentacion=f'Retroalimentación {indice}',
                orden=indice,
            )
            for indice in range(1, total_opciones + 1)
        ]
        return pregunta, opciones

    def test_perfiles_requires_login_and_lists_only_active_profiles(self):
        Perfil.objects.create(
            nombre='Inactivo',
            slug='inactivo',
            activo=False,
        )
        response = self.client.get('/api/v1/perfiles/')
        self.assertEqual(response.status_code, 403)

        self.client.force_authenticate(self.user)
        response = self.client.get('/api/v1/perfiles/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['slug'] for item in response.data], ['estudiante'])

    def test_question_list_preserves_quiz_filter_and_hides_answer_details(self):
        pregunta, _ = self.crear_pregunta()
        self.crear_pregunta(
            enunciado='Pregunta incompleta',
            total_opciones=2,
        )
        self.crear_pregunta(
            enunciado='Pregunta con varias respuestas correctas',
            respuestas_correctas=2,
        )
        self.crear_pregunta(
            enunciado='Pregunta inactiva',
            activa=False,
        )
        self.client.force_authenticate(self.user)

        response = self.client.get(
            f'/api/v1/perfiles/{self.profile.slug}/preguntas/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        item = response.data[0]
        self.assertEqual(item['id'], pregunta.pk)
        self.assertEqual(len(item['opciones']), 3)
        self.assertIn('mensaje_simulado', item)
        self.assertNotIn('explicacion', item)
        self.assertNotIn('es_correcta', item['opciones'][0])
        self.assertNotIn('retroalimentacion', item['opciones'][0])

    def test_answer_is_saved_and_history_is_scoped_to_logged_in_user(self):
        pregunta, opciones = self.crear_pregunta()
        self.client.force_authenticate(self.user)

        response = self.client.post(
            f'/api/v1/preguntas/{pregunta.pk}/responder/',
            {'opcion': opciones[0].pk},
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['correcta'])
        self.assertEqual(RegistroRespuesta.objects.count(), 1)
        registro = RegistroRespuesta.objects.get()
        self.assertEqual(registro.usuario, self.user)
        self.assertEqual(registro.pregunta, pregunta)

        history_response = self.client.get('/api/v1/historial/')
        self.assertEqual(history_response.status_code, 200)
        self.assertEqual(len(history_response.data), 1)
        self.assertEqual(history_response.data[0]['opcion_id'], opciones[0].pk)

        another_user = User.objects.create_user(
            username='otra-estudiante',
            password='clave-segura',
        )
        self.client.force_authenticate(another_user)
        private_history_response = self.client.get('/api/v1/historial/')
        self.assertEqual(private_history_response.status_code, 200)
        self.assertEqual(private_history_response.data, [])

    def test_answer_rejects_option_from_another_question(self):
        pregunta, _ = self.crear_pregunta()
        otra_pregunta, opciones_otra_pregunta = self.crear_pregunta(
            enunciado='Otra pregunta'
        )
        self.client.force_authenticate(self.user)

        response = self.client.post(
            f'/api/v1/preguntas/{pregunta.pk}/responder/',
            {'opcion': opciones_otra_pregunta[0].pk},
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(RegistroRespuesta.objects.count(), 0)
        self.assertNotEqual(pregunta, otra_pregunta)

    def test_staff_crud_is_restricted_to_staff_users(self):
        self.client.force_authenticate(self.user)
        denied_response = self.client.get('/api/v1/admin/perfiles/')
        self.assertEqual(denied_response.status_code, 403)

        staff_user = User.objects.create_user(
            username='administrador',
            password='clave-segura',
            is_staff=True,
        )
        self.client.force_authenticate(staff_user)
        allowed_response = self.client.get('/api/v1/admin/perfiles/')
        self.assertEqual(allowed_response.status_code, 200)
        self.assertEqual(len(allowed_response.data), 1)

        created_response = self.client.post(
            '/api/v1/admin/perfiles/',
            {
                'nombre': 'Administrador',
                'slug': 'administrador',
                'descripcion': 'Perfil creado mediante API',
                'activo': True,
            },
            format='json',
        )
        self.assertEqual(created_response.status_code, 201)
        self.assertEqual(created_response.data['slug'], 'administrador')
