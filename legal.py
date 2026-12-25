# Les pages légales — le fichier à modifier pour les conditions de vente,
# les mentions légales et la rétractation.
#
# In French, because the shop only delivers to France and a French consumer
# must be able to read what they agree to in French.
#
# Every fact about the seller is in SELLER and nowhere else. A value left at
# None is printed on the page as "[à compléter : …]", so a missing one is
# impossible to overlook, and missing() lists them at build time.
# Do not publish while missing() returns anything.

import html

import shop

SELLER = {
    "nom": "Maximilien Bozon",
    "siret": None,
    "adresse": None,
    "telephone": None,
    "email": shop.ENQUIRY_EMAIL,
    # nom, adresse postale et site du médiateur auquel tu as adhéré
    "mediateur": None,
}

LABELS = {
    "siret": "numéro SIRET",
    "adresse": "adresse professionnelle",
    "telephone": "téléphone",
    "mediateur": "médiateur de la consommation : nom, adresse, site",
}

UPDATED = "25 décembre 2026"

TERMS = "conditions-de-vente.html"
NOTICE = "mentions-legales.html"
WITHDRAW = "retractation.html"


def missing():
    return [LABELS.get(k, k) for k, v in SELLER.items() if not v]


def _fact(key):
    value = SELLER[key]
    if value:
        return html.escape(value)
    return "<mark>[à compléter : %s]</mark>" % LABELS[key]


def _identity():
    return """<p>%s, entrepreneur individuel (EI)<br>
Adresse : %s<br>
SIRET : %s<br>
Téléphone : %s<br>
E-mail : <a href="mailto:%s">%s</a><br>
TVA non applicable, art. 293 B du CGI</p>""" % (
        _fact("nom"), _fact("adresse"), _fact("siret"), _fact("telephone"),
        _fact("email"), _fact("email"))


def _page(title, body):
    return """<div lang="fr">
<section class="pagehead shell">
  <p class="label">Informations légales</p>
  <h1 class="pagehead__title pagehead__title--legal">%s</h1>
</section>
<section class="legal shell">
%s
<p class="legal__date">Dernière mise à jour : %s</p>
</section>
</div>""" % (title, body, UPDATED)


def _carriage():
    band = shop.SHIPPING[0]
    return ("%s&nbsp;€ pour un tirage seul (papier, sans encadrement) ; "
            "livraison comprise dans le prix pour toutes les autres finitions"
            % band["price"])


GUARANTEE = """<div class="legal__box">
<p>Le consommateur dispose d'un délai de deux ans à compter de la délivrance du bien pour obtenir la mise en œuvre de la garantie légale de conformité en cas d'apparition d'un défaut de conformité. Durant ce délai, le consommateur n'est tenu d'établir que l'existence du défaut de conformité et non la date d'apparition de celui-ci.</p>
<p>La garantie légale de conformité donne au consommateur droit à la réparation ou au remplacement du bien dans un délai de trente jours suivant sa demande, sans frais et sans inconvénient majeur pour lui.</p>
<p>Si le bien est réparé dans le cadre de la garantie légale de conformité, le consommateur bénéficie d'une extension de six mois de la garantie initiale.</p>
<p>Si le consommateur demande la réparation du bien, mais que le vendeur impose le remplacement, la garantie légale de conformité est renouvelée pour une période de deux ans à compter de la date de remplacement du bien.</p>
<p>Le consommateur peut obtenir une réduction du prix d'achat en conservant le bien ou mettre fin au contrat en se faisant rembourser intégralement contre restitution du bien, si :</p>
<p>1° Le professionnel refuse de réparer ou de remplacer le bien ;<br>
2° La réparation ou le remplacement du bien intervient après un délai de trente jours ;<br>
3° La réparation ou le remplacement du bien occasionne un inconvénient majeur pour le consommateur, notamment lorsque le consommateur supporte définitivement les frais de reprise ou d'enlèvement du bien non conforme, ou s'il supporte les frais d'installation du bien réparé ou de remplacement ;<br>
4° La non-conformité du bien persiste en dépit de la tentative de mise en conformité du vendeur restée infructueuse.</p>
<p>Le consommateur a également droit à une réduction du prix du bien ou à la résolution du contrat lorsque le défaut de conformité est si grave qu'il justifie que la réduction du prix ou la résolution du contrat soit immédiate. Le consommateur n'est alors pas tenu de demander la réparation ou le remplacement du bien au préalable.</p>
<p>Le consommateur n'a pas droit à la résolution de la vente si le défaut de conformité est mineur.</p>
<p>Toute période d'immobilisation du bien en vue de sa réparation ou de son remplacement suspend la garantie qui restait à courir jusqu'à la délivrance du bien remis en état.</p>
<p>Les droits mentionnés ci-dessus résultent de l'application des articles L. 217-1 à L. 217-32 du code de la consommation.</p>
<p>Le vendeur qui fait obstacle de mauvaise foi à la mise en œuvre de la garantie légale de conformité encourt une amende civile d'un montant maximal de 300 000 euros, qui peut être porté jusqu'à 10 % du chiffre d'affaires moyen annuel (article L. 241-5 du code de la consommation).</p>
<p>Le consommateur bénéficie également de la garantie légale des vices cachés en application des articles 1641 à 1649 du code civil, pendant une durée de deux ans à compter de la découverte du défaut. Cette garantie donne droit à une réduction de prix si le bien est conservé ou à un remboursement intégral contre restitution du bien.</p>
</div>"""


def terms():
    return _page("Conditions générales de vente", """
<h2>1. Vendeur</h2>
%(identity)s

<h2>2. Objet</h2>
<p>Ces conditions s'appliquent aux tirages photographiques vendus sur maximilienbozon.com à des particuliers livrés en France. Valider le paiement vaut acceptation de ces conditions.</p>

<h2>3. Les tirages</h2>
<p>Chaque tirage est réalisé à la commande. La page du tirage indique la photographie, la finition, les dimensions et le prix avant le paiement. Le rendu des couleurs peut varier légèrement d'un écran à l'autre.</p>
<p>L'achat d'un tirage ne transfère aucun droit d'auteur : toute reproduction ou exploitation de l'image reste soumise à l'accord écrit de l'auteur.</p>

<h2>4. Prix</h2>
<p>Les prix sont en euros. TVA non applicable, art. 293 B du CGI. Livraison : %(carriage)s. Le total à payer, livraison comprise, s'affiche avant la validation du paiement.</p>
<p>Si la page de paiement propose une autre devise, l'euro reste disponible et le taux de conversion est affiché.</p>

<h2>5. Commande et paiement</h2>
<p>Le client choisit sa photographie, sa finition et son format, vérifie le total, puis paie en ligne par l'intermédiaire de Stripe. Il peut modifier son choix jusqu'à la validation du paiement. Toute commande validée oblige au paiement. Les données de carte bancaire sont traitées par Stripe et ne sont jamais communiquées au vendeur.</p>

<h2>6. Livraison</h2>
<p>Les tirages sont livrés en France, à l'adresse indiquée lors du paiement. Comptez deux à trois semaines, et au plus tard trente jours après la commande.</p>
<p>En cas de retard, le client peut demander la livraison dans un délai supplémentaire raisonnable puis, à défaut, annuler la commande et être remboursé dans les quatorze jours.</p>
<p>Le vendeur supporte les risques du transport jusqu'à la remise du colis. En cas de colis abîmé, le client est invité à prendre des photographies et à écrire rapidement au vendeur ; cela ne conditionne pas ses droits.</p>

<h2>7. Droit de rétractation</h2>
<p>Le client dispose de quatorze jours après la réception du tirage pour changer d'avis, sans donner de motif. Il peut utiliser la fonctionnalité « Renoncer au contrat ici », accessible en bas de chaque page du site et sur la page <a href="%(withdraw)s">Rétractation</a>, ou envoyer toute autre déclaration claire par e-mail ou par courrier.</p>
<p>Il renvoie ensuite le tirage dans les quatorze jours suivant sa déclaration, dans un emballage protecteur. Les frais directs de renvoi sont à sa charge.</p>
<p>Le vendeur rembourse le prix et la livraison standard dans les quatorze jours suivant la déclaration, par le même moyen de paiement. Il peut attendre d'avoir reçu le tirage ou une preuve de son expédition. Le client répond d'une dépréciation du tirage seulement si elle vient de manipulations allant au-delà de ce qui est nécessaire pour l'examiner.</p>
<p>Ce droit ne s'applique pas à un tirage réalisé sur mesure selon des demandes propres au client, hors des choix proposés sur le site. Le client en est informé avant de commander.</p>

<h2>8. Garanties légales</h2>
<p>Le vendeur, dont les coordonnées figurent à l'article 1, est tenu de la garantie légale de conformité et de la garantie des vices cachés.</p>
%(guarantee)s

<h2>9. Réclamations et médiation</h2>
<p>Pour toute question, le client écrit à <a href="mailto:%(email)s">%(email)s</a>. Si aucune solution n'est trouvée dans les deux mois suivant une réclamation écrite, il peut saisir gratuitement le médiateur de la consommation : %(mediator)s.</p>

<h2>10. Droit applicable</h2>
<p>Ces conditions sont soumises au droit français. En cas de litige, le client peut saisir le tribunal compétent selon les règles légales, notamment celui du lieu où il habitait lors de la commande ou de la livraison.</p>
""" % {"identity": _identity(), "carriage": _carriage(), "withdraw": WITHDRAW,
       "guarantee": GUARANTEE, "email": _fact("email"),
       "mediator": _fact("mediateur")})


def notice():
    return _page("Mentions légales", """
<h2>Éditeur du site</h2>
%(identity)s
<p>Directeur de la publication : %(name)s</p>

<h2>Hébergement</h2>
<p>Le site est hébergé par GitHub Pages : GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis — <a href="https://support.github.com">support.github.com</a>.</p>
<p>Le service de commande est hébergé par Railway Corporation, États-Unis — <a href="https://railway.com">railway.com</a>.</p>

<h2>Droits d'auteur</h2>
<p>Les photographies et les textes de ce site appartiennent à %(name)s. Toute reproduction ou utilisation sans accord écrit est interdite.</p>

<h2>Données personnelles</h2>
<p>Responsable du traitement : %(name)s, joignable à <a href="mailto:%(email)s">%(email)s</a>.</p>
<p><strong>Commandes.</strong> Le nom, l'adresse de livraison, l'e-mail et le contenu de la commande servent à fabriquer et livrer le tirage, à traiter les réclamations et à tenir la comptabilité. Le traitement repose sur l'exécution du contrat et sur les obligations légales. Les pièces comptables sont conservées dix ans.</p>
<p><strong>Messages.</strong> Les e-mails reçus servent à répondre aux demandes, sur la base de l'intérêt légitime du vendeur. Ils sont conservés trois ans au plus après le dernier échange, sauf s'ils se rattachent à une commande.</p>
<p><strong>Destinataires.</strong> Stripe pour le paiement, le laboratoire et le transporteur pour la fabrication et la livraison, Google pour la messagerie, GitHub et Railway pour l'hébergement. Les polices du site sont chargées depuis Google Fonts, qui reçoit à cette occasion l'adresse IP du visiteur. Certains de ces prestataires sont situés aux États-Unis et encadrent ces transferts dans leurs propres conditions.</p>
<p><strong>Vos droits.</strong> Vous pouvez demander l'accès à vos données, leur rectification, leur effacement, leur portabilité ou la limitation de leur traitement, et vous opposer à celui-ci, en écrivant à l'adresse ci-dessus. Vous pouvez aussi adresser une réclamation à la <a href="https://www.cnil.fr">CNIL</a>.</p>

<h2>Cookies</h2>
<p>Ce site ne dépose ni cookie publicitaire ni cookie de mesure d'audience. Il retient seulement, le temps de la visite, que l'animation d'accueil a déjà été vue. La page de paiement de Stripe applique ses propres règles.</p>
""" % {"identity": _identity(), "name": _fact("nom"),
       "email": _fact("email")})


def withdraw():
    return _page("Rétractation", """
<p>Vous avez quatorze jours après la réception de votre tirage pour changer d'avis, sans donner de motif. Remplissez ce formulaire, vérifiez votre déclaration, puis confirmez-la.</p>

<form class="legal__form" data-withdraw="%(email)s">
  <div data-withdraw-fill>
    <div class="field">
      <label for="w-name">Nom et prénom</label>
      <input id="w-name" name="name" type="text" autocomplete="name" required>
    </div>
    <div class="field">
      <label for="w-order">Référence de commande, ou photographie et date d'achat</label>
      <input id="w-order" name="order" type="text" required>
    </div>
    <div class="field">
      <label for="w-email">E-mail où recevoir l'accusé de réception</label>
      <input id="w-email" name="email" type="email" autocomplete="email" required>
    </div>
    <button class="btn" type="submit">Renoncer au contrat ici</button>
  </div>
  <div data-withdraw-check hidden>
    <p class="legal__box" data-withdraw-text></p>
    <button class="btn" type="button" data-withdraw-confirm>Confirmer la rétractation</button>
    <button class="btn" type="button" data-withdraw-back>Modifier</button>
  </div>
  <p data-withdraw-after role="status" hidden>Votre messagerie s'ouvre avec la déclaration prête. <strong>Envoyez ce message pour qu'elle prenne effet.</strong> Vous recevrez ensuite un accusé de réception avec la date et l'heure de votre envoi. Si rien ne s'ouvre, écrivez à <a href="mailto:%(email)s">%(email)s</a>.</p>
</form>

<h2>Autres moyens</h2>
<p>Ce formulaire n'est pas obligatoire. Vous pouvez aussi envoyer une déclaration claire par e-mail à <a href="mailto:%(email)s">%(email)s</a> ou par courrier à : %(name)s, %(address)s.</p>

<h2>Modèle de déclaration</h2>
<div class="legal__box">
<p>À l'attention de %(name)s, %(address)s, %(email)s :</p>
<p>Je vous notifie par la présente ma rétractation du contrat portant sur la vente du bien ci-dessous :<br>
Commandé le / reçu le :<br>
Nom du consommateur :<br>
Adresse du consommateur :<br>
Signature (uniquement en cas d'envoi sur papier) :<br>
Date :</p>
</div>

<h2>Renvoi et remboursement</h2>
<p>Renvoyez le tirage dans les quatorze jours suivant votre déclaration, bien protégé, à l'adresse du vendeur ci-dessus. Les frais de renvoi sont à votre charge. Le remboursement a lieu dans les conditions de l'article 7 des <a href="%(terms)s">conditions de vente</a>.</p>
""" % {"email": _fact("email"), "name": _fact("nom"),
       "address": _fact("adresse"), "terms": TERMS})


PAGES = [
    (TERMS, "Conditions de vente", terms,
     "Conditions générales de vente des tirages de Maximilien Bozon."),
    (NOTICE, "Mentions légales", notice,
     "Mentions légales et données personnelles du site de Maximilien Bozon."),
    (WITHDRAW, "Rétractation", withdraw,
     "Exercer son droit de rétractation après l'achat d'un tirage."),
]


def footer_links():
    """The line of links at the foot of every page. The withdrawal one is
    worded as the law suggests, so it can be found without hunting."""
    return ('<nav class="colophon__legal" lang="fr" aria-label="Informations légales">'
            '<a href="%s">Conditions de vente</a>'
            '<a href="%s">Mentions légales</a>'
            '<a href="%s">Renoncer au contrat ici</a></nav>'
            % (TERMS, NOTICE, WITHDRAW))
