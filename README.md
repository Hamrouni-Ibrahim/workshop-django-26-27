## Atelier Authentification

Ce projet TransConnect utilise l’authentification Django pour inscrire les utilisateurs,
ouvrir leur session et protéger les opérations de création, modification et suppression.

Après l’inscription, l’utilisateur crée son entreprise. Les vues utilisent ensuite
`request.user.entreprise` pour décider de l’entreprise concernée au lieu d’accepter
un `entreprise_id` envoyé par le client.

### Authentification et autorisation

- **Authentification** : vérifie l’identité de l’utilisateur (connexion, session).
- **Autorisation** : vérifie ses droits sur une donnée. Les mixins filtrent les objets
  avec `get_queryset()` afin qu’un utilisateur ne puisse modifier que les véhicules,
  expéditions ou offres de son entreprise.

Masquer un bouton dans un template améliore l’interface, mais ne sécurise pas une
vue : la connexion et l’appartenance sont toujours contrôlées côté serveur.