class SplitContext:
    """
    Container for all datasets belonging to a single pipeline stage
    (raw, train, validation, or test).
    """

    def __init__(
        self,
        split_name,
        clients,
        accounts,
        balances,
        transactions_clients,
        transactions_monetique,
        credits,
        credits_avec_libelle,
        pnb,
    ):
        self.split_name = split_name

        self.clients = clients
        self.accounts = accounts
        self.balances = balances
        self.transactions_clients = transactions_clients
        self.transactions_monetique = transactions_monetique
        self.credits = credits
        self.credits_avec_libelle = credits_avec_libelle
        self.pnb = pnb
