# TransConnect — ateliers Django et sécurisation API

## Workshop Sécurité — Partie A

### Objectif

L'API REST du workshop précédent permettait d'appeler les ressources sans
identité ni contrôle de droits. Cette partie ajoute deux barrières :

1. **Authentification** : identifier l'utilisateur par session, Basic, Token DRF
   ou JWT.
2. **Autorisation** : vérifier son rôle et son lien de propriété avant une
   création, une modification ou une suppression.

### Trois failles constatées avant sécurisation

1. Un visiteur anonyme pouvait lire les données et appeler les méthodes
   d'écriture.
2. Aucun contrôle ne distinguait chargeur, transporteur et administrateur, ni
   propriétaire d'une ressource et autre entreprise.
3. Le client choisissait lui-même l'entreprise dans le POST. Il pouvait donc
   tenter de créer une ressource au nom d'une autre entreprise.

### Authentification activée

Les appels API exigent un utilisateur authentifié. Les authentifieurs sont
configurés dans cet ordre : JWT, Token DRF, Session, puis Basic.

- **Basic** envoie les identifiants à chaque requête (Base64 n'est pas du
  chiffrement) : ne l'utiliser qu'en HTTPS.
- **Session** permet de se connecter à la Browsable API via `/api-auth/`.
- **Token DRF** s'obtient sur `/api/auth/token/`; il est stocké en base et
  n'expire pas par défaut.
- **JWT** s'obtient sur `/api/auth/jwt/`; l'access token expire après 15 minutes,
  le refresh après un jour. `/api/auth/jwt/refresh/` renouvelle l'access token.
  Le modèle utilisateur a pour clé primaire `user_id`, configurée dans
  SimpleJWT.

L'ordre compte : avec JWT/Token en premier, une requête anonyme reçoit `401`.
SessionAuthentication seule ne fournit pas de challenge `WWW-Authenticate` ;
placée en premier, elle ferait répondre DRF `403` dans ce cas.

### Droits appliqués

- **Expédition** : un chargeur ne voit que les expéditions de son entreprise ;
  un transporteur ne voit que les expéditions publiées ; un administrateur voit
  tout. Un chargeur crée pour son entreprise. Seul le chargeur propriétaire ou
  un administrateur peut modifier/supprimer.
- **Véhicule** : un transporteur ne voit que les véhicules de son entreprise ;
  un chargeur ne voit que les véhicules présents dans les offres de ses
  expéditions ; un administrateur voit tout. Seul un transporteur peut créer
  pour son entreprise. Le transporteur propriétaire ou un administrateur peut
  modifier/supprimer.
- **Offre** : un transporteur ne voit que ses offres ; un chargeur ne voit que
  les offres de ses expéditions ; l'administrateur voit tout. Seul le
  transporteur propriétaire ou un administrateur peut modifier/supprimer.
  La création est réservée au transporteur et le véhicule doit lui appartenir.
- **Entreprise** : un transporteur ne voit que son entreprise ; un chargeur voit
  la sienne et les transporteurs ayant envoyé une offre sur ses expéditions ;
  l'administrateur voit tout. L'API ne permet pas de créer, modifier ou
  supprimer une entreprise.
- **Offres d'une expédition** (`/api/expeditions/<id>/offres/`) : réservées au
  chargeur propriétaire ou à un administrateur, pour ne pas révéler les prix
  concurrents aux transporteurs.

L'entreprise propriétaire n'est jamais acceptée depuis le corps de la requête :
elle est déduite de `request.user.entreprise`. Le rôle administrateur de ce
projet est la valeur `role='admin'` (et non `is_staff` ni la chaîne
`'administrateur'`).

Les champs `entreprise`, `transporteur` et les dates système sont en lecture
seule dans les serializers. Les statuts d'expédition et d'offre le sont aussi :
les transitions métier (en particulier accepter une offre et modifier les
autres offres) ne font pas partie de cet atelier et doivent avoir une action
dédiée avec ses propres règles.

### Matrice de vérification

Les tests d'API vérifient les résultats suivants :

1. Anonyme — GET expéditions : `401`.
2. Token DRF invalide — GET expéditions : `401`.
3. Chargeur connecté — GET expéditions : `200`, avec uniquement celles de son
   entreprise.
4. Transporteur — POST expédition : `403`.
5. Chargeur — POST avec l'entreprise d'un tiers : `201`, mais l'entreprise
   enregistrée est la sienne.
6. Chargeur — GET ou PATCH l'expédition d'un autre chargeur : `404`.
7. Chargeur — PATCH sa propre expédition : `200`; le statut envoyé par le client
   reste inchangé.
8. Chargeur propriétaire — DELETE sa propre expédition : `204`.
9. Administrateur — DELETE l'expédition d'un autre chargeur : `204`.
10. Transporteur — DELETE une expédition publiée appartenant à un chargeur :
    `403`.
11. Transporteur — GET expéditions : uniquement celles publiées.
12. Transporteur — GET le véhicule d'un concurrent : `404`.
13. Administrateur — GET les listes d'expéditions et de véhicules : toutes les
    ressources.

`401 Unauthorized` signifie que l'appel n'a pas d'identité valide. `403
Forbidden` signifie que l'utilisateur est identifié, mais que son rôle ou sa
propriété ne l'autorise pas. Les ressources hors du périmètre visible sont
retirées du queryset et renvoient `404` afin de ne pas confirmer leur existence.

### Réponses aux questions du workshop

1. **Pourquoi 401 pour l'anonyme et 403 pour le transporteur ?** L'anonyme ne
   s'est pas authentifié, donc il manque une identité (`401`). Le transporteur
   est identifié, mais son rôle ne permet pas de créer une expédition (`403`).
2. **Que change SessionAuthentication en premier ?** DRF utilise le premier
   authentifieur pour choisir le challenge d'une requête anonyme. Session ne
   fournit pas de challenge d'authentification ; l'anonyme reçoit alors `403`
   au lieu de `401`. L'ordre normal est donc rétabli avec JWT/Token en premier.
3. **Un chargeur peut-il définir son expédition comme livrée ?** Non : cela
   contournerait le suivi réel du transport. Les statuts sont en lecture seule
   dans cette API. Il faudra définir des transitions explicites, attribuer le
   droit à l'acteur approprié et vérifier chaque transition côté serveur.
4. **Pourquoi ne pas mettre de secret dans un JWT ?** Son payload est encodé,
   mais pas chiffré : toute personne détenant le jeton peut le décoder. La
   signature protège l'intégrité, pas la confidentialité.
5. **Pourquoi cacher les offres des concurrents ?** Les prix et propositions
   commerciales sont confidentiels ; les exposer permettrait à un concurrent
   de les exploiter et compromettrait l'équité des négociations.

### Token DRF et JWT

- **Token DRF** : jeton opaque recherché en base à chaque requête, sans
  expiration par défaut ; révocation en supprimant le token. Simple à mettre en
  place pour un client de confiance.
- **JWT** : jeton signé dont la signature et l'expiration sont vérifiées sans
  rechercher de token en base ; access token court et refresh token renouvelable.
  La révocation immédiate nécessite une stratégie supplémentaire (par exemple
  une liste noire), qui n'est pas configurée dans cet atelier.

### Comptes de test et vérifications

Créer dans l'admin local les comptes `chargeur_a`, `chargeur_b`,
`transporteur_a`, `transporteur_b` et `admin_a`, puis leur associer les rôles et
entreprises correspondants. Dans ce modèle, la valeur du rôle administrateur
est `admin`. Ne jamais inscrire de mot de passe, token ou clé dans le README.

La clé Django est lue depuis `DJANGO_SECRET_KEY` (fichier local `.env`, ignoré
par Git). Pour initialiser ce fichier :

```powershell
Copy-Item .env.example .env
uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copier la valeur générée dans `.env` à la place du texte exemple. Ne jamais
committer `.env`.

Commandes de vérification :

```powershell
uv run python manage.py migrate
uv run python manage.py check
uv run python manage.py test
```

La suite comprend des tests d'accès anonyme, de rôles, de propriété, de
filtrage des offres, de lecture seule des entreprises, ainsi que l'obtention et
l'utilisation des tokens DRF et JWT.

## Atelier A2A — Bibliothécaire

Les fichiers de l'atelier se trouvent dans `demo-a2a/`. Ils ajoutent un agent
A2A minimal qui utilise un serveur MCP en mémoire :

```powershell
cd demo-a2a
uv run python verifier_a2a.py
uv run python agent_bibliothecaire.py
```

Dans un second terminal :

```powershell
cd demo-a2a
uv run python client_bibliothecaire.py
```

La carte de l'agent est publiée sur
`http://127.0.0.1:9001/.well-known/agent-card.json` et le point JSON-RPC sur
`http://127.0.0.1:9001/a2a`.
