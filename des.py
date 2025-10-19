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