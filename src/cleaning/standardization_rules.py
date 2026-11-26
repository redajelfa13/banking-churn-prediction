TYPE_RULES = {

    "clients": {

        "id_client": "string",

        "dt_naissance": "datetime",
        "dt_ouverture": "datetime",
        "dt_creation_entreprise": "datetime",

        "fl_mre": "integer",
        "fl_pme": "integer",
        "fl_log_prop": "integer",
        "fl_sexe": "integer",

    },


    "credits": {

        "id_client": "string",
        "num_dossier": "string",

        "date_deblocage": "datetime",
        "date_premiere_echeance": "datetime",
        "date_derniere_echeance": "datetime",

    },


    "credits_avec_libelle": {

        "id_client": "string",
        "num_dossier": "string",

        "date_ouverture": "datetime",
        "date_mise_place": "datetime",
        "date_premiere_echeance": "datetime",
        "date_derniere_echeance": "datetime",

    },


    "soldes": {

        "id_compte": "string",
        "id_client": "string",

        "date_comptable": "datetime",

    },


    "transactions_monetique": {

        "id_client": "string",
        "micro_ref_num": "string",

        "transaction_date": "datetime",

        "billing_amount_mad": "numeric",

    },


    "transacions_clients": {

        "id_client": "string",
        "id_comptenumero": "string",

        "dco": "datetime",
        "dva": "datetime",

        "mon": "numeric",

    },


    "pnb": {

        "id_client": "string",

        "pnb_mois": "numeric",
        "pnb_cum": "numeric",

    },


    "details_comptes": {

        "id_compte": "string",
        "id_client": "string",

        "dt_ouv_cpt": "datetime",

        "encours_fin_periode": "numeric",

    }

}
