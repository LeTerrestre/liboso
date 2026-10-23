-- ============================================================
-- Liboso : script de création de la base de données (SQLite)
-- Auteur : Bilal H'mami
-- ============================================================

-- Active les clés étrangères (désactivées par défaut dans SQLite)
PRAGMA foreign_keys = ON;

-- Table PAYS
CREATE TABLE pays (
    id_pays    INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_pays   TEXT    NOT NULL UNIQUE,
    code_pays  TEXT    NOT NULL UNIQUE CHECK (length(code_pays) = 2)
);

-- Table VILLE
CREATE TABLE ville (
    id_ville     INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_ville    TEXT    NOT NULL,
    code_postal  TEXT    NOT NULL,
    id_pays      INTEGER NOT NULL,
    FOREIGN KEY (id_pays) REFERENCES pays(id_pays)
);

-- Table UTILISATEUR
CREATE TABLE utilisateur (
    id_utilisateur     INTEGER PRIMARY KEY AUTOINCREMENT,
    nom                TEXT    NOT NULL,
    prenom             TEXT    NOT NULL,
    email              TEXT    NOT NULL UNIQUE,
    mot_de_passe_hash  TEXT    NOT NULL,
    role               TEXT    NOT NULL CHECK (role IN ('etudiant', 'proprietaire', 'admin')),
    telephone          TEXT,
    est_bloque         INTEGER NOT NULL DEFAULT 0 CHECK (est_bloque IN (0, 1)),
    consentement_rgpd  INTEGER NOT NULL CHECK (consentement_rgpd IN (0, 1)),
    date_inscription   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Table LOGEMENT
CREATE TABLE logement (
    id_logement         INTEGER PRIMARY KEY AUTOINCREMENT,
    titre               TEXT    NOT NULL,
    type_logement       TEXT    NOT NULL CHECK (type_logement IN ('chambre', 'studio', 'appartement')),
    adresse             TEXT    NOT NULL,
    surface_m2          REAL    NOT NULL CHECK (surface_m2 > 0),
    loyer_mensuel       REAL    NOT NULL CHECK (loyer_mensuel > 0),
    est_meuble          INTEGER NOT NULL DEFAULT 0 CHECK (est_meuble IN (0, 1)),
    description         TEXT,
    date_disponibilite  TEXT    NOT NULL,
    statut_annonce      TEXT    NOT NULL DEFAULT 'en_attente'
                        CHECK (statut_annonce IN ('en_attente', 'publiee', 'rejetee', 'retiree')),
    date_creation       TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_utilisateur      INTEGER NOT NULL,
    id_ville            INTEGER NOT NULL,
    FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur),
    FOREIGN KEY (id_ville)       REFERENCES ville(id_ville)
);

-- Table PHOTO
CREATE TABLE photo (
    id_photo        INTEGER PRIMARY KEY AUTOINCREMENT,
    chemin_fichier  TEXT    NOT NULL,
    ordre           INTEGER NOT NULL CHECK (ordre BETWEEN 1 AND 5),
    id_logement     INTEGER NOT NULL,
    FOREIGN KEY (id_logement) REFERENCES logement(id_logement) ON DELETE CASCADE,
    UNIQUE (id_logement, ordre)
);

-- Table DUREE
CREATE TABLE duree (
    nb_mois  INTEGER PRIMARY KEY CHECK (nb_mois IN (6, 8, 10, 12))
);

-- Table ACCEPTER (association n,n entre LOGEMENT et DUREE)
CREATE TABLE accepter (
    id_logement  INTEGER NOT NULL,
    nb_mois      INTEGER NOT NULL,
    PRIMARY KEY (id_logement, nb_mois),
    FOREIGN KEY (id_logement) REFERENCES logement(id_logement) ON DELETE CASCADE,
    FOREIGN KEY (nb_mois)     REFERENCES duree(nb_mois)
);

-- Table DEMANDE
CREATE TABLE demande (
    id_demande      INTEGER PRIMARY KEY AUTOINCREMENT,
    date_demande    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    date_entree     TEXT    NOT NULL,
    date_sortie     TEXT    NOT NULL,
    message         TEXT,
    statut_demande  TEXT    NOT NULL DEFAULT 'en_attente'
                    CHECK (statut_demande IN ('en_attente', 'acceptee', 'refusee', 'annulee')),
    date_reponse    TEXT,
    id_utilisateur  INTEGER NOT NULL,
    id_logement     INTEGER NOT NULL,
    nb_mois         INTEGER NOT NULL,
    CHECK (date_sortie > date_entree),
    FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur),
    FOREIGN KEY (id_logement)    REFERENCES logement(id_logement),
    FOREIGN KEY (nb_mois)        REFERENCES duree(nb_mois)
);

-- RG14 : une seule demande en attente par étudiant et par logement
CREATE UNIQUE INDEX idx_demande_une_en_attente
    ON demande (id_utilisateur, id_logement)
    WHERE statut_demande = 'en_attente';

-- Les 4 durées possibles (données de référence, toujours présentes)
INSERT INTO duree (nb_mois) VALUES (6), (8), (10), (12);