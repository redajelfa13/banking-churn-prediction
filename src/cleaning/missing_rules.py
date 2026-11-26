MISSING_RULES = {

    "clients": {

        "dt_creation_entreprise": {
            "action": "KEEP_NULL_CREATE_FEATURE",
            "reason": (
                "NULL means client has no company. "
                "Converted into has_company feature."
            ),
        },

    },

}