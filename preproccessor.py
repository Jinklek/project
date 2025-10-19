# def fill_nans_del_ncorrect(self):
#         if 'id' in self.df.columns:
#             self.df = self.df.drop('id', axis=1)
#
#         Q1 = self.df['price_doc'].quantile(0.25)
#         Q3 = self.df['price_doc'].quantile(0.75)
#         IQR = Q3 - Q1
#         lower_bound = max(0, Q1 - 1.5 * IQR)
#         upper_bound = Q3 + 1.5 * IQR
#
#         self.df.loc[self.df['life_sq'] == 1, 'life_sq'] = np.nan #self.df.groupby('sub_area')['life_sq'].transform('median')
#         self.df = self.df[self.df['life_sq'] != 0]
#         self.df.loc[self.df['life_sq'] > self.df['full_sq'], 'life_sq'] = np.nan
#         self.df['life_sq'] = self.df.groupby('sub_area')['life_sq'].transform(lambda x: x.fillna(x.median()))
#         self.df['life_sq'] = self.df[['life_sq', 'full_sq']].min(axis=1)
#         self.df['life_sq'] = self.df['life_sq'].fillna(self.df['life_sq'].median())
#
#         self.df = self.df[self.df['full_sq'] > 1]
#         self.df = self.df[self.df['full_sq'] < 350]
#
#         self.df.loc[self.df['kitch_sq'] > self.df['full_sq'], 'kitch_sq'] = np.nan
#         self.df.loc[self.df['kitch_sq'] == 0, 'kitch_sq'] = np.nan
#         self.df['kitch_sq'] = self.df.groupby('sub_area')['kitch_sq'].transform(lambda x: x.fillna(x.median()))
#
#         self.df = self.df[self.df['num_room'] != 0]
#         self.df = self.df[self.df['num_room'] <= 10]
#
#         self.df.loc[self.df['floor'] > self.df['max_floor'], 'floor'] = self.df['max_floor']
#         self.df['max_floor'] = self.df.groupby('sub_area')['max_floor'].transform(lambda x: x.fillna(x.median()))
#         print('ZN0')
#         # self.df.loc[self.df['kitch_sq'] == 1, 'kitch_sq'] = np.nan
#         # self.df['kitch_sq'] = self.df.groupby('full_sq')['kitch_sq'].transform(lambda x: x.fillna(x.median()))
#         # self.df['kitch_sq'] = self.df['kitch_sq'].fillna(self.df['kitch_sq'].median())
#
#
#         print('ZN1')
#         self.df['life_sq'] = self.df.groupby('sub_area')['life_sq'].transform(lambda x: x.fillna(x.median()))
#         self.df['life_sq'] = self.df['life_sq'].fillna(self.df['life_sq'].median())
#         print('ZN2')
#         self.df['state'] = self.df.groupby('sub_area')['state'].transform(lambda x: x.fillna(x.mode()[0] if not x.mode().empty else 'unknown'))
#         self.df['state'] = self.df['state'].fillna(self.df['state'].mode()[0])
#         #--
#         infrastructure_cols = ['preschool_quota', 'school_quota', 'hospital_beds_raion']
#         for col in infrastructure_cols:
#             self.df[col] = self.df.groupby('sub_area')[col].transform(lambda x: x.fillna(x.median()))
#             self.df[col] = self.df[col].fillna(self.df[col].median())
#         print('ZN3')
#         transport_cols = [
#             'metro_min_walk',
#             'metro_km_walk',
#             'railroad_station_walk_km',
#             'railroad_station_walk_min',
#             'ID_railroad_station_walk'
#         ]
#
#         for col in transport_cols:
#             self.df[col] = self.df.groupby('sub_area')[col].transform(lambda x: x.fillna(x.median()))
#             self.df[col] = self.df[col].fillna(self.df[col].median())
#
#         self.df = self.df[(self.df['price_doc'] >= lower_bound) & (self.df['price_doc'] <= upper_bound) & (self.df['price_doc'] >= 1e6) & (
#                     self.df['full_sq'] >= 10) & (self.df['life_sq'] >= 5) & (self.df['price_doc'] / self.df['full_sq'] >= 20_000)]
import pandas as pd
import numpy as np
import re
import seaborn as sns
import matplotlib as plt
from sklearn.feature_selection import VarianceThreshold
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression


class Preproccessor:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.num_features = [col for col in df.columns if df[col].dtype != 'object']
        self.cat_features = [col for col in df.columns if col not in self.num_features]

    def to_datetime(self):
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'], errors='coerce')
        print('min:', self.df['timestamp'].min(), ' ', 'max:', self.df['timestamp'].max())


    def fill_nans_del_ncorrect(self):
        if 'id' in self.df.columns:
            self.df = self.df.drop('id', axis=1)

        Q1 = self.df['price_doc'].quantile(0.25)
        Q3 = self.df['price_doc'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = max(0, Q1 - 1.5 * IQR)
        upper_bound = Q3 + 1.5 * IQR

        self.df.loc[self.df['life_sq'] == 1, 'life_sq'] = np.nan
        self.df = self.df[self.df['life_sq'] != 0]
        self.df.loc[self.df['life_sq'] > self.df['full_sq'], 'life_sq'] = np.nan
        self.df['life_sq'] = self.df.groupby('sub_area')['life_sq'].transform(
            lambda x: x.fillna(x.median()) if x.notna().sum() > 0 else self.df['life_sq'].median()
        )
        self.df['life_sq'] = self.df[['life_sq', 'full_sq']].min(axis=1)
        self.df['life_sq'] = self.df['life_sq'].fillna(self.df['life_sq'].median())

        self.df = self.df[(self.df['full_sq'] > 1) & (self.df['full_sq'] < 350)]

        self.df.loc[self.df['kitch_sq'] > self.df['full_sq'], 'kitch_sq'] = np.nan
        self.df.loc[self.df['kitch_sq'] == 0, 'kitch_sq'] = np.nan
        self.df['kitch_sq'] = self.df.groupby('sub_area')['kitch_sq'].transform(
            lambda x: x.fillna(x.median()) if x.notna().sum() > 0 else self.df['kitch_sq'].median()
        )
        self.df['kitch_sq'] = self.df['kitch_sq'].fillna(self.df['kitch_sq'].median())

        self.df = self.df[(self.df['num_room'] > 0) & (self.df['num_room'] <= 10)]

        self.df.loc[self.df['floor'] > self.df['max_floor'], 'floor'] = self.df['max_floor']
        self.df['max_floor'] = self.df.groupby('sub_area')['max_floor'].transform(
            lambda x: x.fillna(x.median()) if x.notna().sum() > 0 else self.df['max_floor'].median()
        )

        self.df['state'] = self.df.groupby('sub_area')['state'].transform(
            lambda x: x.fillna(x.mode()[0] if not x.mode().empty else 'unknown')
        )
        self.df['state'] = self.df['state'].fillna(self.df['state'].mode()[0])

        infrastructure_cols = ['preschool_quota', 'school_quota', 'hospital_beds_raion']
        for col in infrastructure_cols:
            self.df[col] = self.df.groupby('sub_area')[col].transform(
                lambda x: x.fillna(x.median()) if x.notna().sum() > 0 else self.df[col].median()
            )

        transport_cols = [
            'metro_min_walk', 'metro_km_walk', 'railroad_station_walk_km',
            'railroad_station_walk_min', 'ID_railroad_station_walk'
        ]
        for col in transport_cols:
            self.df[col] = self.df.groupby('sub_area')[col].transform(
                lambda x: x.fillna(x.median()) if x.notna().sum() > 0 else self.df[col].median()
            )

        self.df = self.df[
            (self.df['price_doc'] >= lower_bound) &
            (self.df['price_doc'] <= upper_bound) &
            (self.df['price_doc'] >= 1e6) &
            (self.df['full_sq'] >= 10) &
            (self.df['life_sq'] >= 5) &
            (self.df['price_doc'] / self.df['full_sq'] >= 20_000)
            ]

    def del_old_data(self):
        self.df = self.df[(self.df['build_year'] >= 2010) & (self.df['build_year'] <= 2025)]

    def new_feat(self):
        children_cols = ['0_6_all', '7_14_all', '0_17_all']
        self.df['share_children'] = self.df[children_cols].sum(axis=1) / self.df['full_all']
        self.df['share_adults'] = self.df['work_all'] / self.df['full_all']
        self.df['share_elderly'] = self.df['ekder_all'] / self.df['full_all']
        cols_to_drop = children_cols + [
            '0_6_male', '0_6_female', '7_14_male', '7_14_female',
            '0_17_male', '0_17_female', '16_29_male', '16_29_female',
            '0_13_all', '0_13_male', '0_13_female',
            'male_f', 'female_f',
            'young_all', 'young_male', 'young_female',
            'work_male', 'work_female',
            'ekder_male', 'ekder_female', 'ekder_all'
        ]
        self.df = self.df.drop(columns=[c for c in cols_to_drop if c in self.df.columns])

        infra_cols = [c for c in self.df.columns if any(k in c for k in ['_count_', '_sum_', '_avg_', '_sqm_', '_part_'])]
        keep_cols = [c for c in infra_cols if re.search(r'(_count_3000|_part_3000)$', c)]
        drop_cols = [c for c in infra_cols if c not in keep_cols]
        self.df = self.df.drop(columns=drop_cols)
        infra_3000_cols = [c for c in self.df.columns if '_3000' in c]
        self.df['infrastructure_3000'] = self.df[infra_3000_cols].sum(axis=1)
        self.df = self.df.drop(columns=infra_3000_cols)
        col = 'infrastructure_3000'
        position = 4
        col_data = self.df.pop(col)
        self.df.insert(position, col, col_data)

    def del_cor_feat(self,threshold=0.8):
        numeric_df = self.df.select_dtypes(include=['int64', 'float64'])
        corr_matrix = numeric_df.corr().abs()
        corrs = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        col_for_drop = [col for col in corrs.columns if any(corrs[col] > threshold)]
        self.df = self.df.drop(columns=col_for_drop)

    def del_disp(self,threshold=0.1):
        num_features = [col for col in self.df.columns if
                        self.df[col].dtype != 'object' and col != 'price_doc' and col != 'timestamp']
        cutter = VarianceThreshold(threshold=threshold)
        cutter.fit(self.df[num_features])
        cols = [col for col in num_features if col not in cutter.get_feature_names_out()]
        self.df = self.df.drop(columns=cols)

    def OHE_MTE(self):
        cat_features = [col for col in self.df.columns if self.df[col].dtype == 'object']
        for col in cat_features:
            if self.df[col].nunique() < 5:
                ohe = pd.get_dummies(self.df[col], prefix=col, drop_first=True)
                self.df = pd.concat((self.df.drop(col, axis=1), ohe), axis=1)
            else:
                mte = self.df.groupby(col)['price_doc'].mean()
                self.df[col] = self.df[col].map(mte)

    def RMSE(self):
        alpha = 0.5
        df_sorted = self.df.sort_values('timestamp')
        X = df_sorted.drop(columns=['price_doc', 'timestamp'])
        y = df_sorted['price_doc']
        tscv = TimeSeriesSplit(n_splits=5)
        for fold, (train_idx, test_idx) in enumerate(tscv.split(X), 1):
            X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
            y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

            #pipe = Pipeline([("scaler", StandardScaler()), ('Ridge', Ridge(alpha=alpha, random_state=42, max_iter=10000))])
            #pipe.fit(X_train, y_train)
            model = LinearRegression()
            model.fit(X_train, y_train)

            y_train_pred = model.predict(X_train)
            y_test_pred = model.predict(X_test)
            rmse_train = np.sqrt(mean_squared_error(y_train, y_train_pred))
            rmse_test = np.sqrt(mean_squared_error(y_test, y_test_pred))
            print(f"Split {fold} RMSE Train: {rmse_train:.2f}, Test: {rmse_test:.2f}")
            print(abs(rmse_train - rmse_test))

    def ONECLICK(self,threshold_cor=0.8,threshold_disp=0.1):
        self.to_datetime()
        self.fill_nans_del_ncorrect()
        self.del_old_data()
        self.new_feat()
        self.del_cor_feat(threshold_cor)
        self.del_disp(threshold_disp)
        self.OHE_MTE()
        self.RMSE()
