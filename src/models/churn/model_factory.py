from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

import xgboost as xgb
import lightgbm as lgb
class ModelFactory :
    def __init__(self,y):
        self.y = y
    def build_models(self):
        scale_pos_weight = (
                    (self.y == 0).sum()
                    /
                    (self.y == 1).sum()
                )
        return{
            "logistic_regression":
                                     LogisticRegression(
                                         class_weight="balanced",
                                         max_iter=1000,
                                         random_state=42,
                                     ),
                     
            "random_forest":
                                     RandomForestClassifier(
                                         class_weight="balanced",
                                         random_state=42,
                                         n_jobs=-1,
                                     ),
                     
                                 "xgboost":
                                     xgb.XGBClassifier(
                                         scale_pos_weight=scale_pos_weight,
                                         random_state=42,
                                         eval_metric="logloss",
                                     ),
                     
                                 "lightgbm":
                                     lgb.LGBMClassifier(
                                         class_weight="balanced",
                                         random_state=42,
                                         verbose=-1,
                                     ),
                             }
        
                    
        