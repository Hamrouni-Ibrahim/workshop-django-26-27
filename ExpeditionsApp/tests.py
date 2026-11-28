from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse

from EntrepriseApp.models import Entreprise, Utilisateur
from .models import Expedition


class ExpeditionViewTests(TestCase):
    def setUp(self):
        self.user = Utilisateur.objects.create_user(
            username='chargeur',
            email='chargeur@gmail.com',
            telephone='12345678',
            password='test-password',
        )
        self.chargeur = Entreprise.objects.create(
            raison_sociale='Chargeur Test',
            matricule_fiscale='1234567ANM001',
            type_entreprise='chargeur',
            adresse='Adresse de test suffisamment longue',
            utilisateur=self.user,
        )
        self.expedition = Expedition.objects.create(
            ville_depart='Tunis',
            ville_arrivee='Sousse',
            date_souhaitee=date.today() + timedelta(days=5),
            poids_kg='1000',
            description='Marchandise de test',
            entreprise=self.chargeur,
        )
        self.client.login(username='chargeur', password='test-password')

    def test_list_and_detail_use_cbv_routes(self):
        response = self.client.get(reverse('expeditions:liste'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.expedition.reference)
        self.assertEqual(self.client.get(reverse('expeditions:create')).status_code, 200)

        response = self.client.get(
            reverse(
                'expeditions:detail',
                kwargs={'reference': self.expedition.reference},
            )
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['expedition'], self.expedition)

    def test_create_does_not_accept_company_or_status_from_post(self):
        other_user = Utilisateur.objects.create_user(
            username='other-chargeur',
            email='other-chargeur@gmail.com',
            telephone='87654321',
            password='test-password',
        )
        other_chargeur = Entreprise.objects.create(
            raison_sociale='Autre chargeur',
            matricule_fiscale='7654321ANM001',
            type_entreprise='chargeur',
            adresse='Autre adresse suffisamment longue',
            utilisateur=other_user,
        )
        response = self.client.post(
            reverse('expeditions:create'),
            {
                'ville_depart': 'Sfax',
                'ville_arrivee': 'Tunis',
                'date_souhaitee': (date.today() + timedelta(days=10)).isoformat(),
                'poids_kg': '500',
                'description': 'Nouvelle marchandise',
                'entreprise': other_chargeur.pk,
                'statut': 'annulee',
            },
        )
        self.assertEqual(response.status_code, 302)
        created = Expedition.objects.exclude(pk=self.expedition.pk).get()
        self.assertEqual(created.entreprise, self.chargeur)
        self.assertEqual(created.statut, 'publiee')

    def test_update_does_not_change_company_or_status(self):
        user = Utilisateur.objects.create_user(
            username='second-chargeur',
            email='second-chargeur@gmail.com',
            telephone='11223344',
            password='test-password',
        )
        other_chargeur = Entreprise.objects.create(
            raison_sociale='Second chargeur',
            matricule_fiscale='1122334ANM001',
            type_entreprise='chargeur',
            adresse='Une adresse suffisamment longue ici',
            utilisateur=user,
        )
        response = self.client.post(
            reverse(
                'expeditions:update',
                kwargs={'reference': self.expedition.reference},
            ),
            {
                'ville_depart': 'Bizerte',
                'ville_arrivee': 'Gabès',
                'date_souhaitee': (date.today() + timedelta(days=8)).isoformat(),
                'poids_kg': '1500',
                'description': 'Description modifiée',
                'entreprise': other_chargeur.pk,
                'statut': 'annulee',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.expedition.refresh_from_db()
        self.assertEqual(self.expedition.entreprise, self.chargeur)
        self.assertEqual(self.expedition.statut, 'publiee')

    def test_user_cannot_update_or_delete_another_company_expedition(self):
        other_user = Utilisateur.objects.create_user(
            username='other-owner',
            email='other-owner@gmail.com',
            telephone='87654321',
            password='test-password',
        )
        other_company = Entreprise.objects.create(
            raison_sociale='Autre chargeur',
            matricule_fiscale='7654321ANM001',
            type_entreprise='chargeur',
            adresse='Adresse suffisante pour autre chargeur',
            utilisateur=other_user,
        )
        self.expedition.entreprise = other_company
        self.expedition.save()

        update = reverse(
            'expeditions:update',
            kwargs={'reference': self.expedition.reference},
        )
        delete = reverse(
            'expeditions:delete',
            kwargs={'reference': self.expedition.reference},
        )
        self.assertEqual(self.client.get(update).status_code, 404)
        self.assertEqual(self.client.get(delete).status_code, 404)
