# Create a new file called: simulator/utils/merchant_selector.py

import random
from typing import Dict, Any, List, Optional

class MerchantSelector:
    def __init__(self, merchants_config: Dict[str, Any]):
        """
        Initializes the selector with the parsed YAML config dict.
        """
        self.merchants_by_category = merchants_config

    def select_merchant(self, category: str, city: str) -> Optional[Dict[str, Any]]:
        """
        Filters merchants by category and city availability, then picks one 
        using their market_share_weight.
        """
        category_merchants = self.merchants_by_category.get(category, [])
        if not category_merchants:
            return None

        valid_pool: List[Dict[str, Any]] = []
        
        for merchant in category_merchants:
            allowed = merchant.get("allowed_cities", [])
            
            # Match city inside list or check if brand is available NATIONWIDE
            if allowed == "NATIONWIDE" or (isinstance(allowed, list) and city in allowed):
                valid_pool.append(merchant)

        # Fallback to NATIONWIDE brands if no specific local store is present in this city
        if not valid_pool:
            valid_pool = [
                m for m in category_merchants 
                if m.get("allowed_cities") == "NATIONWIDE"
            ]

        if not valid_pool:
            return None

        # Execute random selection using the configured weights
        weights = [m.get("market_share_weight", 1) for m in valid_pool]
        return random.choices(valid_pool, weights=weights, k=1)[0]