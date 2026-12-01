import base64
from datetime import date, timedelta

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from OffresApp.models import Offre
from VehiculesApp.models import Vehicule


class TransConnectAPISecurityTests(APITestCase):
    def setUp(self):
        self.chargeur_a = self.create_user('chargeur-a', 'chargeur')
        self.chargeur_b = self.create_user('chargeur-b', 'chargeur')
        self.transporteur_a = self.create_user(
            'transporteur-a',
            'transporteur',
        )
        self.transporteur_b = self.create_user(
            'transporteur-b',
            'transporteur',
        )
        self.admin = self.create_user('admin-a', 'admin')

        self.entreprise_chargeur_a = self.create_entreprise(
            self.chargeur_a,
            'Chargeur A',
            'chargeur',
            '1000001ANM001',
        )
        self.entreprise_chargeur_b = self.create_entreprise(
            self.chargeur_b,
            'Chargeur B',
            'chargeur',
            '1000002ANM001',
        )
        self.entreprise_transporteur_a = self.create_entreprise(
            self.transporteur_a,
            'Transporteur A',
            'transporteur',
            '1000003ANM001',
        )
        self.entreprise_transporteur_b = self.create_entreprise(
            self.transporteur_b,
            'Transporteur B',
            'transporteur',
            '1000004ANM001',
        )

        self.expedition_a = self.create_expedition(
            self.entreprise_chargeur_a,
            'Tunis',
        )
        self.expedition_b = self.create_expedition(
            self.entreprise_chargeur_b,
            'Sfax',
        )
        self.vehicule_a = self.create_vehicule(
            self.entreprise_transporteur_a,
            'API-A-001',
        )
        self.vehicule_b = self.create_vehicule(
            self.entreprise_transporteur_b,
            'API-B-001',
        )
        self.offre_a = self.create_offre(
            self.entreprise_transporteur_a,
            self.expedition_a,
            self.vehicule_a,
        )
        self.offre_b = self.create_offre(
            self.entreprise_transporteur_b,
            self.expedition_a,
            self.vehicule_b,
            prix='200.00',
        )
        self.offre_c = self.create_offre(
            self.entreprise_transporteur_b,
            self.expedition_b,
            self.vehicule_b,
            prix='300.00',
        )

    @staticmethod
    def create_user(username, role):
        return Utilisateur.objects.create_user(
            username=username,
            email=f'{username}@gmail.com',
            telephone='12345678',
            password='test-password',
            role=role,
        )

    @staticmethod
    def create_entreprise(user, name, kind, fiscal_id):
        return Entreprise.objects.create(
            raison_sociale=name,
            matricule_fiscale=fiscal_id,
            type_entreprise=kind,
            adresse='Adresse de test suffisamment longue',
            utilisateur=user,
        )

    @staticmethod
    def create_expedition(entreprise, ville_depart):
        return Expedition.objects.create(
            ville_depart=ville_depart,
            ville_arrivee='Tunis',
            date_souhaitee=date.today() + timedelta(days=7),
            poids_kg='1000',
            description='Marchandise de test API',
            entreprise=entreprise,
        )

    @staticmethod
    def create_vehicule(entreprise, immatriculation):
        return Vehicule.objects.create(
            immatriculation=immatriculation,
            type_vehicule='camionnette',
            capacite_kg=1500,
            disponible=True,
            entreprise=entreprise,
        )

    @staticmethod
    def create_offre(transporteur, expedition, vehicule, prix='100.00'):
        return Offre.objects.create(
            prix=prix,
            delai_jours=3,
            transporteur=transporteur,
            expedition=expedition,
            vehicule=vehicule,
        )

    def test_api_requires_authentication_and_rejects_invalid_tokens(self):
        for endpoint in (
            '/api/expeditions/',
            '/api/offres/',
            '/api/vehicules/',
            '/api/entreprises/',
        ):
            with self.subTest(endpoint=endpoint):
                self.assertEqual(
                    self.client.get(endpoint).status_code,
                    status.HTTP_401_UNAUTHORIZED,
                )

        self.client.credentials(HTTP_AUTHORIZATION='Token abc')
        response = self.client.get('/api/expeditions/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_drf_token_and_jwt_authenticate_the_custom_user_primary_key(self):
        token_response = self.client.post(
            '/api/auth/token/',
            {
                'username': self.chargeur_a.username,
                'password': 'test-password',
            },
        )
        self.assertEqual(token_response.status_code, status.HTTP_200_OK)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token_response.data['token']}",
        )
        self.assertEqual(
            self.client.get('/api/expeditions/').status_code,
            status.HTTP_200_OK,
        )

        self.client.credentials()
        jwt_response = self.client.post(
            '/api/auth/jwt/',
            {
                'username': self.chargeur_a.username,
                'password': 'test-password',
            },
        )
        self.assertEqual(jwt_response.status_code, status.HTTP_200_OK)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {jwt_response.data['access']}",
        )
        self.assertEqual(
            self.client.get('/api/expeditions/').status_code,
            status.HTTP_200_OK,
        )

        refresh_response = self.client.post(
            '/api/auth/jwt/refresh/',
            {'refresh': jwt_response.data['refresh']},
        )
        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn('access', refresh_response.data)

    def test_basic_and_session_authentication_work(self):
        credentials = base64.b64encode(
            b'chargeur-a:test-password',
        ).decode('ascii')
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Basic {credentials}',
        )
        self.assertEqual(
            self.client.get('/api/expeditions/').status_code,
            status.HTTP_200_OK,
        )

        self.client.credentials()
        self.assertTrue(
            self.client.login(
                username=self.chargeur_a.username,
                password='test-password',
            )
        )
        self.assertEqual(
            self.client.get('/api/expeditions/').status_code,
            status.HTTP_200_OK,
        )

    def test_expedition_creation_and_ownership_permissions(self):
        payload = {
            'ville_depart': 'Sousse',
            'ville_arrivee': 'Tunis',
            'date_souhaitee': (date.today() + timedelta(days=10)).isoformat(),
            'poids_kg': '500.00',
            'description': 'Nouvelle expédition',
            'entreprise': self.entreprise_chargeur_b.pk,
            'statut': 'annulee',
        }

        self.client.force_authenticate(user=self.transporteur_a)
        self.assertEqual(
            self.client.post('/api/expeditions/', payload).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.chargeur_a)
        created = self.client.post('/api/expeditions/', payload)
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            created.data['entreprise'],
            self.entreprise_chargeur_a.pk,
        )
        self.assertEqual(created.data['statut'], 'publiee')

        update_url = f'/api/expeditions/{self.expedition_b.pk}/'
        self.assertEqual(
            self.client.patch(
                update_url,
                {'ville_depart': 'Gabès'},
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )
        own_update = self.client.patch(
            f'/api/expeditions/{self.expedition_a.pk}/',
            {
                'ville_depart': 'Monastir',
                'statut': 'livree',
            },
        )
        self.assertEqual(own_update.status_code, status.HTTP_200_OK)
        self.expedition_a.refresh_from_db()
        self.assertEqual(self.expedition_a.ville_depart, 'Monastir')
        self.assertEqual(self.expedition_a.statut, 'publiee')

        self.assertEqual(
            self.client.delete(
                f'/api/expeditions/{self.expedition_a.pk}/',
            ).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.client.force_authenticate(user=self.transporteur_b)
        self.assertEqual(
            self.client.delete(update_url).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(
            self.client.delete(update_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_expeditions_are_scoped_by_role(self):
        unpublished_expedition = self.create_expedition(
            self.entreprise_chargeur_a,
            'Kairouan',
        )
        unpublished_expedition.statut = 'annulee'
        unpublished_expedition.save()

        self.client.force_authenticate(user=self.chargeur_b)
        response = self.client.get('/api/expeditions/')
        self.assertEqual(
            {item['id'] for item in response.data},
            {self.expedition_b.pk},
        )
        self.assertEqual(
            self.client.get(
                f'/api/expeditions/{self.expedition_a.pk}/',
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.client.force_authenticate(user=self.transporteur_a)
        response = self.client.get('/api/expeditions/')
        self.assertEqual(
            {item['id'] for item in response.data},
            {self.expedition_a.pk, self.expedition_b.pk},
        )
        self.assertNotIn(
            unpublished_expedition.pk,
            {item['id'] for item in response.data},
        )

        self.client.force_authenticate(user=self.admin)
        response = self.client.get('/api/expeditions/')
        self.assertEqual(
            {item['id'] for item in response.data},
            {
                self.expedition_a.pk,
                self.expedition_b.pk,
                unpublished_expedition.pk,
            },
        )

    def test_vehicle_creation_and_owner_permissions(self):
        payload = {
            'immatriculation': 'API-N-001',
            'type_vehicule': 'camionnette',
            'capacite_kg': 1200,
            'disponible': True,
            'entreprise': self.entreprise_transporteur_b.pk,
        }
        self.client.force_authenticate(user=self.transporteur_b)
        response = self.client.get('/api/vehicules/')
        self.assertEqual(
            {item['id'] for item in response.data},
            {self.vehicule_b.pk},
        )
        self.assertEqual(
            self.client.get(
                f'/api/vehicules/{self.vehicule_a.pk}/',
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.client.force_authenticate(user=self.chargeur_a)
        response = self.client.get('/api/vehicules/')
        self.assertEqual(
            {item['id'] for item in response.data},
            {self.vehicule_a.pk, self.vehicule_b.pk},
        )

        self.client.force_authenticate(user=self.chargeur_a)
        self.assertEqual(
            self.client.post('/api/vehicules/', payload).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.transporteur_a)
        created = self.client.post('/api/vehicules/', payload)
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            created.data['entreprise'],
            self.entreprise_transporteur_a.pk,
        )
        self.assertEqual(
            self.client.patch(
                f'/api/vehicules/{self.vehicule_b.pk}/',
                {'disponible': False},
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.client.force_authenticate(user=self.admin)
        response = self.client.get('/api/vehicules/')
        self.assertEqual(
            {item['id'] for item in response.data},
            {self.vehicule_a.pk, self.vehicule_b.pk, created.data['id']},
        )
        self.assertEqual(
            self.client.delete(
                f'/api/vehicules/{self.vehicule_a.pk}/',
            ).status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_offer_creation_filters_visibility_and_protects_competitor_prices(self):
        payload = {
            'prix': '150.00',
            'delai_jours': 4,
            'transporteur': self.entreprise_transporteur_b.pk,
            'expedition': self.expedition_b.pk,
            'vehicule': self.vehicule_b.pk,
            'statut': 'acceptee',
        }
        self.client.force_authenticate(user=self.chargeur_a)
        self.assertEqual(
            self.client.post('/api/offres/', payload).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.transporteur_a)
        invalid_vehicle = self.client.post('/api/offres/', payload)
        self.assertEqual(
            invalid_vehicle.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        payload['vehicule'] = self.vehicule_a.pk
        created = self.client.post('/api/offres/', payload)
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            created.data['transporteur'],
            self.entreprise_transporteur_a.pk,
        )
        self.assertEqual(created.data['statut'], 'proposee')

        carrier_offers = self.client.get('/api/offres/')
        self.assertEqual(carrier_offers.status_code, status.HTTP_200_OK)
        self.assertEqual(
            {item['id'] for item in carrier_offers.data},
            {self.offre_a.pk, created.data['id']},
        )
        self.assertEqual(
            self.client.patch(
                f'/api/offres/{self.offre_b.pk}/',
                {'prix': '999.00'},
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.client.force_authenticate(user=self.chargeur_a)
        shipper_offers = self.client.get('/api/offres/')
        self.assertEqual(
            {item['id'] for item in shipper_offers.data},
            {self.offre_a.pk, self.offre_b.pk},
        )
        self.assertEqual(
            self.client.get(
                f'/api/expeditions/{self.expedition_a.pk}/offres/',
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.get(
                f'/api/expeditions/{self.expedition_b.pk}/offres/',
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.client.force_authenticate(user=self.transporteur_a)
        self.assertEqual(
            self.client.get(
                f'/api/expeditions/{self.expedition_a.pk}/offres/',
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.admin)
        admin_offers = self.client.get('/api/offres/')
        self.assertEqual(
            {item['id'] for item in admin_offers.data},
            {
                self.offre_a.pk,
                self.offre_b.pk,
                self.offre_c.pk,
                created.data['id'],
            },
        )

    def test_enterprises_are_authenticated_read_only_resources(self):
        self.client.force_authenticate(user=self.chargeur_a)
        response = self.client.get('/api/entreprises/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            {item['id'] for item in response.data},
            {
                self.entreprise_chargeur_a.pk,
                self.entreprise_transporteur_a.pk,
                self.entreprise_transporteur_b.pk,
            },
        )
        self.assertEqual(
            self.client.post(
                '/api/entreprises/',
                {'raison_sociale': 'Ajout interdit'},
            ).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        self.client.force_authenticate(user=self.transporteur_a)
        response = self.client.get('/api/entreprises/')
        self.assertEqual(
            {item['id'] for item in response.data},
            {self.entreprise_transporteur_a.pk},
        )

        self.client.force_authenticate(user=self.admin)
        response = self.client.get('/api/entreprises/')
        self.assertEqual(len(response.data), 4)
