-- ============================================================
-- Liboso : données de test
-- Mot de passe de tous les comptes de test : Liboso2026!
-- ============================================================

PRAGMA foreign_keys = ON;

-- Pays
INSERT INTO pays (nom_pays, code_pays) VALUES
    ('Belgique',   'BE'),
    ('Pays-Bas',   'NL'),
    ('Luxembourg', 'LU');

-- Villes
INSERT INTO ville (nom_ville, code_postal, id_pays) VALUES
    ('Bruxelles',  '1000',    1),
    ('Louvain',    '3000',    1),
    ('Liège',      '4000',    1),
    ('Amsterdam',  '1012 AB', 2),
    ('Maastricht', '6211 AA', 2),
    ('Luxembourg', '1009',    3);

-- Utilisateurs (1 admin, 2 propriétaires, 3 étudiants)
INSERT INTO utilisateur (nom, prenom, email, mot_de_passe_hash, role, telephone, consentement_rgpd) VALUES
    ('Admin',   'Liboso', 'admin@liboso.test',  '$2b$12$mJDgt6DKHpfdE4otGBH/I.SWOybTjlGWLdvrvW33mVL72/ysZyb5q', 'admin',        NULL,            1),
    ('Dupont',  'Marc',   'marc@liboso.test',   '$2b$12$mJDgt6DKHpfdE4otGBH/I.SWOybTjlGWLdvrvW33mVL72/ysZyb5q', 'proprietaire', '+32470000001',  1),
    ('Jansen',  'Eva',    'eva@liboso.test',    '$2b$12$mJDgt6DKHpfdE4otGBH/I.SWOybTjlGWLdvrvW33mVL72/ysZyb5q', 'proprietaire', '+31600000002',  1),
    ('Martin',  'Léa',    'lea@liboso.test',    '$2b$12$mJDgt6DKHpfdE4otGBH/I.SWOybTjlGWLdvrvW33mVL72/ysZyb5q', 'etudiant',     NULL,            1),
    ('Peeters', 'Tom',    'tom@liboso.test',    '$2b$12$mJDgt6DKHpfdE4otGBH/I.SWOybTjlGWLdvrvW33mVL72/ysZyb5q', 'etudiant',     '+32470000005',  1),
    ('Weber',   'Anna',   'anna@liboso.test',   '$2b$12$mJDgt6DKHpfdE4otGBH/I.SWOybTjlGWLdvrvW33mVL72/ysZyb5q', 'etudiant',     NULL,            1);

-- Logements (différents statuts pour tester la recherche et l'admin)
INSERT INTO logement (titre, type_logement, adresse, surface_m2, loyer_mensuel, est_meuble, description, date_disponibilite, statut_annonce, id_utilisateur, id_ville) VALUES
    ('Studio lumineux près de l''ULB',     'studio',      'Avenue Buyl 12',        22, 620, 1, 'Studio meublé, cuisine équipée, 5 min du campus.',     '2027-01-15', 'publiee',    2, 1),
    ('Chambre en colocation à Louvain',    'chambre',     'Naamsestraat 45',       14, 450, 1, 'Chambre dans une maison de 4 étudiants.',             '2027-02-01', 'publiee',    2, 2),
    ('Appartement 1 chambre à Liège',      'appartement', 'Rue Saint-Gilles 80',   45, 750, 0, 'Appartement non meublé, proche du centre.',           '2027-01-01', 'publiee',    2, 3),
    ('Kamer in Amsterdam Oost',            'chambre',     'Javastraat 101',        12, 850, 1, 'Room near Science Park, shared kitchen.',             '2027-02-01', 'publiee',    3, 4),
    ('Studio centre Maastricht',           'studio',      'Grote Gracht 20',       25, 700, 1, 'Studio près de l''université de Maastricht.',         '2027-03-01', 'en_attente', 3, 5),
    ('Chambre Kirchberg',                  'chambre',     'Rue Alcide de Gasperi 5', 15, 900, 1, 'Chambre près de l''université du Luxembourg.',      '2027-01-15', 'rejetee',    3, 6);

-- Durées acceptées par chaque logement
INSERT INTO accepter (id_logement, nb_mois) VALUES
    (1, 10), (1, 12),
    (2, 6),  (2, 10), (2, 12),
    (3, 12),
    (4, 6),  (4, 8),  (4, 10), (4, 12),
    (5, 10), (5, 12),
    (6, 12);

-- Photos (fichiers à placer plus tard dans le dossier images/)
INSERT INTO photo (chemin_fichier, ordre, id_logement) VALUES
    ('images/logement1_1.jpg', 1, 1),
    ('images/logement1_2.jpg', 2, 1),
    ('images/logement2_1.jpg', 1, 2),
    ('images/logement3_1.jpg', 1, 3),
    ('images/logement4_1.jpg', 1, 4);

-- Demandes (un exemple de chaque statut)
INSERT INTO demande (date_entree, date_sortie, message, statut_demande, date_reponse, id_utilisateur, id_logement, nb_mois) VALUES
    ('2027-01-15', '2027-11-15', 'Bonjour, je suis étudiante en droit à l''ULB.', 'en_attente', NULL,         4, 1, 10),
    ('2027-02-01', '2027-08-01', 'Je viens en Erasmus pour un semestre.',       'acceptee',   '2026-10-20', 5, 2, 6),
    ('2027-01-01', '2028-01-01', NULL,                                          'refusee',    '2026-10-21', 6, 3, 12),
    ('2027-02-01', '2027-10-01', 'Hello, I study at UvA.',                      'annulee',    NULL,         4, 4, 8);