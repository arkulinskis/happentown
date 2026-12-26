# -*- coding: utf-8 -*-
"""HappenTown demo content: the record (papers) and the rulings (findings).

Everything here is FICTIONAL demo content set on real streets: applicants,
civic numbers, decisions, amounts and reference numbers are invented. Public
body names are real. Dates are relative ("days_ago", "hearing_in_days",
"deadline_in_days") so the demo never ages. Checked by tools/content_check.py.
"""

CITIES = {"mtl": "Montréal", "rix": "Riga"}

TOPICS = ["permits", "zoning", "terraces", "roadworks", "liquor", "short_term",
          "heritage", "trees", "noise", "budget", "housing", "transit"]

# Gazetteer used to geocode typed addresses: (city, street, lat, lng, borough/neighbourhood)
PLACES: list = [
    # Montréal: Le Plateau-Mont-Royal
    ("mtl", "Rue Saint-Denis", 45.5226, -73.5795, "Le Plateau-Mont-Royal"),
    ("mtl", "Rue Rachel Est", 45.5222, -73.5770, "Le Plateau-Mont-Royal"),
    ("mtl", "Avenue du Mont-Royal Est", 45.5262, -73.5790, "Le Plateau-Mont-Royal"),
    ("mtl", "Boulevard Saint-Laurent", 45.5190, -73.5850, "Le Plateau-Mont-Royal"),
    ("mtl", "Rue Duluth Est", 45.5198, -73.5758, "Le Plateau-Mont-Royal"),
    ("mtl", "Rue Saint-Hubert", 45.5245, -73.5770, "Le Plateau-Mont-Royal"),
    ("mtl", "Avenue Laurier Est", 45.5295, -73.5845, "Le Plateau-Mont-Royal"),
    ("mtl", "Rue Marie-Anne Est", 45.5232, -73.5780, "Le Plateau-Mont-Royal"),
    # Mile End / Outremont
    ("mtl", "Rue Saint-Viateur Ouest", 45.5240, -73.6005, "Le Plateau-Mont-Royal (Mile End)"),
    ("mtl", "Avenue du Parc", 45.5235, -73.5975, "Le Plateau-Mont-Royal (Mile End)"),
    ("mtl", "Rue Bernard Ouest", 45.5250, -73.6070, "Outremont"),
    # Rosemont
    ("mtl", "Rue Masson", 45.5457, -73.5697, "Rosemont–La Petite-Patrie"),
    ("mtl", "3e Avenue", 45.5475, -73.5715, "Rosemont–La Petite-Patrie"),
    ("mtl", "Boulevard Rosemont", 45.5494, -73.5734, "Rosemont–La Petite-Patrie"),
    ("mtl", "Rue Beaubien Est", 45.5531, -73.5771, "Rosemont–La Petite-Patrie"),
    ("mtl", "Rue Dante", 45.5350, -73.6150, "Rosemont–La Petite-Patrie (Petite-Italie)"),
    # Vieux-Montréal
    ("mtl", "Rue Saint-Paul Ouest", 45.5018, -73.5558, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Rue Saint-Paul Est", 45.5075, -73.5520, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Rue Notre-Dame Ouest", 45.5030, -73.5580, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Rue de la Commune Ouest", 45.5008, -73.5540, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Place Jacques-Cartier", 45.5080, -73.5530, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Rue Saint-Sulpice", 45.5038, -73.5548, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Rue McGill", 45.5000, -73.5585, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Rue Saint-Jacques", 45.5025, -73.5600, "Ville-Marie (Vieux-Montréal)"),
    ("mtl", "Rue Sainte-Catherine Ouest", 45.5015, -73.5715, "Ville-Marie"),
    # Elsewhere
    ("mtl", "Rue Villeray", 45.5440, -73.6220, "Villeray–Saint-Michel–Parc-Extension"),
    ("mtl", "Rue Jarry Est", 45.5465, -73.6200, "Villeray–Saint-Michel–Parc-Extension"),
    ("mtl", "Rue Ottawa", 45.4945, -73.5595, "Le Sud-Ouest (Griffintown)"),
    ("mtl", "Rue Wellington", 45.4598, -73.5690, "Verdun"),
    ("mtl", "Rue Ontario Est", 45.5495, -73.5440, "Mercier–Hochelaga-Maisonneuve"),
    ("mtl", "Chemin de la Côte-des-Neiges", 45.4960, -73.6230, "Côte-des-Neiges–Notre-Dame-de-Grâce"),

    # Riga: Vecrīga
    ("rix", "Kaļķu iela", 56.9490, 24.1090, "Vecrīga"),
    ("rix", "Smilšu iela", 56.9500, 24.1070, "Vecrīga"),
    ("rix", "Jauniela", 56.9485, 24.1045, "Vecrīga"),
    ("rix", "Šķūņu iela", 56.9483, 24.1065, "Vecrīga"),
    ("rix", "Doma laukums", 56.9490, 24.1050, "Vecrīga"),
    ("rix", "Tirgoņu iela", 56.9478, 24.1078, "Vecrīga"),
    ("rix", "Grēcinieku iela", 56.9470, 24.1095, "Vecrīga"),
    ("rix", "Mārstaļu iela", 56.9462, 24.1105, "Vecrīga"),
    ("rix", "Pils iela", 56.9505, 24.1040, "Vecrīga"),
    ("rix", "Torņa iela", 56.9522, 24.1080, "Vecrīga"),
    ("rix", "Vaļņu iela", 56.9480, 24.1110, "Vecrīga"),
    # Centrs
    ("rix", "Brīvības iela", 56.9590, 24.1260, "Centrs"),
    ("rix", "Elizabetes iela", 56.9565, 24.1135, "Centrs"),
    ("rix", "Tērbatas iela", 56.9585, 24.1300, "Centrs"),
    ("rix", "Miera iela", 56.9628, 24.1375, "Centrs"),
    ("rix", "Ģertrūdes iela", 56.9555, 24.1280, "Centrs"),
    ("rix", "Krišjāņa Barona iela", 56.9560, 24.1350, "Centrs"),
    ("rix", "Alberta iela", 56.9595, 24.1085, "Centrs"),
    ("rix", "Bruņinieku iela", 56.9590, 24.1345, "Centrs"),
    ("rix", "Tallinas iela", 56.9605, 24.1415, "Centrs"),
    # Brasa / Grīziņkalns
    ("rix", "Hospitāļu iela", 56.9660, 24.1400, "Brasa"),
    ("rix", "Pērnavas iela", 56.9612, 24.1525, "Grīziņkalns"),
    # Āgenskalns / Iļģuciems
    ("rix", "Nometņu iela", 56.9405, 24.0795, "Āgenskalns"),
    ("rix", "Kalnciema iela", 56.9470, 24.0760, "Āgenskalns"),
    ("rix", "Ernestīnes iela", 56.9425, 24.0730, "Āgenskalns"),
    ("rix", "Mārupes iela", 56.9380, 24.0780, "Āgenskalns"),
    ("rix", "Nīcgales iela", 56.9418, 24.0822, "Āgenskalns"),
    ("rix", "Daugavgrīvas iela", 56.9520, 24.0580, "Iļģuciems"),
    # Teika / Maskavas forštate
    ("rix", "Brīvības gatve", 56.9750, 24.1680, "Teika"),
    ("rix", "Maskavas iela", 56.9395, 24.1330, "Maskavas forštate"),
    ("rix", "Gogoļa iela", 56.9445, 24.1225, "Maskavas forštate"),
]


PAPERS: list = [
    # ------------------------------------------------------------------ Montréal
    {"key": "mtl-plateau-2026-11", "city": "mtl",
     "body": "Conseil d'arrondissement du Plateau-Mont-Royal",
     "kind": "minutes",
     "title": "Procès-verbal de la séance ordinaire du conseil d'arrondissement",
     "title_en": "Minutes of the borough council's regular meeting",
     "days_ago": 6, "pages": 214, "lang": "fr",
     "text": (
         "ARRONDISSEMENT DU PLATEAU-MONT-ROYAL\n"
         "Procès-verbal de la séance ordinaire du conseil d'arrondissement, tenue à 18 h 30 dans la salle du conseil de la mairie d'arrondissement.\n\n"
         "Sont présents : la mairesse d'arrondissement ainsi que les conseillères et conseillers de ville et d'arrondissement. "
         "Le secrétaire d'arrondissement atteste que le quorum est atteint.\n\n"
         "10.01 - Ouverture de la séance et adoption de l'ordre du jour\n"
         "L'ordre du jour est adopté tel que présenté, avec le retrait du point 40.07, reporté à une séance ultérieure.\n\n"
         "10.03 - Période de questions du public\n"
         "Onze personnes se sont inscrites. Les questions portent principalement sur la propreté des ruelles, le déneigement des trottoirs "
         "de l'avenue du Mont-Royal Est et la circulation de transit dans le quadrilatère formé des rues Rachel, Saint-Denis, Duluth et Saint-Hubert.\n\n"
         "20.03 - Occupation du domaine public : café-terrasse au 4517, rue Saint-Denis\n"
         "CONSIDÉRANT la demande déposée par Café Lune inc. pour l'exploitation d'un café-terrasse de 18 places devant le 4517, rue Saint-Denis, "
         "du 1er mai au 31 octobre; CONSIDÉRANT que l'aménagement proposé conserve un corridor piéton libre de 1,8 mètre. "
         "Le conseil prend acte de la demande et la transmet à la Direction du développement du territoire pour analyse. "
         "Toute personne intéressée peut transmettre ses observations écrites au secrétariat d'arrondissement d'ici quatorze jours.\n\n"
         "30.02 - Ordonnance : événement public « Les Nuits de la rue Saint-Denis »\n"
         "Il est résolu d'édicter une ordonnance autorisant, du 11 au 14 juin, la fermeture de la rue Saint-Denis entre la rue Rachel Est et "
         "l'avenue du Mont-Royal Est, de 11 h à 23 h, ainsi que l'émission de bruit d'appareils sonores jusqu'à 22 h 30, conformément au "
         "Règlement sur le bruit (R.R.V.M., c. B-3). Le promoteur, le Regroupement des commerçants Saint-Denis Nord, devra aviser les résidents "
         "et les commerces riverains au moins dix jours avant l'événement. Adoptée à l'unanimité.\n\n"
         "40.04 - Dérogation mineure : 1187, rue Marie-Anne Est\n"
         "Le conseil annonce qu'il statuera lors de sa prochaine séance sur une demande de dérogation mineure visant à autoriser l'agrandissement "
         "en cour arrière du bâtiment situé au 1187, rue Marie-Anne Est, propriété de Habitations Rivard s.e.n.c., avec un taux d'implantation "
         "de 72 % alors que le règlement d'urbanisme 01-277 prévoit un maximum de 70 %. Le comité consultatif d'urbanisme a émis un avis "
         "favorable, à la condition que les deux érables de la cour arrière soient conservés. Toute personne intéressée pourra se faire entendre "
         "par le conseil lors de cette séance ou transmettre ses commentaires par écrit au secrétariat d'arrondissement.\n\n"
         "40.06 - Usage conditionnel : débit de boissons alcooliques au 4381, rue Saint-Hubert\n"
         "Une demande d'usage conditionnel est déposée par Le Hibou Gris s.e.n.c. afin d'exploiter un bar de 64 places au rez-de-chaussée du "
         "4381, rue Saint-Hubert, avec des heures d'exploitation prolongées jusqu'à 3 h les vendredis et samedis. Un avis public sera affiché "
         "sur l'immeuble et une consultation écrite d'une durée de quinze jours se tiendra avant la décision du conseil. Le comité consultatif "
         "d'urbanisme recommande d'exiger l'insonorisation des murs mitoyens.\n\n"
         "40.09 - Retrait de cases de stationnement, rue Duluth Est\n"
         "Il est résolu de retirer 24 cases de stationnement tarifé du côté nord de la rue Duluth Est, entre la rue Saint-Denis et la rue "
         "Saint-Hubert, afin d'aménager une voie cyclable bidirectionnelle, et de créer deux zones de livraison de 15 minutes devant les commerces. "
         "Les travaux de marquage sont prévus au printemps. Adoptée à l'unanimité.\n\n"
         "70.01 - Levée de la séance\n"
         "La séance est levée à 21 h 47.\n")},

    {"key": "mtl-ce-2026-12", "city": "mtl",
     "body": "Comité exécutif de Montréal",
     "kind": "agenda",
     "title": "Ordre du jour de la séance ordinaire du comité exécutif",
     "title_en": "Agenda of the executive committee's regular meeting",
     "days_ago": 2, "pages": 96, "lang": "fr",
     "text": (
         "VILLE DE MONTRÉAL\nCOMITÉ EXÉCUTIF\n"
         "Ordre du jour de la séance ordinaire du comité exécutif, mercredi, 8 h 30. Les dossiers décisionnels et sommaires sont joints en annexe.\n\n"
         "10.001 - Adoption de l'ordre du jour de la séance du comité exécutif\n\n"
         "10.002 - Approbation des procès-verbaux des séances précédentes du comité exécutif\n\n"
         "20.007 - Autoriser une dépense additionnelle de 145 000 $, taxes incluses, pour l'acquisition de bacs de collecte des résidus "
         "alimentaires destinés aux immeubles de neuf logements et plus.\n\n"
         "20.012 - Contrat de travaux : rue Rachel Est\n"
         "Accorder un contrat à Excavations Boréal ltée pour la reconstruction de la conduite d'eau secondaire et des trottoirs de la rue "
         "Rachel Est, entre la rue Saint-Denis et la rue Saint-Hubert. Les travaux, d'une durée de 14 semaines, débuteront au printemps; la "
         "circulation sera maintenue en direction est seulement et l'accès aux commerces sera assuré en tout temps. Dépense totale de "
         "3 418 650 $, taxes incluses, comprenant les contingences et les incidences. Huit soumissions ont été reçues; l'adjudicataire est le "
         "plus bas soumissionnaire conforme.\n\n"
         "20.019 - Contrat de travaux : rue de la Commune Ouest\n"
         "Accorder un contrat à Pavages Rive-Nord inc. pour la réfection de la chaussée en pavés et des trottoirs de la rue de la Commune Ouest, "
         "entre la rue McGill et la rue Saint-Sulpice. Les travaux seront réalisés de nuit, de 22 h à 6 h, pendant neuf semaines, avec la "
         "fermeture complète de la voie en direction ouest. Dépense totale de 2 106 400 $, taxes incluses. Une dérogation au Règlement sur le "
         "bruit est accordée pour la durée des travaux, à la condition que les riverains soient avisés par écrit au moins sept jours à l'avance.\n\n"
         "30.005 - Réseau express vélo : boulevard Rosemont\n"
         "Approuver le concept d'aménagement du prolongement de l'axe du Réseau express vélo sur le boulevard Rosemont, entre la 1re Avenue et "
         "la 8e Avenue. Le concept prévoit le retrait de 112 cases de stationnement sur rue et la plantation de 60 arbres; une séance "
         "d'information publique sera tenue avant l'approbation finale. Mandater le Service de l'urbanisme et de la mobilité pour préparer les "
         "plans et devis.\n\n"
         "50.002 - Nommer un membre au conseil d'administration de la Société d'habitation et de développement de Montréal, pour un mandat de "
         "trois ans.\n\n"
         "60.001 - Dépôt du rapport d'activités trimestriel du Bureau de l'inspecteur général.\n")},

    {"key": "mtl-rosemont-2026-11", "city": "mtl",
     "body": "Conseil d'arrondissement de Rosemont–La Petite-Patrie",
     "kind": "minutes",
     "title": "Procès-verbal de la séance ordinaire du conseil d'arrondissement de Rosemont–La Petite-Patrie",
     "title_en": "Minutes of the Rosemont-La Petite-Patrie borough council meeting",
     "days_ago": 13, "pages": 178, "lang": "fr",
     "text": (
         "ARRONDISSEMENT DE ROSEMONT–LA PETITE-PATRIE\n"
         "Procès-verbal de la séance ordinaire du conseil d'arrondissement, tenue à 19 h à la maison de la culture.\n\n"
         "10.01 - Ouverture de la séance\n"
         "Le maire d'arrondissement déclare la séance ouverte. Tous les membres du conseil sont présents.\n\n"
         "20.04 - Programme d'inspection ciblée des logements locatifs\n"
         "Il est résolu d'approuver un programme d'inspection ciblée de 46 immeubles locatifs de la 3e Avenue, entre la rue Masson et le "
         "boulevard Rosemont, en vertu du Règlement sur la salubrité, l'entretien et la sécurité des logements (03-096). Les propriétaires visés "
         "recevront un avis écrit au moins dix jours avant la visite des inspecteurs et devront corriger toute non-conformité dans un délai de "
         "60 jours. Les locataires peuvent signaler un problème d'insalubrité au 311 en tout temps.\n\n"
         "30.01 - Taxe relative aux services\n"
         "Le conseil adopte le Règlement sur la taxe relative aux services (exercice financier 2027), fixant le taux à 0,0525 $ par 100 $ "
         "d'évaluation foncière pour tous les immeubles imposables de l'arrondissement, soit une hausse de 2,1 % par rapport à l'exercice "
         "précédent. Les recettes, estimées à 9,4 M$, financeront l'entretien des parcs et la réfection des ruelles.\n\n"
         "40.02 - Premier projet de règlement 01-279-88 : rue Masson\n"
         "Le conseil adopte le premier projet de règlement 01-279-88 visant à autoriser des bâtiments de 4 étages, au lieu de 3, sur la rue "
         "Masson entre la 1re Avenue et la 6e Avenue, à la condition que le rez-de-chaussée soit occupé par un usage commercial. Conformément "
         "à la Loi sur l'aménagement et l'urbanisme, une consultation écrite se tiendra pendant 15 jours à la suite de la publication d'un avis "
         "public; une assemblée publique de consultation aura lieu le mois prochain.\n\n"
         "40.05 - Ruelle verte entre la 3e Avenue et la 4e Avenue\n"
         "Le conseil accorde une contribution financière de 38 500 $ au Comité citoyen de la ruelle Masson-Rosemont pour le verdissement de la "
         "ruelle située entre la 3e Avenue et la 4e Avenue, au nord de la rue Masson, comprenant le retrait de 210 mètres carrés d'asphalte et "
         "la plantation de 14 arbres. Une rencontre d'information avec les riverains se tiendra dans la ruelle avant le début des travaux.\n\n"
         "40.08 - Demande de démolition : 2785, rue Beaubien Est\n"
         "Le comité d'étude des demandes de démolition entendra, lors d'une séance publique, la demande d'Immobilier Cormier & Fils inc. visant "
         "la démolition du duplex situé au 2785, rue Beaubien Est et la construction d'un immeuble de 6 étages comprenant 28 logements. Toute "
         "personne voulant s'opposer à la démolition doit faire connaître son opposition par écrit au secrétaire d'arrondissement dans les "
         "10 jours suivant la publication de l'avis public.\n\n"
         "70.01 - Levée de la séance\nLa séance est levée à 21 h 12.\n")},

    {"key": "mtl-villemarie-2026-12", "city": "mtl",
     "body": "Conseil d'arrondissement de Ville-Marie",
     "kind": "agenda",
     "title": "Ordre du jour de la séance ordinaire du conseil d'arrondissement de Ville-Marie",
     "title_en": "Agenda of the Ville-Marie borough council's regular meeting",
     "days_ago": 4, "pages": 142, "lang": "fr",
     "text": (
         "ARRONDISSEMENT DE VILLE-MARIE\n"
         "Ordre du jour de la séance ordinaire du conseil d'arrondissement, mardi, 18 h 30.\n\n"
         "10.01 - Ouverture de la séance et adoption de l'ordre du jour\n\n"
         "10.02 - Période de questions du public. Les personnes qui souhaitent intervenir doivent s'inscrire sur place avant 18 h 15.\n\n"
         "30.07 - Ordonnance : événement « Les Soirs de la Place d'Armes »\n"
         "Édicter une ordonnance permettant, dans le cadre de l'événement « Les Soirs de la Place d'Armes », la fermeture de la rue Notre-Dame "
         "Ouest entre la rue Saint-Sulpice et la rue Saint-François-Xavier et l'émission de bruit d'appareils sonores de 17 h à 23 h, du 19 au "
         "22 février. Le montage débutera la veille à 6 h et le démontage devra être terminé le lendemain à midi.\n\n"
         "40.03 - PIIA : restauration de la façade du 371, rue Saint-Paul Ouest\n"
         "Approuver, en vertu du titre VIII du Règlement d'urbanisme de l'arrondissement de Ville-Marie (01-282), les plans visant le "
         "remplacement des fenêtres et la restauration de la façade en pierre grise du 371, rue Saint-Paul Ouest, situé dans le site patrimonial "
         "de Montréal. Le requérant, Gestion Pierre-Grise inc., prévoit un échafaudage sur le trottoir pendant 16 semaines.\n\n"
         "40.05 - Usage conditionnel : résidence de tourisme au 418, rue Saint-Sulpice\n"
         "Statuer sur une demande d'usage conditionnel de Séjours Vieux-Port inc. visant à autoriser l'exploitation d'une résidence de tourisme "
         "de 9 logements au 418, rue Saint-Sulpice, dans le secteur du Vieux-Montréal où cet usage n'est permis que par usage conditionnel. "
         "Le comité consultatif d'urbanisme recommande un refus, estimant que l'usage réduirait l'offre de logements locatifs du secteur.\n\n"
         "40.10 - Café-terrasse au 142, rue McGill\n"
         "Autoriser l'occupation du domaine public pour un café-terrasse de 32 places devant le 142, rue McGill, au bénéfice de Brasserie "
         "Quai-Gris inc., du 15 avril au 15 octobre, avec un platelage aménagé sur deux cases de stationnement. Les observations écrites peuvent "
         "être transmises au secrétaire d'arrondissement jusqu'à la veille de la séance.\n\n"
         "51.01 - Dépôt du rapport mensuel des permis de construction et de transformation délivrés par la Direction de l'aménagement urbain.\n\n"
         "70.01 - Levée de la séance\n")},

    {"key": "mtl-ocpm-2026-11", "city": "mtl",
     "body": "Office de consultation publique de Montréal",
     "kind": "notice",
     "title": "Avis public : consultations publiques en cours",
     "title_en": "Public notice: public consultations under way",
     "days_ago": 20, "pages": 64, "lang": "fr",
     "text": (
         "OFFICE DE CONSULTATION PUBLIQUE DE MONTRÉAL\n"
         "Avis public : consultations publiques en cours\n\n"
         "Conformément à la Charte de la Ville de Montréal, l'Office de consultation publique de Montréal invite la population à participer aux "
         "consultations suivantes. Les séances se tiennent en salle et sont diffusées en direct; les opinions peuvent être présentées oralement "
         "ou par écrit. La documentation complète est disponible pour consultation aux bureaux de l'Office.\n\n"
         "1. Site de l'ancien garage d'autobus de la rue Jarry Est\n"
         "L'Office tiendra une séance d'audition des opinions sur le projet de règlement P-26-041 visant le redéveloppement du site de l'ancien "
         "garage d'autobus situé sur la rue Jarry Est, qui prévoit 420 logements, dont 20 % de logements sociaux, et un parc de 1,2 hectare. "
         "Les opinions écrites doivent être déposées au plus tard sept jours avant la séance. Une séance d'information a déjà eu lieu en "
         "présence des représentants de l'arrondissement et du promoteur, Développements Castelnau inc.\n\n"
         "2. Griffintown : projet de règlement P-26-052, rue Ottawa\n"
         "L'Office consulte sur le projet de règlement P-26-052 autorisant un immeuble de 14 étages au 1250, rue Ottawa, comprenant 260 logements "
         "locatifs, dont 52 logements abordables dont le loyer sera maintenu sous 80 % du loyer médian du marché pendant 20 ans. Le projet "
         "prévoit également une cour intérieure accessible au public le jour et un local communautaire au rez-de-chaussée.\n\n"
         "3. Plan particulier d'urbanisme du Vieux-Montréal : rue Saint-Jacques\n"
         "Le projet de PPU propose de protéger les façades des anciennes banques de la rue Saint-Jacques, entre la rue McGill et la place d'Armes, "
         "en interdisant tout ajout d'étage visible depuis la rue et en exigeant la conservation des enseignes d'origine. Une soirée d'information "
         "se tiendra en ligne et en salle; les opinions écrites sont reçues jusqu'au 30e jour suivant la publication du présent avis.\n\n"
         "4. Modalités de participation\n"
         "Toute personne, organisme ou entreprise peut déposer une opinion écrite ou s'inscrire pour présenter son opinion en personne. "
         "Les inscriptions se font par téléphone ou au comptoir de l'Office pendant les heures d'ouverture. Les commissaires remettront leur "
         "rapport au comité exécutif dans les 60 jours suivant la fin de la consultation.\n")},

    # ------------------------------------------------------------------ Riga
    {"key": "rix-dome-2026-11", "city": "rix",
     "body": "Rīgas valstspilsētas dome",
     "kind": "minutes",
     "title": "Rīgas valstspilsētas domes sēdes protokols Nr. 47",
     "title_en": "Minutes of Riga City Council meeting No. 47",
     "days_ago": 8, "pages": 386, "lang": "lv",
     "text": (
         "RĪGAS VALSTSPILSĒTAS DOME\nSĒDES PROTOKOLS Nr. 47\n"
         "Sēde notiek domes sēžu zālē un tiek translēta tiešraidē. Sēdi vada domes priekšsēdētājs. Sēdē piedalās 54 deputāti no 60.\n\n"
         "1. punkts. Darba kārtības apstiprināšana\n"
         "Darba kārtība apstiprināta ar 51 balsi „par”, 3 deputātiem atturoties. No darba kārtības izslēgts jautājums par pašvaldības "
         "kapitālsabiedrību vidēja termiņa darbības stratēģijām.\n\n"
         "4. punkts. Par nekustamā īpašuma nodokļa likmēm nākamajam taksācijas gadam\n"
         "Dome nolemj saglabāt nekustamā īpašuma nodokļa likmi dzīvojamām mājām un dzīvokļiem 0,2 % apmērā no kadastrālās vērtības. "
         "Īres namiem, kuros vairāk nekā puse dzīvokļu netiek izīrēta un nav deklarētu iedzīvotāju ilgāk par 12 mēnešiem, piemēro "
         "paaugstinātu likmi 1,5 % apmērā. Lēmums pieņemts ar 38 balsīm „par”, 12 „pret”, 4 deputātiem atturoties. Maksāšanas paziņojumus "
         "īpašnieki saņems līdz februāra vidum.\n\n"
         "7. punkts. Par saistošo noteikumu projektu par īstermiņa īres reģistrāciju Vecrīgā\n"
         "Dome nodod publiskajai apspriešanai saistošo noteikumu projektu, ar kuru no 1. marta katram īstermiņa īrei piedāvātam dzīvoklim "
         "Vecrīgā sludinājumā būtu jānorāda pašvaldības piešķirtais reģistrācijas numurs. Pirmajā pārbaužu kārtā paredzēts iekļaut 14 ēkas "
         "Jaunielā un Šķūņu ielā. Par numura nenorādīšanu paredzēts naudas sods līdz 700 eiro. Publiskā apspriešana ilgs četras nedēļas, un "
         "priekšlikumus var iesniegt Apmeklētāju apkalpošanas centrā.\n\n"
         "11. punkts. Par alkoholisko dzērienu tirdzniecības laika pagarināšanu Smilšu ielā 14\n"
         "Dome noraida SIA “Melnā Pūce” iesniegumu atļaut alkoholisko dzērienu tirdzniecību bārā Smilšu ielā 14 līdz plkst. 4.00 piektdienās "
         "un sestdienās. Atteikuma pamatā ir 23 iedzīvotāju sūdzības par troksni šajā adresē pēdējā gada laikā, ko reģistrējusi pašvaldības "
         "policija. Atļautais darba laiks paliek līdz plkst. 2.00.\n\n"
         "15. punkts. Par koka dzīvojamo māju tehniskās apsekošanas pienākumu\n"
         "Dome pieņem saistošos noteikumus, kas nosaka, ka līdz 1940. gadam būvētu koka īres namu īpašniekiem Āgenskalnā un Grīziņkalnā līdz "
         "nākamā gada 30. jūnijam Rīgas Būvvaldē jāiesniedz ēkas tehniskās apsekošanas atzinums. Īpašnieki, kuri atzinumu iesniegs līdz "
         "31. martam, varēs saņemt līdzfinansējumu 50 % apmērā no apsekošanas izmaksām, bet ne vairāk kā 1200 eiro.\n\n"
         "22. punkts. Dažādi\n"
         "Deputāti informēti par ziemas uzkopšanas darbu gaitu un par sabiedriskā transporta kustības sarakstu izmaiņām svētku dienās.\n")},

    {"key": "rix-buvvalde-2026-12", "city": "rix",
     "body": "Rīgas Būvvalde",
     "kind": "register",
     "title": "Pieņemto būvniecības ieceru un izsniegto būvatļauju reģistrs",
     "title_en": "Register of accepted building plans and issued building permits",
     "days_ago": 3, "pages": 142, "lang": "lv",
     "text": (
         "RĪGAS BŪVVALDE\nPieņemto būvniecības ieceru un izsniegto būvatļauju reģistrs\n"
         "Reģistrā iekļauti lēmumi, kas pieņemti pārskata periodā. Ar būvniecības ieceru dokumentiem var iepazīties Būvniecības informācijas "
         "sistēmā. Būvatļaujas un lēmumus par būvniecības ieceres akceptu var apstrīdēt viena mēneša laikā no to publicēšanas dienas.\n\n"
         "Nr. 112. Jauniela 25\n"
         "Izsniegta būvatļauja SIA “Dzintara Nams” ēkas fasādes restaurācijai un koka logu atjaunošanai Jaunielā 25, kas atrodas Rīgas "
         "vēsturiskā centra teritorijā un ir vietējās nozīmes arhitektūras piemineklis. Saskaņojums saņemts no Nacionālās kultūras mantojuma "
         "pārvaldes. Darbu laikā uz ietves paredzētas sastatnes no marta līdz jūlijam, atstājot gājējiem 1,2 metrus platu eju.\n\n"
         "Nr. 113. Miera iela 41\n"
         "Saņemts SIA “Kanēļa Virtuve” būvniecības ieceres iesniegums restorāna virtuves pārbūvei Miera ielā 41, paredzot jaunu ventilācijas "
         "izplūdes kanālu pagalma pusē, kas paceļas 1,5 metrus virs jumta. Iecere ir izskatīšanā; trešās personas, kuru tiesības var tikt "
         "skartas, iebildumus var iesniegt Rīgas Būvvaldē 20 dienu laikā.\n\n"
         "Nr. 114. Mārupes iela 19\n"
         "Izsniegta būvatļauja SIA “Pārdaugavas Mājokļi” divstāvu koka dzīvojamās ēkas nojaukšanai Mārupes ielā 19 un piecstāvu daudzdzīvokļu "
         "mājas ar 24 dzīvokļiem būvniecībai. Ēka nav kultūras piemineklis, taču atrodas Āgenskalna apbūves aizsardzības teritorijā, tāpēc "
         "būvatļauja izsniegta ar nosacījumu saglabāt esošo būvlaidi gar ielu.\n\n"
         "Nr. 115. Daugavgrīvas iela 54 k-3\n"
         "Izsniegta būvatļauja SIA “Baltijas Elektromontāža Plus” jaunas 20/0,4 kV transformatoru apakšstacijas būvniecībai un 380 metrus "
         "garas kabeļu līnijas izbūvei ietvē. Darbu laikā gājēju kustība tiks novirzīta uz ielas pretējo pusi, un divas autobusa pieturas tiks "
         "pārceltas par 60 metriem.\n\n"
         "Nr. 116. Tērbatas iela 14\n"
         "Akceptēta būvniecības iecere dzīvokļa pārplānošanai trešajā stāvā bez nesošo konstrukciju izmaiņām. Ēkas ārējais izskats netiek mainīts.\n\n"
         "Nr. 117. Brīvības gatve 300\n"
         "Akceptēta būvniecības iecere vienstāva tirdzniecības paviljona novietošanai uz laiku līdz pieciem gadiem.\n")},

    {"key": "rix-attistiba-2026-12", "city": "rix",
     "body": "Pilsētas attīstības komiteja",
     "kind": "agenda",
     "title": "Pilsētas attīstības komitejas sēdes darba kārtība",
     "title_en": "Agenda of the City Development Committee meeting",
     "days_ago": 5, "pages": 96, "lang": "lv",
     "text": (
         "RĪGAS VALSTSPILSĒTAS DOMES PILSĒTAS ATTĪSTĪBAS KOMITEJA\nSēdes darba kārtība\n"
         "Sēde notiks klātienē un attālināti. Lēmumprojekti un to pielikumi pieejami komitejas sekretariātā.\n\n"
         "1. Par darba kārtības apstiprināšanu.\n\n"
         "2. Informācija par Rīgas teritorijas plānojuma grozījumu izstrādes gaitu.\n\n"
         "3. Par lokālplānojuma Kalnciema ielā 37 nodošanu publiskajai apspriešanai\n"
         "Komitejai tiek ierosināts nodot publiskajai apspriešanai lokālplānojuma redakciju, kas zemesgabalā Kalnciema ielā 37 paredz mainīt "
         "funkcionālo zonējumu no rūpnieciskās apbūves teritorijas uz jauktas centra apbūves teritoriju, pieļaujot ēkas līdz 7 stāviem un 180 "
         "dzīvokļiem. Publiskās apspriešanas laikā tiks rīkota sanāksme klātienē Āgenskalnā. Lokālplānojuma ierosinātājs ir SIA “Kalnciema "
         "Pagalmi”.\n\n"
         "4. Par detālplānojuma Maskavas ielā 118 apstiprināšanu\n"
         "Ierosināts apstiprināt detālplānojumu Maskavas ielā 118, kas paredz bijušās noliktavas teritorijā izbūvēt četras daudzdzīvokļu ēkas "
         "ar 312 dzīvokļiem un publisku laukumu gar Daugavas krastu. Publiskās apspriešanas laikā saņemts 41 iebildums, galvenokārt par "
         "satiksmes slodzi Maskavas ielā.\n\n"
         "5. Par zemes vienību apvienošanu Gogoļa ielā.\n\n"
         "6. Par koku ciršanu Nīcgales ielā\n"
         "Ierosināts atļaut nocirst sešus kokus, četras liepas un divas kļavas, Nīcgales ielas posmā pie Āgenskalna tirgus, lai izbūvētu jaunu "
         "ietvi un velonovietni, ar nosacījumu, ka apkaimē tiek iestādīti 18 jauni koki. Koku ciršanas atļaujas izsniegšanai nepieciešama "
         "publiskā apspriešana, kuras laikā iedzīvotāji var iesniegt priekšlikumus.\n\n"
         "7. Par Āgenskalna koka apbūves saglabāšanas vadlīnijām\n"
         "Komitejai tiek iesniegts lēmuma projekts par vadlīnijām, kas Āgenskalna koka apbūvē, tostarp Ernestīnes ielā, aizliedz uz ielas "
         "fasādēm nomainīt koka logus pret plastmasas logiem un nosaka, ka fasādes krāsojums jāsaskaņo ar Rīgas Būvvaldi. Ēku īpašnieki varēs "
         "pieteikties pašvaldības līdzfinansējumam līdz 10 000 eiro koka fasāžu atjaunošanai.\n\n"
         "8. Dažādi.\n")},

    {"key": "rix-satiksme-2026-12", "city": "rix",
     "body": "Satiksmes departaments",
     "kind": "notice",
     "title": "Paziņojums par satiksmes ierobežojumiem un izmaiņām",
     "title_en": "Notice of traffic restrictions and changes",
     "days_ago": 1, "pages": 48, "lang": "lv",
     "text": (
         "RĪGAS VALSTSPILSĒTAS PAŠVALDĪBAS SATIKSMES DEPARTAMENTS\nPaziņojums par satiksmes ierobežojumiem un izmaiņām\n"
         "Satiksmes departaments informē par plānotajiem satiksmes organizācijas ierobežojumiem un izmaiņām. Aicinām iedzīvotājus un "
         "uzņēmējus savlaicīgi plānot pārvietošanos un preču piegādes.\n\n"
         "1. Kaļķu iela: bruģa seguma atjaunošana\n"
         "No nākamā mēneša 5. datuma Kaļķu ielā posmā no Vaļņu ielas līdz Meistaru ielai tiks atjaunots bruģa segums. Darbi notiks sešas "
         "nedēļas, no plkst. 7.00 līdz 19.00; gājēju kustība tiks nodrošināta pa vienu ietves pusi, bet preču piegāde veikaliem atļauta tikai "
         "no plkst. 6.00 līdz 10.00 caur Meistaru ielu. Komersanti, kuriem nepieciešama cita piegādes kārtība, var iesniegt pieteikumu "
         "Satiksmes departamentā 10 dienu laikā.\n\n"
         "2. Miera iela: tramvaja sliežu nomaiņa\n"
         "Miera ielā posmā no Tallinas ielas līdz Hospitāļu ielai tiks nomainītas tramvaja sliedes. Darbu laikā, aptuveni astoņas nedēļas, "
         "tramvaja maršruts tiks aizstāts ar autobusu, bet autotransporta kustība būs atļauta tikai vienā virzienā no centra. Ietves paliks "
         "atvērtas, un piekļuve uzņēmumiem tiks nodrošināta visā darbu laikā. Iedzīvotāju informatīvā sanāksme notiks nedēļu pirms darbu sākuma.\n\n"
         "3. Bruņinieku iela: maksas autostāvvietu zona\n"
         "No 1. februāra Bruņinieku ielā posmā no Krišjāņa Barona ielas līdz Miera ielai tiks ieviesta maksas autostāvvietu zona ar maksu "
         "1,20 eiro stundā darba dienās no plkst. 8.00 līdz 20.00. Iedzīvotāji, kuru deklarētā dzīvesvieta ir šajā posmā, varēs saņemt "
         "iedzīvotāja atļauju par 10 eiro mēnesī. Priekšlikumus par zonas robežām var iesniegt līdz šā mēneša beigām.\n\n"
         "4. Brīvības gatve: luksoforu regulēšana\n"
         "Brīvības gatves krustojumos Teikā tiks pārregulēti luksofori, lai samazinātu sastrēgumus rīta stundās. Darbi notiks naktīs, "
         "neierobežojot kustību dienas laikā.\n")},

    {"key": "rix-noteikumi-2026-11", "city": "rix",
     "body": "Rīgas valstspilsētas dome",
     "kind": "bylaw",
     "title": "Saistošie noteikumi Nr. RD-26-212 “Par āra terasēm un publiskiem pasākumiem publiskajā ārtelpā”",
     "title_en": "Bylaw No. RD-26-212 on outdoor terraces and public events in public space",
     "days_ago": 27, "pages": 58, "lang": "lv",
     "text": (
         "RĪGAS VALSTSPILSĒTAS DOME\nSaistošie noteikumi Nr. RD-26-212\n"
         "“Par āra terasēm un publiskiem pasākumiem publiskajā ārtelpā”\n\n"
         "1. Noteikumi nosaka kārtību, kādā publiskajā ārtelpā izvieto āra terases un vasaras kafejnīcas un rīko publiskus pasākumus.\n\n"
         "3. Āra terase drīkst darboties no plkst. 8.00 līdz 23.00. Gājējiem jānodrošina vismaz 1,5 metrus plata brīva eja.\n\n"
         "5. Iebildumus un priekšlikumus par 2. pielikumā minētajiem pieteikumiem iedzīvotāji var iesniegt 40 dienu laikā no šo noteikumu "
         "publicēšanas; pieteikumus izskatīs Pilsētas attīstības komitejas sēdē.\n\n"
         "2. pielikums. Nākamās sezonas pieteikumi\n"
         "12.4. SIA “Rātsnama Kafija” pieteikusi āra terasi 40 vietām Doma laukumā 6, laukuma dienvidaustrumu malā, no 15. aprīļa līdz "
         "15. oktobrim. Terases aizņemtā platība ir 96 kvadrātmetri; konstrukcijas jāsaskaņo ar Rīgas Būvvaldi, ievērojot Rīgas vēsturiskā "
         "centra saglabāšanas prasības.\n\n"
         "12.7. SIA “Zaļā Tējkanna” pieteikusi vasaras kafejnīcu 24 vietām pie Miera ielas 52, uz ietves un divu autostāvvietu vietā, ar darba "
         "laiku līdz plkst. 23.00.\n\n"
         "14.2. Publisks pasākums: ielu koncerti Šķūņu ielā pie nama Nr. 8 katru sestdienu no maija līdz septembrim, no plkst. 18.00 līdz 22.00, "
         "ar skaņas pastiprināšanu līdz 75 decibeliem.\n\n"
         "14.5. Publisks pasākums: apkaimes svētki “Miera ielas pagalmi” Hospitāļu ielā 3 un pieguļošajos pagalmos, divas dienas jūnijā, ar "
         "skatuvi un mūziku līdz plkst. 23.00.\n\n"
         "15.1. SIA “Ziemeļu Brūzis” lūdz atļauju tirgot alkoholiskos dzērienus āra terasē Tallinas ielā 87 līdz plkst. 1.00 piektdienās un "
         "sestdienās.\n\n"
         "20. Noteikumi stājas spēkā nākamajā dienā pēc to publicēšanas oficiālajā izdevumā.\n")},
]


FINDINGS: list = [
    # ====================================================== Montréal: Plateau minutes
    {"paper": "mtl-plateau-2026-11", "ref": "HT-MTL-0417",
     "title": "Terrace permit requested for 18 seats on Rue Saint-Denis",
     "summary": "Café Lune inc. asked to run an 18-seat café terrace on the sidewalk in front of 4517 Rue Saint-Denis from 1 May to 31 October. "
                "A 1.8 m walking corridor would stay free. The borough has not decided yet and accepts written comments for 14 days.",
     "topic": "terraces", "status": "requested",
     "address": "4517 Rue Saint-Denis", "lat": 45.5244, "lng": -73.5816,
     "borough": "Le Plateau-Mont-Royal", "page": 37,
     "excerpt": "CONSIDÉRANT la demande déposée par Café Lune inc. pour l'exploitation d'un café-terrasse de 18 places devant le 4517, rue Saint-Denis, "
                "du 1er mai au 31 octobre; CONSIDÉRANT que l'aménagement proposé conserve un corridor piéton libre de 1,8 mètre.",
     "hit": "café-terrasse de 18 places devant le 4517, rue Saint-Denis",
     "facts": [["Applicant", "Café Lune inc."], ["Seats", "18"], ["Season", "1 May to 31 October"], ["Free sidewalk", "1.8 m"]],
     "hearing_in_days": 21, "deadline_in_days": 8,
     "action": "If the terrace would block your entrance or delivery spot, write to the borough secretary before the deadline and give your address.",
     "contact": "Secrétariat d'arrondissement du Plateau-Mont-Royal"},

    {"paper": "mtl-plateau-2026-11", "ref": "HT-MTL-0418",
     "title": "Saint-Denis closed to cars for a four-day street event in June",
     "summary": "The borough adopted an order closing Rue Saint-Denis between Rachel and Mont-Royal from 11 to 14 June, 11:00 to 23:00. "
                "Amplified sound is allowed until 22:30. The organiser must notify residents and shops at least 10 days before.",
     "topic": "noise", "status": "adopted",
     "address": "Rue Saint-Denis between Rue Rachel Est and Avenue du Mont-Royal Est", "lat": 45.5233, "lng": -73.5800,
     "borough": "Le Plateau-Mont-Royal", "page": 88,
     "excerpt": "Il est résolu d'édicter une ordonnance autorisant, du 11 au 14 juin, la fermeture de la rue Saint-Denis entre la rue Rachel Est et "
                "l'avenue du Mont-Royal Est, de 11 h à 23 h, ainsi que l'émission de bruit d'appareils sonores jusqu'à 22 h 30, conformément au "
                "Règlement sur le bruit (R.R.V.M., c. B-3).",
     "hit": "l'émission de bruit d'appareils sonores jusqu'à 22 h 30",
     "facts": [["Dates", "11 to 14 June"], ["Street closed", "11:00 to 23:00"], ["Amplified sound", "until 22:30"],
               ["Organiser", "Regroupement des commerçants Saint-Denis Nord"]],
     "hearing_in_days": None, "deadline_in_days": None,
     "action": "Nothing to file. Plan deliveries around the closure; restaurants on the stretch can ask the organiser about extra terrace space.",
     "contact": "Secrétariat d'arrondissement du Plateau-Mont-Royal"},

    {"paper": "mtl-plateau-2026-11", "ref": "HT-MTL-0421",
     "title": "Minor variance for a rear extension at 1187 Rue Marie-Anne Est",
     "summary": "The owner wants to extend the building into the back yard, covering 72% of the lot where the zoning bylaw allows 70%. "
                "The planning committee supports it if the two maples in the yard are kept. Council decides at its next meeting.",
     "topic": "permits", "status": "proposed",
     "address": "1187 Rue Marie-Anne Est", "lat": 45.5232, "lng": -73.5795,
     "borough": "Le Plateau-Mont-Royal", "page": 121,
     "excerpt": "Le conseil annonce qu'il statuera lors de sa prochaine séance sur une demande de dérogation mineure visant à autoriser l'agrandissement "
                "en cour arrière du bâtiment situé au 1187, rue Marie-Anne Est, propriété de Habitations Rivard s.e.n.c., avec un taux d'implantation "
                "de 72 % alors que le règlement d'urbanisme 01-277 prévoit un maximum de 70 %.",
     "hit": "un taux d'implantation de 72 %",
     "facts": [["Owner", "Habitations Rivard s.e.n.c."], ["Lot coverage asked", "72%"], ["Allowed", "70%"], ["Condition", "keep 2 maples"]],
     "hearing_in_days": 22, "deadline_in_days": 21,
     "action": "Neighbours who share the back lane can speak at the next council meeting or send written comments to the borough secretary first.",
     "contact": "Secrétariat d'arrondissement du Plateau-Mont-Royal"},

    {"paper": "mtl-plateau-2026-11", "ref": "HT-MTL-0422",
     "title": "Bar on Rue Saint-Hubert asks to stay open until 3:00 on weekends",
     "summary": "Le Hibou Gris s.e.n.c. applied to run a 64-seat bar on the ground floor of 4381 Rue Saint-Hubert, open until 3:00 on Fridays and Saturdays. "
                "A 15-day written consultation comes first. The planning committee wants the shared walls soundproofed.",
     "topic": "liquor", "status": "proposed",
     "address": "4381 Rue Saint-Hubert", "lat": 45.5238, "lng": -73.5765,
     "borough": "Le Plateau-Mont-Royal", "page": 134,
     "excerpt": "Une demande d'usage conditionnel est déposée par Le Hibou Gris s.e.n.c. afin d'exploiter un bar de 64 places au rez-de-chaussée du "
                "4381, rue Saint-Hubert, avec des heures d'exploitation prolongées jusqu'à 3 h les vendredis et samedis.",
     "hit": "heures d'exploitation prolongées jusqu'à 3 h les vendredis et samedis",
     "facts": [["Applicant", "Le Hibou Gris s.e.n.c."], ["Seats", "64"], ["Closing time asked", "3:00, Fri and Sat"]],
     "hearing_in_days": 30, "deadline_in_days": 15,
     "action": "Send a written comment during the 15-day consultation, for example asking for soundproofing or an earlier closing time.",
     "contact": "Secrétariat d'arrondissement du Plateau-Mont-Royal"},

    {"paper": "mtl-plateau-2026-11", "ref": "HT-MTL-0424",
     "title": "24 paid parking spaces on Rue Duluth Est removed for a bike lane",
     "summary": "Council voted to remove 24 paid parking spaces on the north side of Rue Duluth Est between Saint-Denis and Saint-Hubert for a two-way bike lane. "
                "Two 15-minute delivery zones will be created in front of shops. Line painting is planned for spring.",
     "topic": "transit", "status": "adopted",
     "address": "Rue Duluth Est between Rue Saint-Denis and Rue Saint-Hubert", "lat": 45.5205, "lng": -73.5770,
     "borough": "Le Plateau-Mont-Royal", "page": 162,
     "excerpt": "Il est résolu de retirer 24 cases de stationnement tarifé du côté nord de la rue Duluth Est, entre la rue Saint-Denis et la rue "
                "Saint-Hubert, afin d'aménager une voie cyclable bidirectionnelle, et de créer deux zones de livraison de 15 minutes devant les commerces.",
     "hit": "retirer 24 cases de stationnement tarifé",
     "facts": [["Spaces removed", "24, north side"], ["New", "two-way bike lane"], ["Delivery zones", "2 x 15 minutes"], ["Work", "spring"]],
     "hearing_in_days": -6, "deadline_in_days": None,
     "action": "The vote is done. If your deliveries use this block, ask the borough where the two delivery zones will be painted.",
     "contact": "Secrétariat d'arrondissement du Plateau-Mont-Royal"},

    # ====================================================== Montréal: executive committee agenda
    {"paper": "mtl-ce-2026-12", "ref": "HT-MTL-0430",
     "title": "Water main and sidewalks on Rue Rachel Est rebuilt for 14 weeks",
     "summary": "The executive committee is set to give Excavations Boréal ltée a contract worth 3,418,650 dollars to rebuild the water main and sidewalks "
                "on Rachel Est between Saint-Denis and Saint-Hubert. Work starts in spring and lasts 14 weeks, with eastbound traffic only and shop access kept.",
     "topic": "roadworks", "status": "scheduled",
     "address": "Rue Rachel Est between Rue Saint-Denis and Rue Saint-Hubert", "lat": 45.5226, "lng": -73.5790,
     "borough": "Le Plateau-Mont-Royal", "page": 23,
     "excerpt": "Accorder un contrat à Excavations Boréal ltée pour la reconstruction de la conduite d'eau secondaire et des trottoirs de la rue "
                "Rachel Est, entre la rue Saint-Denis et la rue Saint-Hubert. Les travaux, d'une durée de 14 semaines, débuteront au printemps; la "
                "circulation sera maintenue en direction est seulement et l'accès aux commerces sera assuré en tout temps.",
     "hit": "Les travaux, d'une durée de 14 semaines, débuteront au printemps",
     "facts": [["Contractor", "Excavations Boréal ltée"], ["Cost", "3,418,650 dollars"], ["Duration", "14 weeks from spring"], ["Traffic", "eastbound only"]],
     "hearing_in_days": 1, "deadline_in_days": None,
     "action": "No comment period. Plan terrace and delivery changes for spring; the city must keep access to every shop open.",
     "contact": "Comité exécutif de Montréal, Service du greffe"},

    {"paper": "mtl-ce-2026-12", "ref": "HT-MTL-0431",
     "title": "Night roadworks on Rue de la Commune Ouest, 22:00 to 6:00 for nine weeks",
     "summary": "Pavages Rive-Nord inc. would repave the cobblestones and sidewalks of Rue de la Commune Ouest between McGill and Saint-Sulpice at night. "
                "The westbound lane closes fully for nine weeks. Residents must get written notice at least seven days before work starts.",
     "topic": "roadworks", "status": "scheduled",
     "address": "Rue de la Commune Ouest between Rue McGill and Rue Saint-Sulpice", "lat": 45.5006, "lng": -73.5550,
     "borough": "Ville-Marie (Vieux-Montréal)", "page": 31,
     "excerpt": "Accorder un contrat à Pavages Rive-Nord inc. pour la réfection de la chaussée en pavés et des trottoirs de la rue de la Commune Ouest, "
                "entre la rue McGill et la rue Saint-Sulpice. Les travaux seront réalisés de nuit, de 22 h à 6 h, pendant neuf semaines, avec la "
                "fermeture complète de la voie en direction ouest.",
     "hit": "de nuit, de 22 h à 6 h, pendant neuf semaines",
     "facts": [["Contractor", "Pavages Rive-Nord inc."], ["Hours", "22:00 to 6:00"], ["Duration", "9 weeks"], ["Cost", "2,106,400 dollars"]],
     "hearing_in_days": 1, "deadline_in_days": None,
     "action": "Hotels facing the street should warn guests and ask the city for the exact start date once the seven-day notice is sent.",
     "contact": "Comité exécutif de Montréal, Service du greffe"},

    {"paper": "mtl-ce-2026-12", "ref": "HT-MTL-0433",
     "title": "Bike express lane on Boulevard Rosemont would remove 112 parking spaces",
     "summary": "The city proposes extending the express bike network on Boulevard Rosemont between 1re and 8e Avenue. "
                "The design removes 112 street parking spaces and plants 60 trees. A public information session comes before final approval.",
     "topic": "transit", "status": "proposed",
     "address": "Boulevard Rosemont between 1re Avenue and 8e Avenue", "lat": 45.5512, "lng": -73.5765,
     "borough": "Rosemont–La Petite-Patrie", "page": 58,
     "excerpt": "Le concept prévoit le retrait de 112 cases de stationnement sur rue et la plantation de 60 arbres; une séance "
                "d'information publique sera tenue avant l'approbation finale.",
     "hit": "le retrait de 112 cases de stationnement sur rue",
     "facts": [["Parking removed", "112 spaces"], ["Trees planted", "60"], ["Stretch", "1re to 8e Avenue"]],
     "hearing_in_days": 26, "deadline_in_days": 33,
     "action": "Go to the information session, or write to the city's planning service if your tenants rely on street parking.",
     "contact": "Service de l'urbanisme et de la mobilité, Ville de Montréal"},

    # ====================================================== Montréal: Rosemont minutes
    {"paper": "mtl-rosemont-2026-11", "ref": "HT-MTL-0440",
     "title": "Targeted inspection of 46 rental buildings on 3e Avenue",
     "summary": "Rosemont approved targeted inspections of 46 rental buildings on 3e Avenue between Masson and Rosemont under the housing bylaw 03-096. "
                "Owners get written notice at least 10 days before a visit and have 60 days to fix any problem found.",
     "topic": "housing", "status": "adopted",
     "address": "3e Avenue between Rue Masson and Boulevard Rosemont", "lat": 45.5466, "lng": -73.5706,
     "borough": "Rosemont–La Petite-Patrie", "page": 19,
     "excerpt": "Il est résolu d'approuver un programme d'inspection ciblée de 46 immeubles locatifs de la 3e Avenue, entre la rue Masson et le "
                "boulevard Rosemont, en vertu du Règlement sur la salubrité, l'entretien et la sécurité des logements (03-096).",
     "hit": "inspection ciblée de 46 immeubles locatifs",
     "facts": [["Buildings", "46"], ["Notice before visit", "10 days"], ["Time to fix", "60 days"], ["Bylaw", "03-096"]],
     "hearing_in_days": None, "deadline_in_days": None,
     "action": "Landlords on this stretch: check smoke detectors, moisture and pests now, and watch the mail for the inspection notice.",
     "contact": "Secrétariat d'arrondissement de Rosemont–La Petite-Patrie"},

    {"paper": "mtl-rosemont-2026-11", "ref": "HT-MTL-0441",
     "title": "Rosemont local services tax up 2.1% next year",
     "summary": "The borough set its services tax at 0.0525 dollars per 100 dollars of assessed value, 2.1% more than this year. "
                "On a triplex assessed at 600,000 dollars that is 315 dollars a year. The money goes to park upkeep and lane repairs.",
     "topic": "budget", "status": "adopted",
     "address": "Boulevard Rosemont (applies borough-wide)", "lat": 45.5490, "lng": -73.5740,
     "borough": "Rosemont–La Petite-Patrie", "page": 41,
     "excerpt": "Le conseil adopte le Règlement sur la taxe relative aux services (exercice financier 2027), fixant le taux à 0,0525 $ par 100 $ "
                "d'évaluation foncière pour tous les immeubles imposables de l'arrondissement, soit une hausse de 2,1 % par rapport à l'exercice précédent.",
     "hit": "0,0525 $ par 100 $ d'évaluation foncière",
     "facts": [["Rate", "0.0525 dollars per 100 dollars"], ["Change", "+2.1%"], ["On a 600,000 dollar triplex", "315 dollars a year"], ["Revenue", "9.4 million dollars"]],
     "hearing_in_days": None, "deadline_in_days": None,
     "action": "Nothing to file. Add the new amount to next year's building budget.",
     "contact": "Secrétariat d'arrondissement de Rosemont–La Petite-Patrie"},

    {"paper": "mtl-rosemont-2026-11", "ref": "HT-MTL-0442",
     "title": "Four storeys could be allowed on Rue Masson, up from three",
     "summary": "A first draft bylaw would allow 4-storey buildings on Rue Masson between 1re and 6e Avenue if the ground floor stays commercial. "
                "A 15-day written consultation follows the public notice, and a public meeting is planned next month.",
     "topic": "zoning", "status": "proposed",
     "address": "Rue Masson between 1re Avenue and 6e Avenue", "lat": 45.5455, "lng": -73.5690,
     "borough": "Rosemont–La Petite-Patrie", "page": 74,
     "excerpt": "Le conseil adopte le premier projet de règlement 01-279-88 visant à autoriser des bâtiments de 4 étages, au lieu de 3, sur la rue "
                "Masson entre la 1re Avenue et la 6e Avenue, à la condition que le rez-de-chaussée soit occupé par un usage commercial.",
     "hit": "bâtiments de 4 étages, au lieu de 3, sur la rue Masson",
     "facts": [["Draft bylaw", "01-279-88"], ["Height", "4 storeys instead of 3"], ["Condition", "shops on the ground floor"]],
     "hearing_in_days": 24, "deadline_in_days": 19,
     "action": "Send a written comment during the 15-day consultation or speak at next month's public meeting.",
     "contact": "Secrétariat d'arrondissement de Rosemont–La Petite-Patrie"},

    {"paper": "mtl-rosemont-2026-11", "ref": "HT-MTL-0443",
     "title": "Green lane: 14 trees for the lane between 3e and 4e Avenue",
     "summary": "The borough granted 38,500 dollars to a residents' committee to green the lane between 3e and 4e Avenue north of Masson. "
                "210 square metres of asphalt come out and 14 trees go in. An on-site meeting with neighbours comes before the work.",
     "topic": "trees", "status": "granted",
     "address": "Lane between 3e Avenue and 4e Avenue, north of Rue Masson", "lat": 45.5480, "lng": -73.5700,
     "borough": "Rosemont–La Petite-Patrie", "page": 96,
     "excerpt": "Le conseil accorde une contribution financière de 38 500 $ au Comité citoyen de la ruelle Masson-Rosemont pour le verdissement de la "
                "ruelle située entre la 3e Avenue et la 4e Avenue, au nord de la rue Masson, comprenant le retrait de 210 mètres carrés d'asphalte et "
                "la plantation de 14 arbres.",
     "hit": "le retrait de 210 mètres carrés d'asphalte et la plantation de 14 arbres",
     "facts": [["Grant", "38,500 dollars"], ["Asphalt removed", "210 m2"], ["Trees", "14"], ["Group", "Comité citoyen de la ruelle Masson-Rosemont"]],
     "hearing_in_days": 17, "deadline_in_days": None,
     "action": "If your garage or parking opens onto this lane, go to the on-site meeting to keep vehicle access in the plan.",
     "contact": "Secrétariat d'arrondissement de Rosemont–La Petite-Patrie"},

    {"paper": "mtl-rosemont-2026-11", "ref": "HT-MTL-0444",
     "title": "Demolition of a duplex at 2785 Rue Beaubien Est for 28 flats",
     "summary": "Immobilier Cormier & Fils inc. wants to demolish the duplex at 2785 Rue Beaubien Est and build 6 storeys with 28 homes. "
                "The demolition review committee will hear it in public. Objections must be in writing within 10 days of the public notice.",
     "topic": "permits", "status": "under_review",
     "address": "2785 Rue Beaubien Est", "lat": 45.5528, "lng": -73.5770,
     "borough": "Rosemont–La Petite-Patrie", "page": 112,
     "excerpt": "Le comité d'étude des demandes de démolition entendra, lors d'une séance publique, la demande d'Immobilier Cormier & Fils inc. visant "
                "la démolition du duplex situé au 2785, rue Beaubien Est et la construction d'un immeuble de 6 étages comprenant 28 logements.",
     "hit": "la démolition du duplex situé au 2785, rue Beaubien Est",
     "facts": [["Applicant", "Immobilier Cormier & Fils inc."], ["New building", "6 storeys, 28 homes"], ["Objections", "in writing, 10 days"]],
     "hearing_in_days": 18, "deadline_in_days": 8,
     "action": "To object, write to the borough secretary within the 10-day window; objectors can also speak at the committee hearing.",
     "contact": "Secrétariat d'arrondissement de Rosemont–La Petite-Patrie"},

    # ====================================================== Montréal: Ville-Marie agenda
    {"paper": "mtl-villemarie-2026-12", "ref": "HT-MTL-0450",
     "title": "Stone facade restoration at 371 Rue Saint-Paul Ouest, scaffolding 16 weeks",
     "summary": "Council will vote on plans to replace the windows and restore the grey stone facade of 371 Rue Saint-Paul Ouest in the heritage site. "
                "The owner plans scaffolding on the sidewalk for 16 weeks.",
     "topic": "heritage", "status": "proposed",
     "address": "371 Rue Saint-Paul Ouest", "lat": 45.5016, "lng": -73.5566,
     "borough": "Ville-Marie (Vieux-Montréal)", "page": 28,
     "excerpt": "Approuver, en vertu du titre VIII du Règlement d'urbanisme de l'arrondissement de Ville-Marie (01-282), les plans visant le "
                "remplacement des fenêtres et la restauration de la façade en pierre grise du 371, rue Saint-Paul Ouest, situé dans le site patrimonial "
                "de Montréal. Le requérant, Gestion Pierre-Grise inc., prévoit un échafaudage sur le trottoir pendant 16 semaines.",
     "hit": "un échafaudage sur le trottoir pendant 16 semaines",
     "facts": [["Owner", "Gestion Pierre-Grise inc."], ["Work", "windows and stone facade"], ["Scaffolding", "16 weeks"]],
     "hearing_in_days": 9, "deadline_in_days": 7,
     "action": "If the scaffolding would cover your entrance or sign, write to the borough secretary before the meeting to ask for a covered walkway.",
     "contact": "Secrétariat d'arrondissement de Ville-Marie"},

    {"paper": "mtl-villemarie-2026-12", "ref": "HT-MTL-0451",
     "title": "Nine-unit tourist residence asked for at 418 Rue Saint-Sulpice",
     "summary": "Séjours Vieux-Port inc. wants to run 9 short-term rental units at 418 Rue Saint-Sulpice, which needs a conditional use permit in Old Montréal. "
                "The planning committee recommends refusal because it would take rental homes off the market.",
     "topic": "short_term", "status": "under_review",
     "address": "418 Rue Saint-Sulpice", "lat": 45.5035, "lng": -73.5550,
     "borough": "Ville-Marie (Vieux-Montréal)", "page": 47,
     "excerpt": "Statuer sur une demande d'usage conditionnel de Séjours Vieux-Port inc. visant à autoriser l'exploitation d'une résidence de tourisme "
                "de 9 logements au 418, rue Saint-Sulpice, dans le secteur du Vieux-Montréal où cet usage n'est permis que par usage conditionnel.",
     "hit": "une résidence de tourisme de 9 logements",
     "facts": [["Applicant", "Séjours Vieux-Port inc."], ["Units", "9"], ["Planning committee", "recommends refusal"]],
     "hearing_in_days": 9, "deadline_in_days": 7,
     "action": "Speak during question period at the meeting or send a written comment to the borough secretary before it.",
     "contact": "Secrétariat d'arrondissement de Ville-Marie"},

    {"paper": "mtl-villemarie-2026-12", "ref": "HT-MTL-0452",
     "title": "Rue Notre-Dame Ouest closed for a winter event with sound until 23:00",
     "summary": "An order would close Notre-Dame Ouest between Saint-Sulpice and Saint-François-Xavier from 19 to 22 February for an outdoor event. "
                "Amplified sound runs 17:00 to 23:00 and set-up starts at 6:00 the day before.",
     "topic": "noise", "status": "scheduled",
     "address": "Rue Notre-Dame Ouest between Rue Saint-Sulpice and Rue Saint-François-Xavier", "lat": 45.5038, "lng": -73.5575,
     "borough": "Ville-Marie (Vieux-Montréal)", "page": 15,
     "excerpt": "Édicter une ordonnance permettant, dans le cadre de l'événement « Les Soirs de la Place d'Armes », la fermeture de la rue Notre-Dame "
                "Ouest entre la rue Saint-Sulpice et la rue Saint-François-Xavier et l'émission de bruit d'appareils sonores de 17 h à 23 h, du 19 au "
                "22 février.",
     "hit": "l'émission de bruit d'appareils sonores de 17 h à 23 h",
     "facts": [["Dates", "19 to 22 February"], ["Sound", "17:00 to 23:00"], ["Set-up", "from 6:00 the day before"]],
     "hearing_in_days": 9, "deadline_in_days": 7,
     "action": "Hotels can warn guests about evening noise, or ask council at the meeting for an earlier end time.",
     "contact": "Secrétariat d'arrondissement de Ville-Marie"},

    {"paper": "mtl-villemarie-2026-12", "ref": "HT-MTL-0453",
     "title": "32-seat terrace on two parking spaces in front of 142 Rue McGill",
     "summary": "Brasserie Quai-Gris inc. asked to put a 32-seat terrace in front of 142 Rue McGill from 15 April to 15 October, on a deck over two parking spaces. "
                "Written comments are accepted until the day before the council meeting.",
     "topic": "terraces", "status": "requested",
     "address": "142 Rue McGill", "lat": 45.4995, "lng": -73.5592,
     "borough": "Ville-Marie (Vieux-Montréal)", "page": 63,
     "excerpt": "Autoriser l'occupation du domaine public pour un café-terrasse de 32 places devant le 142, rue McGill, au bénéfice de Brasserie "
                "Quai-Gris inc., du 15 avril au 15 octobre, avec un platelage aménagé sur deux cases de stationnement.",
     "hit": "un café-terrasse de 32 places devant le 142, rue McGill",
     "facts": [["Applicant", "Brasserie Quai-Gris inc."], ["Seats", "32"], ["Season", "15 April to 15 October"], ["Parking used", "2 spaces"]],
     "hearing_in_days": 9, "deadline_in_days": 8,
     "action": "Write to the borough secretary before the meeting if the lost parking or the terrace noise would affect you.",
     "contact": "Secrétariat d'arrondissement de Ville-Marie"},

    # ====================================================== Montréal: OCPM notice
    {"paper": "mtl-ocpm-2026-11", "ref": "HT-MTL-0460",
     "title": "Public hearing on turning a former bus garage on Rue Jarry Est into 420 homes, 20 percent of them social housing, with a 1.2-hectare park",
     "summary": "The public consultation office will hear opinions on draft bylaw P-26-041 for the former bus garage site on Rue Jarry Est. "
                "The plan has 420 homes, 20% of them social housing, and a 1.2-hectare park. Written opinions are due seven days before the hearing.",
     "topic": "zoning", "status": "proposed",
     "address": "Rue Jarry Est, former bus garage site", "lat": 45.5470, "lng": -73.6185,
     "borough": "Villeray–Saint-Michel–Parc-Extension", "page": 9,
     "excerpt": "L'Office tiendra une séance d'audition des opinions sur le projet de règlement P-26-041 visant le redéveloppement du site de l'ancien "
                "garage d'autobus situé sur la rue Jarry Est, qui prévoit 420 logements, dont 20 % de logements sociaux, et un parc de 1,2 hectare.",
     "hit": "420 logements, dont 20 % de logements sociaux, et un parc de 1,2 hectare",
     "facts": [["Draft bylaw", "P-26-041"], ["Homes", "420"], ["Social housing", "20%"], ["Park", "1.2 ha"], ["Developer", "Développements Castelnau inc."]],
     "hearing_in_days": 16, "deadline_in_days": 9,
     "action": "Send a written opinion to the consultation office at least seven days before the hearing, or register to speak.",
     "contact": "Office de consultation publique de Montréal"},

    {"paper": "mtl-ocpm-2026-11", "ref": "HT-MTL-0461",
     "title": "14-storey rental tower at 1250 Rue Ottawa with 52 below-market units",
     "summary": "Draft bylaw P-26-052 would allow a 14-storey building at 1250 Rue Ottawa with 260 rental homes. "
                "52 of them would rent below 80% of the median market rent for 20 years.",
     "topic": "housing", "status": "proposed",
     "address": "1250 Rue Ottawa", "lat": 45.4940, "lng": -73.5610,
     "borough": "Le Sud-Ouest (Griffintown)", "page": 22,
     "excerpt": "L'Office consulte sur le projet de règlement P-26-052 autorisant un immeuble de 14 étages au 1250, rue Ottawa, comprenant 260 logements "
                "locatifs, dont 52 logements abordables dont le loyer sera maintenu sous 80 % du loyer médian du marché pendant 20 ans.",
     "hit": "52 logements abordables",
     "facts": [["Draft bylaw", "P-26-052"], ["Height", "14 storeys"], ["Rental homes", "260"], ["Below-market", "52 for 20 years"]],
     "hearing_in_days": 23, "deadline_in_days": 16,
     "action": "Submit a written opinion or register to speak at the consultation office.",
     "contact": "Office de consultation publique de Montréal"},

    {"paper": "mtl-ocpm-2026-11", "ref": "HT-MTL-0462",
     "title": "No added storeys on the old bank facades of Rue Saint-Jacques",
     "summary": "The draft special planning programme for Old Montréal would ban any added storey visible from Rue Saint-Jacques between McGill and Place d'Armes. "
                "Original signs on the old bank buildings would have to be kept.",
     "topic": "heritage", "status": "proposed",
     "address": "Rue Saint-Jacques between Rue McGill and Place d'Armes", "lat": 45.5030, "lng": -73.5615,
     "borough": "Ville-Marie (Vieux-Montréal)", "page": 37,
     "excerpt": "Le projet de PPU propose de protéger les façades des anciennes banques de la rue Saint-Jacques, entre la rue McGill et la place d'Armes, "
                "en interdisant tout ajout d'étage visible depuis la rue et en exigeant la conservation des enseignes d'origine.",
     "hit": "en interdisant tout ajout d'étage visible depuis la rue",
     "facts": [["Plan", "PPU du Vieux-Montréal (draft)"], ["Rule", "no visible added storey"], ["Signs", "originals kept"]],
     "hearing_in_days": 12, "deadline_in_days": 10,
     "action": "Owners planning a rooftop addition should send a written opinion before the deadline or attend the information evening.",
     "contact": "Office de consultation publique de Montréal"},

    # ====================================================== Riga: Dome minutes
    {"paper": "rix-dome-2026-11", "ref": "HT-RIX-0501",
     "title": "Higher property tax of 1.5% for rental houses left mostly empty",
     "summary": "The council kept the property tax on homes at 0.2% of cadastral value. "
                "Rental buildings where more than half the flats are empty with no declared residents for over 12 months pay 1.5%. Bills arrive by mid-February.",
     "topic": "budget", "status": "adopted",
     "address": "Nometņu iela (Riga-wide rate)", "lat": 56.9399, "lng": 24.0788,
     "borough": "Āgenskalns", "page": 44,
     "excerpt": "Dome nolemj saglabāt nekustamā īpašuma nodokļa likmi dzīvojamām mājām un dzīvokļiem 0,2 % apmērā no kadastrālās vērtības. "
                "Īres namiem, kuros vairāk nekā puse dzīvokļu netiek izīrēta un nav deklarētu iedzīvotāju ilgāk par 12 mēnešiem, piemēro "
                "paaugstinātu likmi 1,5 % apmērā.",
     "hit": "paaugstinātu likmi 1,5 % apmērā",
     "facts": [["Homes", "0.2% of cadastral value"], ["Mostly empty rental houses", "1.5%"], ["Empty for", "over 12 months"], ["Vote", "38 for, 12 against"]],
     "hearing_in_days": None, "deadline_in_days": None,
     "action": "Nothing to file. If more than half of your flats are empty, register tenants or residents before the 12 months run out.",
     "contact": "Rīgas valstspilsētas pašvaldības Apmeklētāju apkalpošanas centrs"},

    {"paper": "rix-dome-2026-11", "ref": "HT-RIX-0502",
     "title": "Short-term rentals in Vecrīga may need a city registration number",
     "summary": "A draft bylaw would require every short-term rental listing in Vecrīga to show a city registration number from 1 March. "
                "The first checks would cover 14 buildings on Jauniela and Šķūņu iela. Fines would go up to 700 euros.",
     "topic": "short_term", "status": "proposed",
     "address": "Jauniela and Šķūņu iela (14 buildings)", "lat": 56.9489, "lng": 24.1052,
     "borough": "Vecrīga", "page": 102,
     "excerpt": "Dome nodod publiskajai apspriešanai saistošo noteikumu projektu, ar kuru no 1. marta katram īstermiņa īrei piedāvātam dzīvoklim "
                "Vecrīgā sludinājumā būtu jānorāda pašvaldības piešķirtais reģistrācijas numurs. Pirmajā pārbaužu kārtā paredzēts iekļaut 14 ēkas "
                "Jaunielā un Šķūņu ielā.",
     "hit": "jānorāda pašvaldības piešķirtais reģistrācijas numurs",
     "facts": [["From", "1 March"], ["First checks", "14 buildings"], ["Fine", "up to 700 euros"], ["Consultation", "4 weeks"]],
     "hearing_in_days": 34, "deadline_in_days": 20,
     "action": "Send comments to the council's client service centre during the four-week public consultation.",
     "contact": "Rīgas valstspilsētas pašvaldības Apmeklētāju apkalpošanas centrs"},

    {"paper": "rix-dome-2026-11", "ref": "HT-RIX-0503",
     "title": "Bar on Smilšu iela refused alcohol sales until 4:00",
     "summary": "The council refused SIA Melnā Pūce's request to sell alcohol until 4:00 on Fridays and Saturdays at Smilšu iela 14. "
                "Municipal police logged 23 noise complaints there in the past year. Closing time stays at 2:00.",
     "topic": "liquor", "status": "refused",
     "address": "Smilšu iela 14", "lat": 56.9502, "lng": 24.1066,
     "borough": "Vecrīga", "page": 187,
     "excerpt": "Dome noraida SIA “Melnā Pūce” iesniegumu atļaut alkoholisko dzērienu tirdzniecību bārā Smilšu ielā 14 līdz plkst. 4.00 piektdienās "
                "un sestdienās.",
     "hit": "līdz plkst. 4.00 piektdienās un sestdienās",
     "facts": [["Applicant", "SIA “Melnā Pūce”"], ["Asked", "until 4:00, Fri and Sat"], ["Complaints last year", "23"], ["Closing time", "stays 2:00"]],
     "hearing_in_days": None, "deadline_in_days": None,
     "action": "Nothing needed. If late noise continues after 2:00, report it to the municipal police.",
     "contact": "Rīgas valstspilsētas pašvaldības Apmeklētāju apkalpošanas centrs"},

    {"paper": "rix-dome-2026-11", "ref": "HT-RIX-0504",
     "title": "Owners of pre-1940 wooden rental houses must file a technical survey",
     "summary": "Owners of wooden rental houses built before 1940 in Āgenskalns and Grīziņkalns must file a technical survey with the Building Board by 30 June next year. "
                "Those who file by 31 March can get half the survey cost back, up to 1,200 euros.",
     "topic": "housing", "status": "adopted",
     "address": "Nometņu iela 51 and other pre-1940 wooden rental houses", "lat": 56.9408, "lng": 24.0802,
     "borough": "Āgenskalns", "page": 241,
     "excerpt": "Dome pieņem saistošos noteikumus, kas nosaka, ka līdz 1940. gadam būvētu koka īres namu īpašniekiem Āgenskalnā un Grīziņkalnā līdz "
                "nākamā gada 30. jūnijam Rīgas Būvvaldē jāiesniedz ēkas tehniskās apsekošanas atzinums.",
     "hit": "jāiesniedz ēkas tehniskās apsekošanas atzinums",
     "facts": [["Who", "owners of pre-1940 wooden rental houses"], ["File by", "30 June next year"], ["Co-funding", "50%, max 1,200 euros"], ["Co-funding deadline", "31 March"]],
     "hearing_in_days": None, "deadline_in_days": None,
     "action": "Book a certified building surveyor now and file the report with the Building Board by 31 March to get the co-funding.",
     "contact": "Rīgas Būvvalde"},

    # ====================================================== Riga: Building Board register
    {"paper": "rix-buvvalde-2026-12", "ref": "HT-RIX-0510",
     "title": "Facade and window restoration permit granted for Jauniela 25",
     "summary": "SIA Dzintara Nams got a building permit to restore the facade and wooden windows of Jauniela 25, a listed building. "
                "Scaffolding will stand on the sidewalk from March to July, leaving a 1.2 m passage.",
     "topic": "heritage", "status": "granted",
     "address": "Jauniela 25", "lat": 56.9485, "lng": 24.1042,
     "borough": "Vecrīga", "page": 12,
     "excerpt": "Izsniegta būvatļauja SIA “Dzintara Nams” ēkas fasādes restaurācijai un koka logu atjaunošanai Jaunielā 25, kas atrodas Rīgas "
                "vēsturiskā centra teritorijā un ir vietējās nozīmes arhitektūras piemineklis. Saskaņojums saņemts no Nacionālās kultūras mantojuma "
                "pārvaldes. Darbu laikā uz ietves paredzētas sastatnes no marta līdz jūlijam, atstājot gājējiem 1,2 metrus platu eju.",
     "hit": "fasādes restaurācijai un koka logu atjaunošanai",
     "facts": [["Applicant", "SIA “Dzintara Nams”"], ["Scaffolding", "March to July"], ["Passage left", "1.2 m"]],
     "hearing_in_days": None, "deadline_in_days": 27,
     "action": "The permit can be contested within a month of publication. Otherwise, plan guest arrivals around the scaffolding.",
     "contact": "Rīgas Būvvalde"},

    {"paper": "rix-buvvalde-2026-12", "ref": "HT-RIX-0511",
     "title": "Restaurant kitchen rebuild with a new rooftop vent at Miera iela 41",
     "summary": "SIA Kanēļa Virtuve applied to rebuild the restaurant kitchen at Miera iela 41 with a new exhaust duct in the courtyard, 1.5 m above the roof. "
                "Neighbours whose rights may be affected can object within 20 days.",
     "topic": "permits", "status": "under_review",
     "address": "Miera iela 41", "lat": 56.9630, "lng": 24.1380,
     "borough": "Centrs", "page": 31,
     "excerpt": "Saņemts SIA “Kanēļa Virtuve” būvniecības ieceres iesniegums restorāna virtuves pārbūvei Miera ielā 41, paredzot jaunu ventilācijas "
                "izplūdes kanālu pagalma pusē, kas paceļas 1,5 metrus virs jumta. Iecere ir izskatīšanā; trešās personas, kuru tiesības var tikt "
                "skartas, iebildumus var iesniegt Rīgas Būvvaldē 20 dienu laikā.",
     "hit": "jaunu ventilācijas izplūdes kanālu pagalma pusē",
     "facts": [["Applicant", "SIA “Kanēļa Virtuve”"], ["Work", "kitchen rebuild, courtyard exhaust"], ["Height above roof", "1.5 m"], ["Objections", "20 days"]],
     "hearing_in_days": None, "deadline_in_days": 17,
     "action": "If your windows face the courtyard, send an objection or a request about smell and noise to the Building Board within 20 days.",
     "contact": "Rīgas Būvvalde"},

    {"paper": "rix-buvvalde-2026-12", "ref": "HT-RIX-0512",
     "title": "Wooden house at Mārupes iela 19 to be demolished for 24 flats",
     "summary": "SIA Pārdaugavas Mājokļi got a permit to demolish a two-storey wooden house at Mārupes iela 19 and build five storeys with 24 flats. "
                "The site is in the Āgenskalns protection area, so the new building must keep the street line.",
     "topic": "permits", "status": "granted",
     "address": "Mārupes iela 19", "lat": 56.9356, "lng": 24.0778,
     "borough": "Āgenskalns", "page": 57,
     "excerpt": "Izsniegta būvatļauja SIA “Pārdaugavas Mājokļi” divstāvu koka dzīvojamās ēkas nojaukšanai Mārupes ielā 19 un piecstāvu daudzdzīvokļu "
                "mājas ar 24 dzīvokļiem būvniecībai.",
     "hit": "divstāvu koka dzīvojamās ēkas nojaukšanai",
     "facts": [["Applicant", "SIA “Pārdaugavas Mājokļi”"], ["Demolished", "2-storey wooden house"], ["New", "5 storeys, 24 flats"]],
     "hearing_in_days": None, "deadline_in_days": 27,
     "action": "Neighbours can contest the permit within one month of publication; after that, ask the builder for the work schedule.",
     "contact": "Rīgas Būvvalde"},

    {"paper": "rix-buvvalde-2026-12", "ref": "HT-RIX-0513",
     "title": "New transformer substation and 380 m of cable under the sidewalk",
     "summary": "SIA Baltijas Elektromontāža Plus got a permit for a new 20/0.4 kV transformer substation and a 380 m cable line under the sidewalk. "
                "Pedestrians will be sent to the other side of the street and two bus stops move by 60 m.",
     "topic": "permits", "status": "granted",
     "address": "Daugavgrīvas iela 54 k-3, transformatorapakšstacijas būvlaukums", "lat": 56.9524, "lng": 24.0571,
     "borough": "Iļģuciems", "page": 88,
     "excerpt": "Izsniegta būvatļauja SIA “Baltijas Elektromontāža Plus” jaunas 20/0,4 kV transformatoru apakšstacijas būvniecībai un 380 metrus "
                "garas kabeļu līnijas izbūvei ietvē. Darbu laikā gājēju kustība tiks novirzīta uz ielas pretējo pusi, un divas autobusa pieturas tiks "
                "pārceltas par 60 metriem.",
     "hit": "divas autobusa pieturas tiks pārceltas par 60 metriem",
     "facts": [["Applicant", "SIA “Baltijas Elektromontāža Plus”"], ["Cable", "380 m under the sidewalk"], ["Bus stops moved", "2, by 60 m"]],
     "hearing_in_days": None, "deadline_in_days": 27,
     "action": "Contest within a month if the works block your entrance; otherwise check the new bus stop spots before work starts.",
     "contact": "Rīgas Būvvalde"},

    # ====================================================== Riga: City Development Committee agenda
    {"paper": "rix-attistiba-2026-12", "ref": "HT-RIX-0520",
     "title": "Local plan for Kalnciema iela 37: industrial site to 7 storeys and 180 flats",
     "summary": "The committee will vote on sending a local plan to public consultation. It rezones Kalnciema iela 37 from industrial to mixed centre use, "
                "allowing buildings up to 7 storeys with 180 flats. An in-person meeting in Āgenskalns is part of the consultation.",
     "topic": "zoning", "status": "proposed",
     "address": "Kalnciema iela 37", "lat": 56.9465, "lng": 24.0765,
     "borough": "Āgenskalns", "page": 14,
     "excerpt": "Komitejai tiek ierosināts nodot publiskajai apspriešanai lokālplānojuma redakciju, kas zemesgabalā Kalnciema ielā 37 paredz mainīt "
                "funkcionālo zonējumu no rūpnieciskās apbūves teritorijas uz jauktas centra apbūves teritoriju, pieļaujot ēkas līdz 7 stāviem un 180 "
                "dzīvokļiem.",
     "hit": "pieļaujot ēkas līdz 7 stāviem un 180 dzīvokļiem",
     "facts": [["Initiator", "SIA “Kalnciema Pagalmi”"], ["Height", "up to 7 storeys"], ["Flats", "180"], ["Zoning", "industrial to mixed centre"]],
     "hearing_in_days": 2, "deadline_in_days": 33,
     "action": "Go to the in-person meeting in Āgenskalns or send written proposals during the public consultation.",
     "contact": "Pilsētas attīstības departaments"},

    {"paper": "rix-attistiba-2026-12", "ref": "HT-RIX-0521",
     "title": "Detailed plan for 312 flats on a former warehouse site on Maskavas iela",
     "summary": "The committee is asked to approve a detailed plan for Maskavas iela 118: four apartment buildings with 312 flats and a public square on the riverbank. "
                "The consultation drew 41 objections, mostly about traffic on Maskavas iela.",
     "topic": "zoning", "status": "proposed",
     "address": "Maskavas iela 118", "lat": 56.9388, "lng": 24.1345,
     "borough": "Maskavas forštate", "page": 29,
     "excerpt": "Ierosināts apstiprināt detālplānojumu Maskavas ielā 118, kas paredz bijušās noliktavas teritorijā izbūvēt četras daudzdzīvokļu ēkas "
                "ar 312 dzīvokļiem un publisku laukumu gar Daugavas krastu.",
     "hit": "četras daudzdzīvokļu ēkas ar 312 dzīvokļiem",
     "facts": [["Buildings", "4"], ["Flats", "312"], ["Objections received", "41"]],
     "hearing_in_days": 2, "deadline_in_days": None,
     "action": "The consultation is closed. You can still follow the committee meeting, which is open to the public and streamed.",
     "contact": "Pilsētas attīstības departaments"},

    {"paper": "rix-attistiba-2026-12", "ref": "HT-RIX-0522",
     "title": "Six trees by Āgenskalns market may be cut for a new sidewalk",
     "summary": "The committee is asked to allow cutting four lindens and two maples on Nīcgales iela by the Āgenskalns market for a new sidewalk and bike racks. "
                "18 new trees must be planted nearby. A public consultation is required before the permit.",
     "topic": "trees", "status": "proposed",
     "address": "Nīcgales iela by Āgenskalns market", "lat": 56.9418, "lng": 24.0825,
     "borough": "Āgenskalns", "page": 51,
     "excerpt": "Ierosināts atļaut nocirst sešus kokus, četras liepas un divas kļavas, Nīcgales ielas posmā pie Āgenskalna tirgus, lai izbūvētu jaunu "
                "ietvi un velonovietni, ar nosacījumu, ka apkaimē tiek iestādīti 18 jauni koki.",
     "hit": "nocirst sešus kokus, četras liepas un divas kļavas",
     "facts": [["Trees cut", "6 (4 lindens, 2 maples)"], ["New trees", "18"], ["For", "sidewalk and bike racks"]],
     "hearing_in_days": 2, "deadline_in_days": 16,
     "action": "Send proposals during the public consultation, for example asking to keep the largest lindens.",
     "contact": "Pilsētas attīstības departaments"},

    {"paper": "rix-attistiba-2026-12", "ref": "HT-RIX-0523",
     "title": "No plastic windows on street facades of Āgenskalns wooden houses",
     "summary": "Draft guidelines for Āgenskalns wooden houses, including Ernestīnes iela, would ban replacing wooden windows with plastic on street facades. "
                "Facade colours would need Building Board approval. Owners could get up to 10,000 euros for facade repairs.",
     "topic": "heritage", "status": "proposed",
     "address": "Ernestīnes iela (Āgenskalns wooden houses)", "lat": 56.9428, "lng": 24.0745,
     "borough": "Āgenskalns", "page": 66,
     "excerpt": "Komitejai tiek iesniegts lēmuma projekts par vadlīnijām, kas Āgenskalna koka apbūvē, tostarp Ernestīnes ielā, aizliedz uz ielas "
                "fasādēm nomainīt koka logus pret plastmasas logiem un nosaka, ka fasādes krāsojums jāsaskaņo ar Rīgas Būvvaldi.",
     "hit": "aizliedz uz ielas fasādēm nomainīt koka logus pret plastmasas logiem",
     "facts": [["Area", "Āgenskalns wooden houses"], ["Ban", "plastic windows on street facades"], ["Co-funding", "up to 10,000 euros"]],
     "hearing_in_days": 2, "deadline_in_days": 23,
     "action": "Hold off on window replacements until the vote, and ask the department how to apply for the facade co-funding.",
     "contact": "Pilsētas attīstības departaments"},

    # ====================================================== Riga: Traffic Department notice
    {"paper": "rix-satiksme-2026-12", "ref": "HT-RIX-0530",
     "title": "Kaļķu iela repaved for six weeks, deliveries only 6:00 to 10:00",
     "summary": "Kaļķu iela between Vaļņu iela and Meistaru iela will be repaved for six weeks from the 5th of next month, 7:00 to 19:00. "
                "Shop deliveries are allowed only 6:00 to 10:00 via Meistaru iela. Businesses needing another arrangement can apply within 10 days.",
     "topic": "roadworks", "status": "scheduled",
     "address": "Kaļķu iela between Vaļņu iela and Meistaru iela", "lat": 56.9493, "lng": 24.1085,
     "borough": "Vecrīga", "page": 5,
     "excerpt": "Darbi notiks sešas nedēļas, no plkst. 7.00 līdz 19.00; gājēju kustība tiks nodrošināta pa vienu ietves pusi, bet preču piegāde "
                "veikaliem atļauta tikai no plkst. 6.00 līdz 10.00 caur Meistaru ielu.",
     "hit": "preču piegāde veikaliem atļauta tikai no plkst. 6.00 līdz 10.00",
     "facts": [["Duration", "6 weeks"], ["Work hours", "7:00 to 19:00"], ["Deliveries", "6:00 to 10:00 via Meistaru iela"]],
     "hearing_in_days": None, "deadline_in_days": 9,
     "action": "If your hotel's linen or food deliveries cannot fit 6:00 to 10:00, apply to the Traffic Department within 10 days.",
     "contact": "Satiksmes departaments"},

    {"paper": "rix-satiksme-2026-12", "ref": "HT-RIX-0531",
     "title": "Tram rails replaced on Miera iela: eight weeks of one-way traffic",
     "summary": "Tram rails on Miera iela between Tallinas iela and Hospitāļu iela will be replaced over about eight weeks. "
                "Buses replace the tram and cars may only drive outbound. Sidewalks stay open and access to businesses is kept.",
     "topic": "roadworks", "status": "scheduled",
     "address": "Miera iela between Tallinas iela and Hospitāļu iela", "lat": 56.9636, "lng": 24.1388,
     "borough": "Centrs", "page": 11,
     "excerpt": "Darbu laikā, aptuveni astoņas nedēļas, tramvaja maršruts tiks aizstāts ar autobusu, bet autotransporta kustība būs atļauta tikai "
                "vienā virzienā no centra.",
     "hit": "tramvaja maršruts tiks aizstāts ar autobusu",
     "facts": [["Duration", "about 8 weeks"], ["Tram", "replaced by bus"], ["Cars", "outbound only"], ["Sidewalks", "open"]],
     "hearing_in_days": 6, "deadline_in_days": None,
     "action": "Attend the residents' information meeting a week before work starts and ask where delivery vans can stop.",
     "contact": "Satiksmes departaments"},

    {"paper": "rix-satiksme-2026-12", "ref": "HT-RIX-0532",
     "title": "Paid parking on Bruņinieku iela from 1 February, 1.20 euros an hour",
     "summary": "A paid parking zone starts on Bruņinieku iela between Krišjāņa Barona iela and Miera iela on 1 February: 1.20 euros an hour, weekdays 8:00 to 20:00. "
                "Residents declared on the stretch can get a permit for 10 euros a month.",
     "topic": "transit", "status": "adopted",
     "address": "Bruņinieku iela between Krišjāņa Barona iela and Miera iela", "lat": 56.9598, "lng": 24.1355,
     "borough": "Centrs", "page": 19,
     "excerpt": "No 1. februāra Bruņinieku ielā posmā no Krišjāņa Barona ielas līdz Miera ielai tiks ieviesta maksas autostāvvietu zona ar maksu "
                "1,20 eiro stundā darba dienās no plkst. 8.00 līdz 20.00.",
     "hit": "maksas autostāvvietu zona ar maksu 1,20 eiro stundā",
     "facts": [["Starts", "1 February"], ["Price", "1.20 euros an hour"], ["Hours", "weekdays 8:00 to 20:00"], ["Resident permit", "10 euros a month"]],
     "hearing_in_days": None, "deadline_in_days": 20,
     "action": "Send proposals about the zone boundaries before the end of the month; staff who drive to work may need another option.",
     "contact": "Satiksmes departaments"},

    # ====================================================== Riga: terraces and events bylaw
    {"paper": "rix-noteikumi-2026-11", "ref": "HT-RIX-0540",
     "title": "40-seat terrace requested on Doma laukums for next season",
     "summary": "SIA Rātsnama Kafija applied for a 40-seat terrace on the south-east side of Doma laukums from 15 April to 15 October, covering 96 square metres. "
                "The structure must meet the historic centre rules. Residents can comment until the 40-day window closes.",
     "topic": "terraces", "status": "under_review",
     "address": "Doma laukums 6", "lat": 56.9491, "lng": 24.1056,
     "borough": "Vecrīga", "page": 34,
     "excerpt": "12.4. SIA “Rātsnama Kafija” pieteikusi āra terasi 40 vietām Doma laukumā 6, laukuma dienvidaustrumu malā, no 15. aprīļa līdz "
                "15. oktobrim.",
     "hit": "āra terasi 40 vietām Doma laukumā 6",
     "facts": [["Applicant", "SIA “Rātsnama Kafija”"], ["Seats", "40"], ["Area", "96 m2"], ["Season", "15 April to 15 October"]],
     "hearing_in_days": 18, "deadline_in_days": 13,
     "action": "Send comments before the 40-day window closes; the City Development Committee decides afterwards.",
     "contact": "Pilsētas attīstības departaments"},

    {"paper": "rix-noteikumi-2026-11", "ref": "HT-RIX-0541",
     "title": "Summer café with 24 seats on two parking spaces at Miera iela 52",
     "summary": "SIA Zaļā Tējkanna applied for a 24-seat summer café by Miera iela 52, on the sidewalk and in place of two parking spaces, open until 23:00. "
                "Comments are accepted until the 40-day window closes.",
     "topic": "terraces", "status": "requested",
     "address": "Miera iela 52", "lat": 56.9632, "lng": 24.1392,
     "borough": "Centrs", "page": 36,
     "excerpt": "12.7. SIA “Zaļā Tējkanna” pieteikusi vasaras kafejnīcu 24 vietām pie Miera ielas 52, uz ietves un divu autostāvvietu vietā, ar darba "
                "laiku līdz plkst. 23.00.",
     "hit": "vasaras kafejnīcu 24 vietām pie Miera ielas 52",
     "facts": [["Applicant", "SIA “Zaļā Tējkanna”"], ["Seats", "24"], ["Parking used", "2 spaces"], ["Open until", "23:00"]],
     "hearing_in_days": 18, "deadline_in_days": 13,
     "action": "A neighbouring restaurant can ask for its own terrace in the same round, or comment on sidewalk width before the deadline.",
     "contact": "Pilsētas attīstības departaments"},

    {"paper": "rix-noteikumi-2026-11", "ref": "HT-RIX-0542",
     "title": "Saturday street concerts on Šķūņu iela, May to September, up to 75 dB",
     "summary": "Street concerts are planned by Šķūņu iela 8 every Saturday from May to September, 18:00 to 22:00. "
                "Amplified sound may reach 75 decibels.",
     "topic": "noise", "status": "proposed",
     "address": "Šķūņu iela 8", "lat": 56.9482, "lng": 24.1062,
     "borough": "Vecrīga", "page": 41,
     "excerpt": "14.2. Publisks pasākums: ielu koncerti Šķūņu ielā pie nama Nr. 8 katru sestdienu no maija līdz septembrim, no plkst. 18.00 līdz 22.00, "
                "ar skaņas pastiprināšanu līdz 75 decibeliem.",
     "hit": "ar skaņas pastiprināšanu līdz 75 decibeliem",
     "facts": [["When", "Saturdays, May to September"], ["Hours", "18:00 to 22:00"], ["Max level", "75 dB"]],
     "hearing_in_days": 18, "deadline_in_days": 13,
     "action": "Hotels with rooms on Šķūņu iela can ask for a lower sound limit or an earlier end before the comment window closes.",
     "contact": "Pilsētas attīstības departaments"},

    {"paper": "rix-noteikumi-2026-11", "ref": "HT-RIX-0543",
     "title": "Two-day neighbourhood festival with a stage at Hospitāļu iela 3",
     "summary": "A neighbourhood festival is planned for two days in June at Hospitāļu iela 3 and the nearby courtyards. "
                "There will be a stage and music until 23:00.",
     "topic": "noise", "status": "scheduled",
     "address": "Hospitāļu iela 3", "lat": 56.9645, "lng": 24.1398,
     "borough": "Brasa", "page": 43,
     "excerpt": "14.5. Publisks pasākums: apkaimes svētki “Miera ielas pagalmi” Hospitāļu ielā 3 un pieguļošajos pagalmos, divas dienas jūnijā, ar "
                "skatuvi un mūziku līdz plkst. 23.00.",
     "hit": "ar skatuvi un mūziku līdz plkst. 23.00",
     "facts": [["Event", "“Miera ielas pagalmi”"], ["When", "2 days in June"], ["Music until", "23:00"]],
     "hearing_in_days": 18, "deadline_in_days": 13,
     "action": "Restaurants nearby can ask the organisers about a stall; residents can comment on the hours before the deadline.",
     "contact": "Pilsētas attīstības departaments"},

    {"paper": "rix-noteikumi-2026-11", "ref": "HT-RIX-0544",
     "title": "Brewpub on Tallinas iela asks to serve alcohol outside until 1:00",
     "summary": "SIA Ziemeļu Brūzis asked to sell alcohol on its outdoor terrace at Tallinas iela 87 until 1:00 on Fridays and Saturdays. "
                "The general terrace rule is 23:00.",
     "topic": "liquor", "status": "requested",
     "address": "Tallinas iela 87", "lat": 56.9608, "lng": 24.1420,
     "borough": "Centrs", "page": 47,
     "excerpt": "15.1. SIA “Ziemeļu Brūzis” lūdz atļauju tirgot alkoholiskos dzērienus āra terasē Tallinas ielā 87 līdz plkst. 1.00 piektdienās un "
                "sestdienās.",
     "hit": "tirgot alkoholiskos dzērienus āra terasē Tallinas ielā 87",
     "facts": [["Applicant", "SIA “Ziemeļu Brūzis”"], ["Asked", "until 1:00, Fri and Sat"], ["Usual terrace limit", "23:00"]],
     "hearing_in_days": 18, "deadline_in_days": 13,
     "action": "Send a comment before the window closes if you want the 23:00 limit kept on this block.",
     "contact": "Pilsētas attīstības departaments"},
]


SAMPLE_WATCHES: list = [
    {"key": "mtl-resto", "label": "A restaurant on Rue Saint-Denis", "city": "mtl", "name": "Bistro on Saint-Denis",
     "address": "4520 Rue Saint-Denis", "lat": 45.5240, "lng": -73.5812, "radius": 300, "role": "restaurant",
     "topics": ["terraces", "liquor", "roadworks", "noise", "permits", "transit"]},
    {"key": "mtl-landlord", "label": "A triplex in Rosemont", "city": "mtl", "name": "Triplex on 3e Avenue",
     "address": "5865 3e Avenue", "lat": 45.5472, "lng": -73.5713, "radius": 500, "role": "landlord",
     "topics": ["housing", "short_term", "permits", "zoning", "budget", "trees", "heritage"]},
    {"key": "mtl-hotel", "label": "A hotel in Vieux-Montréal", "city": "mtl", "name": "Hotel on Rue Saint-Paul",
     "address": "355 Rue Saint-Paul Ouest", "lat": 45.5020, "lng": -73.5560, "radius": 300, "role": "hotel",
     "topics": ["heritage", "short_term", "roadworks", "noise", "terraces", "liquor", "transit"]},
    {"key": "rix-hotel", "label": "A hotel in Vecrīga", "city": "rix", "name": "Hotel on Jauniela",
     "address": "Jauniela 22", "lat": 56.9487, "lng": 24.1047, "radius": 150, "role": "hotel",
     "topics": ["heritage", "short_term", "roadworks", "noise", "terraces", "liquor", "transit"]},
    {"key": "rix-resto", "label": "A restaurant on Miera iela", "city": "rix", "name": "Café on Miera iela",
     "address": "Miera iela 39", "lat": 56.9628, "lng": 24.1375, "radius": 300, "role": "restaurant",
     "topics": ["terraces", "liquor", "roadworks", "noise", "permits", "transit"]},
    {"key": "rix-landlord", "label": "A rental house in Āgenskalns", "city": "rix", "name": "Wooden house in Āgenskalns",
     "address": "Nometņu iela 47", "lat": 56.9405, "lng": 24.0795, "radius": 500, "role": "landlord",
     "topics": ["housing", "short_term", "permits", "zoning", "budget", "trees", "heritage"]},
]


# ------------------------------------------------------------------ Files that move on: request, decision, works
# {d-20} / {d+12} in a text becomes the printed date that many days from the day the demo is loaded ({..:gen}, {..:dat}: Latvian endings).
_T1 = ("20.11 - Occupation du domaine public : café-terrasse au 4466, rue Saint-Denis\n"
       "Le conseil prend acte du dossier 1260000417, une demande de Bistro Belle Heure inc. pour un café-terrasse de 22 places devant le "
       "4466, rue Saint-Denis. La demande est transmise à la Direction du développement du territoire pour analyse.")
_T2 = ("20.14 - Travaux de trottoir : rue Duluth Est\n"
       "La réfection des trottoirs de la rue Duluth Est, entre la rue Saint-Denis et la rue Saint-Hubert, sera réalisée du {d-60} au {d-18}. "
       "L'accès piéton aux commerces est maintenu.")
_T3 = ("20.05 - Occupation du domaine public : café-terrasse au 4466, rue Saint-Denis\n"
       "Dossier 1260000417 : le conseil accorde à Bistro Belle Heure inc. un permis pour un café-terrasse de 14 places devant le 4466, rue "
       "Saint-Denis, au lieu des 22 places demandées. La terrasse ferme à 23 h.")
_T4 = ("20.08 - Travaux : avenue du Mont-Royal Est\n"
       "Le remplacement de la conduite de gaz sous l'avenue du Mont-Royal Est, entre la rue Saint-Denis et la rue Saint-Hubert, se fait du "
       "{d-12} au {d+45}. Une voie reste ouverte en direction ouest.")
_T5 = ("40.02 - Usage conditionnel : restaurant au 4390, rue Saint-Denis\n"
       "Le conseil étudie la demande de Cantine Mirabelle inc. pour ouvrir un restaurant de 40 places au rez-de-chaussée du 4390, rue Saint-Denis. "
       "Les observations écrites sont reçues au secrétariat d'arrondissement jusqu'au {d+10}. Le conseil se prononcera à la séance du {d+20}.")
_T6 = ("42.01 - Premier projet de règlement P-26-041\n"
       "Adopter en première lecture le projet de règlement P-26-041 visant la transformation de l'ancien garage d'autobus de la rue Jarry Est, "
       "et mandater l'Office de consultation publique de Montréal pour tenir une consultation publique.")
_L1 = ("3. Smilšu iela 14, naktsklubs\n"
       "Komisija saņēma iesniegumu par alkohola tirdzniecību Smilšu ielā 14 līdz plkst. 4.00. Iesniegums nodots izskatīšanai domei.")
_L2 = ("7. Tērbatas iela 33, būvniecības lieta BIS-BL-000000-0417\n"
       "Saņemts iesniegums par veikala pārbūvi par kafejnīcu ar 30 vietām Tērbatas ielā 33. Būvvalde izskata projekta dokumentāciju.")
_L3 = ("4. Tērbatas iela 33, būvniecības lieta BIS-BL-000000-0417\n"
       "Izsniegta būvatļauja veikala pārbūvei par kafejnīcu ar 30 vietām Tērbatas ielā 33. Darbus drīkst sākt pēc projektēšanas nosacījumu izpildes.")
_L4 = ("9. Tērbatas iela, siltumtrases remonts\n"
       "Siltumtrases remonts Tērbatas ielā posmā no Bruņinieku ielas līdz Ģertrūdes ielai notiek no {d-10:gen} līdz {d+32:dat}. "
       "Gājējiem ietve atvērta abās pusēs.")

PAPERS += [
    {"key": "mtl-plateau-early", "city": "mtl", "body": "Conseil d'arrondissement du Plateau-Mont-Royal", "kind": "minutes",
     "title": "Procès-verbal de la séance ordinaire du conseil d'arrondissement", "title_en": "Minutes of an earlier borough council meeting",
     "days_ago": 76, "pages": 188, "lang": "fr", "text": "ARRONDISSEMENT DU PLATEAU-MONT-ROYAL\nProcès-verbal\n\n" + _T1 + "\n\n" + _T2 + "\n"},
    {"key": "mtl-council-early", "city": "mtl", "body": "Conseil municipal de Montréal", "kind": "minutes",
     "title": "Procès-verbal de l'assemblée ordinaire du conseil municipal", "title_en": "Minutes of the city council's regular meeting",
     "days_ago": 62, "pages": 240, "lang": "fr", "text": "VILLE DE MONTRÉAL\nCONSEIL MUNICIPAL\nProcès-verbal\n\n" + _T6 + "\n"},
    {"key": "mtl-plateau-latest", "city": "mtl", "body": "Conseil d'arrondissement du Plateau-Mont-Royal", "kind": "minutes",
     "title": "Procès-verbal de la séance extraordinaire du conseil d'arrondissement", "title_en": "Minutes of the borough council's special meeting",
     "days_ago": 1, "pages": 58, "lang": "fr",
     "text": "ARRONDISSEMENT DU PLATEAU-MONT-ROYAL\nProcès-verbal\n\n" + _T3 + "\n\n" + _T4 + "\n\n" + _T5 + "\n"},
    {"key": "rix-buvvalde-early", "city": "rix", "body": "Rīgas Būvvalde", "kind": "register",
     "title": "Saņemto iesniegumu reģistrs", "title_en": "Register of requests received", "days_ago": 70, "pages": 64, "lang": "lv",
     "text": "RĪGAS BŪVVALDE\nSaņemto iesniegumu reģistrs\n\n" + _L1 + "\n\n" + _L2 + "\n"},
    {"key": "rix-buvvalde-latest", "city": "rix", "body": "Rīgas Būvvalde", "kind": "register",
     "title": "Izsniegto būvatļauju un darbu reģistrs", "title_en": "Register of permits issued and works", "days_ago": 1, "pages": 72, "lang": "lv",
     "text": "RĪGAS BŪVVALDE\nIzsniegto būvatļauju un darbu reģistrs\n\n" + _L3 + "\n\n" + _L4 + "\n"},
]


def _body(text):
    return text.split("\n", 1)[1]


_SEC = "Secrétariat d'arrondissement du Plateau-Mont-Royal"
_PL = "Le Plateau-Mont-Royal"
FINDINGS += [
    {"paper": "mtl-plateau-early", "ref": "HT-MTL-0401", "title": "Terrace for 22 seats requested at 4466 Rue Saint-Denis",
     "summary": "Bistro Belle Heure inc. asked for a 22-seat terrace in front of 4466 Rue Saint-Denis. The council sent the request on for review.",
     "topic": "terraces", "status": "requested", "address": "4466 Rue Saint-Denis", "lat": 45.5241, "lng": -73.5812, "borough": _PL, "page": 41,
     "excerpt": _body(_T1), "hit": "une demande de Bistro Belle Heure inc. pour un café-terrasse de 22 places devant le 4466, rue Saint-Denis",
     "facts": [["File", "1260000417"], ["Applicant", "Bistro Belle Heure inc."], ["Seats", "22"]], "action": "", "contact": _SEC},
    {"paper": "mtl-plateau-early", "ref": "HT-MTL-0402", "title": "Sidewalks rebuilt on Rue Duluth Est",
     "summary": "The sidewalks of Rue Duluth Est are rebuilt between Rue Saint-Denis and Rue Saint-Hubert. People on foot keep access to the shops.",
     "topic": "roadworks", "status": "scheduled", "address": "Rue Duluth Est between Rue Saint-Denis and Rue Saint-Hubert", "lat": 45.5200, "lng": -73.5764,
     "borough": _PL, "page": 47, "excerpt": _body(_T2), "hit": "La réfection des trottoirs de la rue Duluth Est, entre la rue Saint-Denis et la rue Saint-Hubert, sera réalisée du {d-60} au {d-18}",
     "facts": [["Works", "Sidewalks, both sides"]], "action": "", "contact": _SEC},
    {"paper": "mtl-council-early", "ref": "HT-MTL-0403", "title": "First reading of the plan for the bus garage on Rue Jarry Est",
     "summary": "The city council passed draft bylaw P-26-041 at first reading. It asked the public consultation office to hold a consultation on turning the former bus garage on Rue Jarry Est to new uses.",
     "topic": "zoning", "status": "proposed", "address": "Rue Jarry Est, former bus garage site", "lat": 45.5468, "lng": -73.6196,
     "borough": "Villeray–Saint-Michel–Parc-Extension", "page": 88, "excerpt": _body(_T6), "hit": "Adopter en première lecture le projet de règlement P-26-041",
     "facts": [["Draft bylaw", "P-26-041"]], "action": "", "contact": "Office de consultation publique de Montréal"},
    {"paper": "mtl-plateau-latest", "ref": "HT-MTL-0470", "title": "Terrace at 4466 Rue Saint-Denis granted with 14 seats",
     "summary": "The council gave Bistro Belle Heure inc. a permit for 14 terrace seats, not the 22 it asked for. The terrace closes at 23:00.",
     "topic": "terraces", "status": "granted", "address": "4466 Rue Saint-Denis", "lat": 45.5241, "lng": -73.5812, "borough": _PL, "page": 12,
     "excerpt": _body(_T3), "hit": "le conseil accorde à Bistro Belle Heure inc. un permis pour un café-terrasse de 14 places devant le 4466, rue Saint-Denis, au lieu des 22 places demandées",
     "facts": [["File", "1260000417"], ["Seats", "14"], ["Closes", "23:00"]], "action": "", "contact": _SEC},
    {"paper": "mtl-plateau-latest", "ref": "HT-MTL-0471", "title": "Gas main replaced under Avenue du Mont-Royal Est",
     "summary": "The gas main under Avenue du Mont-Royal Est is being replaced between Rue Saint-Denis and Rue Saint-Hubert. One lane stays open westbound.",
     "topic": "roadworks", "status": "scheduled", "address": "Avenue du Mont-Royal Est between Rue Saint-Denis and Rue Saint-Hubert", "lat": 45.5259, "lng": -73.5789,
     "borough": _PL, "page": 19, "excerpt": _body(_T4), "hit": "Une voie reste ouverte en direction ouest",
     "facts": [["Traffic", "One lane open, westbound"]], "action": "Plan your deliveries around the open lane.", "contact": _SEC},
    {"paper": "mtl-plateau-latest", "ref": "HT-MTL-0472", "title": "Restaurant with 40 seats asked for at 4390 Rue Saint-Denis",
     "summary": "Cantine Mirabelle inc. wants to open a 40-seat restaurant on the ground floor of 4390 Rue Saint-Denis. Written comments are open and the council has not decided.",
     "topic": "permits", "status": "under_review", "address": "4390 Rue Saint-Denis", "lat": 45.5236, "lng": -73.5806, "borough": _PL, "page": 33,
     "excerpt": _body(_T5), "hit": "la demande de Cantine Mirabelle inc. pour ouvrir un restaurant de 40 places au rez-de-chaussée du 4390, rue Saint-Denis",
     "facts": [["Applicant", "Cantine Mirabelle inc."], ["Seats", "40"]], "deadline_in_days": 10, "hearing_in_days": 20,
     "action": "Write to the borough secretary before the last day for comments, or come to the sitting.", "contact": _SEC},
    {"paper": "rix-buvvalde-early", "ref": "HT-RIX-0481", "title": "Later alcohol hours asked for at Smilšu iela 14",
     "summary": "A request came in to sell alcohol at Smilšu iela 14 until 04:00. It was passed to the city council.",
     "topic": "liquor", "status": "requested", "address": "Smilšu iela 14", "lat": 56.9501, "lng": 24.1072, "borough": "Vecrīga", "page": 8,
     "excerpt": _body(_L1), "hit": "iesniegumu par alkohola tirdzniecību Smilšu ielā 14 līdz plkst. 4.00", "facts": [["Hours asked for", "Until 04:00"]],
     "action": "", "contact": "Rīgas Būvvalde"},
    {"paper": "rix-buvvalde-early", "ref": "HT-RIX-0482", "title": "Shop at Tērbatas iela 33 to become a 30-seat café",
     "summary": "A request came in to turn a shop at Tērbatas iela 33 into a café with 30 seats. The building authority is looking at the plans.",
     "topic": "permits", "status": "requested", "address": "Tērbatas iela 33", "lat": 56.9583, "lng": 24.1297, "borough": "Centrs", "page": 21,
     "excerpt": _body(_L2), "hit": "iesniegums par veikala pārbūvi par kafejnīcu ar 30 vietām Tērbatas ielā 33",
     "facts": [["Building case", "BIS-BL-000000-0417"], ["Seats", "30"]], "action": "", "contact": "Rīgas Būvvalde"},
    {"paper": "rix-buvvalde-latest", "ref": "HT-RIX-0550", "title": "Permit issued for the café at Tērbatas iela 33",
     "summary": "The building authority issued a permit to turn the shop at Tērbatas iela 33 into a 30-seat café. Work may start once the design conditions are met.",
     "topic": "permits", "status": "granted", "address": "Tērbatas iela 33", "lat": 56.9583, "lng": 24.1297, "borough": "Centrs", "page": 14,
     "excerpt": _body(_L3), "hit": "Izsniegta būvatļauja veikala pārbūvei par kafejnīcu ar 30 vietām Tērbatas ielā 33",
     "facts": [["Building case", "BIS-BL-000000-0417"], ["Seats", "30"]], "action": "", "contact": "Rīgas Būvvalde"},
    {"paper": "rix-buvvalde-latest", "ref": "HT-RIX-0551", "title": "Heating pipes repaired on Tērbatas iela",
     "summary": "Heating pipes on Tērbatas iela are under repair between Bruņinieku iela and Ģertrūdes iela. The sidewalk stays open on both sides.",
     "topic": "roadworks", "status": "scheduled", "address": "Tērbatas iela between Bruņinieku iela and Ģertrūdes iela", "lat": 56.9580, "lng": 24.1305,
     "borough": "Centrs", "page": 37, "excerpt": _body(_L4), "hit": "Gājējiem ietve atvērta abās pusēs", "facts": [["Sidewalk", "Open on both sides"]],
     "action": "", "contact": "Rīgas Būvvalde"},
]

# One fictional correction, so people see what a correction looks like.
CORRECTIONS: list = [
    {"ref": "HT-MTL-0470", "field": "summary", "days_ago": 0, "reason": "The clerk read the number of seats again.",
     "old": "The council gave Bistro Belle Heure inc. a permit for 18 terrace seats, not the 22 it asked for. The terrace closes at 23:00.",
     "new": "The council gave Bistro Belle Heure inc. a permit for 14 terrace seats, not the 22 it asked for. The terrace closes at 23:00."},
]
