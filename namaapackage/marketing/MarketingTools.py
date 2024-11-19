import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

class CohortAnalysis():
    def __init__(self, df, year, date_col, cohort_col, cohort_name, id_col):
        """
        df: pandas dataframe
        year (int): year you want to filter
        date_col (str): date column name in your df
        cohort_col : cohort column
        cohort_name : cohort name
        id_col : customer id column
        """
        self.df = df
        self.year = year
        self.date_col = date_col
        self.cohort_col = cohort_col
        self.cohort_name = cohort_name
        self.id_col = id_col
    
    def __simplify_data(self):
        df = self.df[[self.date_col, self.id_col, self.cohort_col]].copy()
        return df
    
    def __get_year_and_month(self):
        df = self.__simplify_data()
        df['invoice_year'] = df[self.date_col].dt.year
        df['invoice_month'] = df[self.date_col].dt.month
        return df
    
    def __filter_data(self):
        try:
            df = self.__get_year_and_month()
            df = df[(df['invoice_year'] == self.year) & 
                    (df[self.cohort_col] == self.cohort_name)]
            return df
        except KeyError:
            print(f"{self.cohort_col} not found in your data")
    
    def __get_first_invoice_month(self):
        df = self.__filter_data()
        cohort = df.groupby(self.id_col)['invoice_month'].min().reset_index()
        cohort.columns = [self.id_col, 'first_invoice_month']
        df = df.merge(cohort, on=self.id_col, how='left')
        return df
    
    def __get_month_diff(self):
        df = self.__get_first_invoice_month()
        df['month_diff'] = df.apply(lambda row : row['invoice_month'] - row['first_invoice_month']
                                    if np.isfinite(row['invoice_month']) and np.isfinite(row['first_invoice_month'])
                                    else np.nan, axis=1)
        return df
    
    def check_and_pivot(self):
        df_new = self.__get_month_diff()

        # month without any transaction
        exclude_first = [i for i in range(1, 13) if i not in df_new.first_invoice_month.unique()]
        exclude_diff = [i for i in range(0, 12) if i not in df_new.month_diff.unique()]

        # check if there is any month without transaction
        if len(exclude_first) > 0 or len(exclude_diff) > 0:
            new_df = df_new.copy()

            # make fake data
            new_rows =[]
            for i in exclude_first:
                x = {f'{self.date_col}': f'{self.year}-{i}-{i}',
                    self.id_col:'abc',
                    f'{self.cohort_col}': self.cohort_name,
                    'invoice_year': self.year,
                    'invoice_month': i,
                    'first_invoice_month':i,
                    'month_diff': 0}
                new_rows.append(x)

            for i in exclude_diff:
                x = {f'{self.date_col}': f'self.year-{i}-{i}',
                    self.id_col:'abc',
                    '{self.cohort_col}': self.cohort_name,
                    'invoice_year': self.year,
                    'invoice_month': 12,
                    'first_invoice_month':1,
                    'month_diff': i}
                new_rows.append(x)

            # add fake data into new dataframe
            new_df = new_df.append(new_rows, ignore_index=True)

            pivot = pd.pivot_table(new_df,
                                   index='first_invoice_month',
                                   columns='month_diff',
                                   values=self.id_col,
                                   aggfunc=pd.Series.nunique)

            headers = [i for i in range(1, 13)]

            months = ['Jan', 'Feb', 'Mar',
                      'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep',
                      'Oct', 'Nov', 'Dec']

            months = {headers[i]: months[i] for i in range(len(headers))}

            # replace fake data with 0.0 in pivot table
            for i in exclude_first:
                pivot[0][i] = 0.0

            for i in exclude_diff:
                pivot[i][1] = 0.0

            pivot = pivot.rename(index=months)
            pivot.index.name = 'First Invoice Month'
            pivot.columns.name = 'Repeat Order After (month)'

            pivot = pivot.div(pivot[0], axis=0)
            pivot = pivot.fillna(0.0)

            return pivot

        else:
            pivot = pd.pivot_table(df_new,
                                   index='first_invoice_month',
                                   columns='month_diff',
                                   values=self.id_col,
                                   aggfunc=pd.Series.nunique)

            headers = [i for i in range(1, 13)]

            months = ['Jan', 'Feb', 'Mar',
                      'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep',
                      'Oct', 'Nov', 'Dec']

            months = {headers[i]: months[i] for i in range(len(headers))}

            pivot = pivot.rename(index=months)
            pivot.index.name = 'First Invoice Month'
            pivot.columns.name = 'Repeat Order After (month)'

            pivot = pivot.div(pivot[0], axis=0)
            pivot = pivot.fillna(0.0)
            return pivot
    
    def visualize(self, color="Blues", figsize=(12, 10)):
        pivot = self.check_and_pivot()
        fig, axes = plt.subplots(1, 1, figsize=figsize)
        fig.set_dpi = 300
        sns.heatmap(pivot, cmap=color, annot=True,
                    ax=axes, fmt='.0%')

        axes.set_xlabel("Repeat Order After (Month)", weight='bold')
        axes.set_ylabel("First Invoice Month", weight='bold')
        axes.set_title(f"{self.cohort_name} Sales Cohort")
        axes.set_yticklabels(axes.get_yticklabels(), rotation=360)

        fig.savefig(os.path.join(os.getcwd(),
                f"{self.cohort_name} Sales Cohort.png"),
                    bbox_inches='tight', dpi=fig.dpi)
    
    def execute(self):
        self.check_and_pivot()
        self.visualize()

class RFM():
    def __init__(self, df, customer_id_col, order_date_col, sales_col, quantity_col):
        """
        Args:
        df : pandas dataframe
        customer_id_col (str): customer  id column name
        order_date_col (str): order date column name
        sales_col (str): sales column name
        quantity_col (str):  quantity sold column name
        """
        
        self.customer_id_col = customer_id_col
        self.order_date_col = order_date_col
        self.sales_col = sales_col
        self.quantity_col = quantity_col
        self.df = df[[self.customer_id_col, self.order_date_col, self.sales_col, self.quantity_col]]
   
    def calculate_r(self):
        df_recency = self.df.groupby(by=self.customer_id_col,as_index=False)[self.order_date_col].max()
        df_recency.columns = ['Customer ID', 'LastPurchaseDate']
        recent_date = df_recency['LastPurchaseDate'].max()
        df_recency['Recency'] = df_recency['LastPurchaseDate'].apply(lambda x: (recent_date - x).days)
        return df_recency
    
    def calculate_f(self):
        frequency_df = self.df.drop_duplicates().groupby(by=[self.customer_id_col], as_index=False)[self.order_date_col].count()
        frequency_df.columns = ['Customer ID', 'Frequency']
        return frequency_df
    
    def calculate_m(self):
        self.df['Total'] = self.df[self.sales_col] * self.df[self.quantity_col]
        monetary_df = self.df.groupby(by=self.customer_id_col, as_index=False)['Total'].sum()
        monetary_df.columns = ['Customer ID', 'Monetary']
        return monetary_df
    
    def rfm_table(self, r_weight, f_weight, m_weight):
        """_summary_

        Args:
            r_weight (float): weight to be assigned for recency score
            f_weight (float): weight to be assigned for frequency score
            m_weight (float): weight to be assigned for monetary score

        Returns:
            dataframe: rfm table with segmented customer to 5 segments
        """
        self.r_weight = r_weight
        self.f_weight = f_weight
        self.m_weight = m_weight
        
        df_recency = self.calculate_r()
        df_freq = self.calculate_f()
        df_monetary = self.calculate_m()
        
        rf_df = df_recency.merge(df_freq, on=self.customer_id_col)
        rfm_df = rf_df.merge(df_monetary, on=self.customer_id_col).drop(columns='LastPurchaseDate')
        
        rfm_df['R_rank'] = rfm_df['Recency'].rank(ascending=False)
        rfm_df['F_rank'] = rfm_df['Frequency'].rank(ascending=True)
        rfm_df['M_rank'] = rfm_df['Monetary'].rank(ascending=True)

        # normalizing the rank of the customers
        rfm_df['R_rank_norm'] = (rfm_df['R_rank']/rfm_df['R_rank'].max())*100
        rfm_df['F_rank_norm'] = (rfm_df['F_rank']/rfm_df['F_rank'].max())*100
        rfm_df['M_rank_norm'] = (rfm_df['F_rank']/rfm_df['M_rank'].max())*100

        rfm_df.drop(columns=['R_rank', 'F_rank', 'M_rank'], inplace=True)
        
        rfm_df['RFM_Score'] = self.r_weight * rfm_df['R_rank_norm'] + self.f_weight * rfm_df['F_rank_norm'] + self.m_weight * rfm_df['M_rank_norm']
        rfm_df['RFM_Score'] *= 0.05
        rfm_df = rfm_df.round(2)
        
        rfm_df["Customer_segment"] = rfm_df['RFM_Score'].map(lambda x: "Top Customer" if x > 4.5
                                                             else "High Value Customer" if x > 4 and x < 4.5
                                                             else "Medium Value Customer" if x > 3 and x < 4
                                                             else "Low Value Customer" if x > 1.6 and x < 3
                                                             else "Probably Lost Customer")
        
        rfm_df = rfm_df[["Customer ID", "Customer Name", "Recency", "Frequency", "Monetary", "Customer_segment"]]
        rfm_df.drop_duplicates(keep="first", inplace=True)
        
        return rfm_df