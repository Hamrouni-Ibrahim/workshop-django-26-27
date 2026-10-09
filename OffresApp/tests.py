from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from EntrepriseApp.models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from OffresApp.models import Offre
from VehiculesApp.models import Vehicule


class TransConnectRulesTest(TestCase):
	def setUp(self):
		self.charger = Entreprise.objects.create(
			raison_sociale='Chargeur Test',
			matricule_fiscale='1234567AAM000',
			type_entreprise='chargeur',
			adresse='12 rue des tests Tunis',
			utilisateur=self.make_user('charger', 'charger@gmail.com'),
		)
		self.transporteur = Entreprise.objects.create(
			raison_sociale='Transporteur Test',
			matricule_fiscale='1234568AAM000',
			type_entreprise='transporteur',
			adresse='14 rue des tests Tunis',
			utilisateur=self.make_user('transporteur', 'transporteur@gmail.com'),
		)
		self.other_transporteur = Entreprise.objects.create(
			raison_sociale='Autre Transporteur',
			matricule_fiscale='1234569AAM000',
			type_entreprise='transporteur',
			adresse='16 rue des tests Tunis',
			utilisateur=self.make_user('other', 'other@gmail.com'),
		)
		self.expedition = Expedition.objects.create(
			ville_depart='Tunis',
			ville_arrivee='Sousse',
			date_souhaitee='2026-11-01',
			poids_kg=Decimal('1000'),
			description='Expedition de test',
			entreprise=self.charger,
		)

	@staticmethod
	def make_user(username, email):
		return Utilisateur.objects.create_user(username=username, password='testpass', email=email)

	def make_vehicle(self, entreprise, registration, available=True, vehicle_type='camionnette'):
		return Vehicule.objects.create(
			immatriculation=registration,
			type_vehicule=vehicle_type,
			capacite_kg=1500,
			disponible=available,
			entreprise=entreprise,
		)

	def make_offer(self, transporteur, vehicle, status='proposee'):
		return Offre.objects.create(
			prix=Decimal('100.00'),
			delai_jours=3,
			statut=status,
			expedition=self.expedition,
			transporteur=transporteur,
			vehicule=vehicle,
		)

	def test_user_id_and_gmail_constraints(self):
		user = Utilisateur(username='format', email='format@gmail.com')
		self.assertRegex(user.user_id, r'^\d{2}user\d{2}$')
		invalid_user = Utilisateur(username='invalid', email='invalid@yahoo.com')
		with self.assertRaises(ValidationError):
			invalid_user.full_clean()

	def test_vehicle_requires_transporteur(self):
		vehicle = Vehicule(
			immatriculation='CHG-001',
			type_vehicule='camionnette',
			capacite_kg=1500,
			entreprise=self.charger,
		)
		with self.assertRaises(ValidationError):
			vehicle.full_clean()

	def test_expedition_requires_chargeur(self):
		expedition = Expedition(
			ville_depart='Tunis',
			ville_arrivee='Sfax',
			date_souhaitee='2026-11-01',
			poids_kg=Decimal('1000'),
			description='Expedition de test',
			entreprise=self.transporteur,
		)
		with self.assertRaises(ValidationError):
			expedition.full_clean()

	def test_offer_checks_vehicle_owner_availability_and_weight(self):
		unavailable = self.make_vehicle(self.transporteur, 'TR-001', available=False)
		offer = Offre(
			prix=Decimal('100.00'),
			delai_jours=3,
			expedition=self.expedition,
			transporteur=self.transporteur,
			vehicule=unavailable,
		)
		with self.assertRaises(ValidationError):
			offer.full_clean()

		other_vehicle = self.make_vehicle(self.other_transporteur, 'TR-002')
		offer.vehicule = other_vehicle
		with self.assertRaises(ValidationError):
			offer.full_clean()

		heavy_expedition = Expedition.objects.create(
			ville_depart='Tunis',
			ville_arrivee='Sfax',
			date_souhaitee='2026-11-01',
			poids_kg=Decimal('2000'),
			description='Expedition lourde',
			entreprise=self.charger,
		)
		compatible_check = Offre(
			prix=Decimal('100.00'),
			delai_jours=3,
			expedition=heavy_expedition,
			transporteur=self.transporteur,
			vehicule=self.make_vehicle(self.transporteur, 'TR-003'),
		)
		with self.assertRaises(ValidationError):
			compatible_check.full_clean()

	def test_only_published_expeditions_accept_new_offers(self):
		self.expedition.statut = 'attribuee'
		self.expedition.save(update_fields=['statut', 'updated_at'])
		offer = Offre(
			prix=Decimal('100.00'),
			delai_jours=3,
			expedition=self.expedition,
			transporteur=self.transporteur,
			vehicule=self.make_vehicle(self.transporteur, 'TR-004'),
		)
		with self.assertRaises(ValidationError):
			offer.full_clean()

	def test_one_active_proposal_per_transporteur_and_expedition(self):
		first = self.make_offer(self.transporteur, self.make_vehicle(self.transporteur, 'TR-005'))
		second = Offre(
			prix=Decimal('120.00'),
			delai_jours=4,
			expedition=self.expedition,
			transporteur=self.transporteur,
			vehicule=self.make_vehicle(self.transporteur, 'TR-006'),
		)
		self.assertIsNotNone(first)
		with self.assertRaises(ValidationError):
			second.full_clean()

	def test_acceptance_updates_expedition_and_other_offers(self):
		first = self.make_offer(self.transporteur, self.make_vehicle(self.transporteur, 'TR-007'))
		second = self.make_offer(self.other_transporteur, self.make_vehicle(self.other_transporteur, 'TR-008'))
		first.statut = 'acceptee'
		first.save()
		self.expedition.refresh_from_db()
		second.refresh_from_db()
		self.assertEqual(self.expedition.statut, 'attribuee')
		self.assertEqual(second.statut, 'refusee')
