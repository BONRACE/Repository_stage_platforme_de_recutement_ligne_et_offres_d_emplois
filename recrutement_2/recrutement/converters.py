"""
Convertisseur d'URL Django qui remplace les identifiants numériques
séquentiels (1, 2, 3...) par une chaîne chiffrée dans les URLs.

Pourquoi : exposer des ID auto-incrémentés dans l'URL (ex: /offres/12/,
/candidatures/7/) permet à n'importe qui de deviner les autres ID en
changeant le chiffre (faille de type IDOR - Insecure Direct Object
Reference) et donne des informations sur le volume de données
(ex: "il n'y a que 40 offres").

Ce module n'a rien de spécifique au Bénin : il peut être réutilisé tel
quel dans n'importe quel projet Django, pour n'importe quel utilisateur,
n'importe où dans le monde.

Utilisation dans les urls.py :
    path('offres/<hashid:pk>/', views.detail_offre, name='detail_offre')

Le paramètre `pk` reçu par la vue est déjà un entier "en clair" (Django
convertit automatiquement via to_python). Aucune modification n'est donc
nécessaire dans views.py. Lors de la génération de liens ({% url %} ou
reverse()), Django rappelle automatiquement to_url() pour re-chiffrer
l'ID entier en chaîne.
"""
from django.conf import settings
from hashids import Hashids

# Le sel (salt) dérive de SECRET_KEY : sans connaître SECRET_KEY, impossible
# de déchiffrer ou de fabriquer un ID valide. On utilise un préfixe dédié
# pour ne jamais réutiliser SECRET_KEY tel quel ailleurs.
_hashids = Hashids(
    salt=getattr(settings, 'HASHID_SALT', settings.SECRET_KEY + '::id-chiffre'),
    min_length=8,
    alphabet='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890',
)


class HashidConverter:
    """Convertisseur d'URL Django pour des ID chiffrés (opaques)."""

    # Chaîne alphanumérique uniquement, longueur minimale 8 (cf. min_length)
    regex = '[a-zA-Z0-9]{8,}'

    def to_python(self, value):
        """URL -> entier utilisable par la vue (ex: pk=5)."""
        decoded = _hashids.decode(value)
        if not decoded:
            # Chaîne invalide / falsifiée -> Django renvoie une 404
            # naturelle (comportement identique à un ID inexistant).
            from django.http import Http404
            raise Http404("Identifiant invalide.")
        return decoded[0]

    def to_url(self, value):
        """Entier (pk réel en base) -> chaîne chiffrée affichée dans l'URL."""
        return _hashids.encode(int(value))
