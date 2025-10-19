from preproccessor import Preproccessor
import pandas as pd


df = pd.read_csv('A:\Загрузки\df.csv')
preproccessor = Preproccessor(df)
# preproccessor.to_datetime()
# preproccessor.fill_nans_del_ncorrect()
# preproccessor.del_old_data()
# preproccessor.new_feat()
# preproccessor.del_cor_feat(0.8)
# preproccessor.del_disp(0.1)
# preproccessor.OHE_MTE()
# preproccessor.RMSE()
preproccessor.ONECLICK()