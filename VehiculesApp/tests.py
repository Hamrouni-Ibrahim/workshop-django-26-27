from django.test import TestCase
from django.urls import reverse

from EntrepriseApp.models import Entreprise, Utilisateur
from .models import Vehicule


class VehiculeViewTests(TestCase):
    def setUp(self):
        self.user = Utilisateur.objects.create_user(
            username='transporteur',
            email='transporteur@gmail.com',
            telephone='12345678',
            password='test-password',
        )
        self.transporteur = Entreprise.objects.create(
            raison_sociale='Transporteur Test',
            matricule_fiscale='1234567ANM001',
            type_entreprise='transporteur',
            adresse='Adresse de test suffisamment longue',
            utilisateur=self.user,
        )
        self.client.login(username='transporteur', password='test-password')

    def create_vehicule(self, immatriculation='TEST-001'):
        return Vehicule.objects.create(
            immatriculation=immatriculation,
            type_vehicule='camionnette',
            capacite_kg=1000,
            disponible=True,
            entreprise=self.transporteur,
        )

    def test_create_assigns_company_and_excludes_company_field(self):
        url = reverse('vehicules:create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('entreprise', response.context['form'].fields)

        response = self.client.post(
            url,
            {
                'immatriculation': 'TEST-002',
                'type_vehicule': 'camionnette',
                'capacite_kg': 1200,
                'disponible': 'on',
            },
        )
        self.assertEqual(response.status_code, 302)
        vehicule = Vehicule.objects.get(immatriculation='TEST-002')
        self.assertEqual(vehicule.entreprise, self.transporteur)

    def test_update_does_not_change_company(self):
        vehicule = self.create_vehicule()
        response = self.client.post(
            reverse('vehicules:update', kwargs={'pk': vehicule.pk}),
            {
                'immatriculation': 'TEST-003',
                'type_vehicule': 'fourgon',
                'capacite_kg': 1800,
                'disponible': 'on',
                'entreprise': 9999,
            },
        )
        self.assertEqual(response.status_code, 302)
        vehicule.refresh_from_db()
        self.assertEqual(vehicule.entreprise, self.transporteur)
        self.assertEqual(vehicule.immatriculation, 'TEST-003')

    def test_list_detail_and_create_selector_render(self):
        vehicule = self.create_vehicule()
        self.assertEqual(self.client.get(reverse('vehicules:list')).status_code, 200)
        detail = self.client.get(
            reverse('vehicules:detail', kwargs={'pk': vehicule.pk}),
        )
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, vehicule.immatriculation)
        self.assertEqual(self.client.get(reverse('vehicules:create')).status_code, 200)

    def test_delete_requires_confirmation_post(self):
        vehicule = self.create_vehicule()
        url = reverse('vehicules:delete', kwargs={'pk': vehicule.pk})
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Vehicule.objects.filter(pk=vehicule.pk).exists())
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Vehicule.objects.filter(pk=vehicule.pk).exists())

    def test_user_cannot_update_or_delete_another_company_vehicle(self):
        vehicule = self.create_vehicule()
        other_user = Utilisateur.objects.create_user(
            username='other-transporter',
            email='other-transporter@gmail.com',
            telephone='87654321',
            password='test-password',
        )
        other_company = Entreprise.objects.create(
            raison_sociale='Autre transporteur',
            matricule_fiscale='7654321ANM001',
            type_entreprise='transporteur',
            adresse='Adresse suffisante pour autre transporteur',
            utilisateur=other_user,
        )
        vehicule.entreprise = other_company
        vehicule.save()

        update = reverse('vehicules:update', kwargs={'pk': vehicule.pk})
        delete = reverse('vehicules:delete', kwargs={'pk': vehicule.pk})
        self.assertEqual(self.client.get(update).status_code, 404)
        self.assertEqual(self.client.get(delete).status_code, 404)
