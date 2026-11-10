from django.test import TestCase
from django.urls import reverse

from EntrepriseApp.models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import Vehicule
from .models import Offre


class OffreViewTests(TestCase):
    def setUp(self):
        carrier_user = Utilisateur.objects.create_user(
            username='offre-carrier',
            email='offre-carrier@gmail.com',
            telephone='12345678',
            password='test-password',
        )
        self.transporteur = Entreprise.objects.create(
            raison_sociale='Transporteur Offre',
            matricule_fiscale='1234567ANM001',
            type_entreprise='transporteur',
            adresse='Adresse de test suffisamment longue',
            utilisateur=carrier_user,
        )
        other_user = Utilisateur.objects.create_user(
            username='other-carrier',
            email='other-carrier@gmail.com',
            telephone='87654321',
            password='test-password',
        )
        self.autre_transporteur = Entreprise.objects.create(
            raison_sociale='Autre transporteur',
            matricule_fiscale='7654321ANM001',
            type_entreprise='transporteur',
            adresse='Autre adresse suffisamment longue',
            utilisateur=other_user,
        )
        shipper_user = Utilisateur.objects.create_user(
            username='offre-shipper',
            email='offre-shipper@gmail.com',
            telephone='11223344',
            password='test-password',
        )
        self.chargeur = Entreprise.objects.create(
            raison_sociale='Chargeur Offre',
            matricule_fiscale='1122334ANM001',
            type_entreprise='chargeur',
            adresse='Adresse de chargeur suffisamment longue',
            utilisateur=shipper_user,
        )
        self.expedition = Expedition.objects.create(
            ville_depart='Tunis',
            ville_arrivee='Sousse',
            date_souhaitee='2030-01-01',
            poids_kg='1000',
            description='Marchandise de test',
            entreprise=self.chargeur,
        )
        self.vehicule = Vehicule.objects.create(
            immatriculation='OFFRE-001',
            type_vehicule='camionnette',
            capacite_kg=1500,
            disponible=True,
            entreprise=self.transporteur,
        )

    def create_offre(self):
        return Offre.objects.create(
            prix='100.00',
            delai_jours=2,
            transporteur=self.transporteur,
            expedition=self.expedition,
            vehicule=self.vehicule,
        )

    def test_create_assigns_transporteur_and_hides_sensitive_fields(self):
        url = reverse(
            'offres:ajouter-pour-transporteur',
            kwargs={'entreprise_id': self.transporteur.pk},
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('transporteur', response.context['form'].fields)
        self.assertNotIn('statut', response.context['form'].fields)
        self.assertNotIn('date_proposition', response.context['form'].fields)

        response = self.client.post(
            url,
            {
                'expedition': self.expedition.pk,
                'vehicule': self.vehicule.pk,
                'prix': '125.00',
                'delai_jours': 3,
                'transporteur': self.autre_transporteur.pk,
                'statut': 'acceptee',
            },
        )
        self.assertEqual(response.status_code, 302)
        offre = Offre.objects.get()
        self.assertEqual(offre.transporteur, self.transporteur)
        self.assertEqual(offre.statut, 'proposee')

    def test_create_reports_model_validation_errors_as_form_errors(self):
        self.create_offre()
        url = reverse(
            'offres:ajouter-pour-transporteur',
            kwargs={'entreprise_id': self.transporteur.pk},
        )
        response = self.client.post(
            url,
            {
                'expedition': self.expedition.pk,
                'vehicule': self.vehicule.pk,
                'prix': '125.00',
                'delai_jours': 3,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].non_field_errors())
        self.assertEqual(Offre.objects.count(), 1)

    def test_offer_list_detail_and_transporteur_selector_render(self):
        offre = self.create_offre()
        self.assertEqual(self.client.get(reverse('offres:liste')).status_code, 200)
        detail = self.client.get(
            reverse('offres:detail', kwargs={'pk': offre.pk}),
        )
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, offre.expedition.reference)
        self.assertEqual(self.client.get(reverse('offres:ajouter')).status_code, 200)

    def test_offer_update_does_not_change_transporteur_or_status(self):
        offre = self.create_offre()
        response = self.client.post(
            reverse('offres:update', kwargs={'pk': offre.pk}),
            {
                'expedition': self.expedition.pk,
                'vehicule': self.vehicule.pk,
                'prix': '150.00',
                'delai_jours': 4,
                'transporteur': self.autre_transporteur.pk,
                'statut': 'acceptee',
            },
        )
        self.assertEqual(response.status_code, 302)
        offre.refresh_from_db()
        self.assertEqual(offre.transporteur, self.transporteur)
        self.assertEqual(offre.statut, 'proposee')
        self.assertEqual(str(offre.prix), '150.00')

    def test_offer_delete_uses_post_confirmation(self):
        offre = self.create_offre()
        url = reverse('offres:delete', kwargs={'pk': offre.pk})
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Offre.objects.filter(pk=offre.pk).exists())
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertFalse(Offre.objects.filter(pk=offre.pk).exists())
