from django.test import TestCase
from django.urls import reverse

from .models import Utilisateur


class AuthenticationViewTests(TestCase):
    def test_inscription_creates_user_logs_in_and_redirects_to_company(self):
        response = self.client.post(
            reverse('inscription'),
            {
                'username': 'nouveau',
                'email': 'nouveau@gmail.com',
                'telephone': '12345678',
                'password1': 'MotDePasse-2026',
                'password2': 'MotDePasse-2026',
            },
        )

        self.assertRedirects(response, reverse('entreprises:ajouter'))
        utilisateur = Utilisateur.objects.get(username='nouveau')
        self.assertTrue(utilisateur.check_password('MotDePasse-2026'))
        self.assertEqual(
            self.client.session['_auth_user_id'],
            str(utilisateur.pk),
        )
