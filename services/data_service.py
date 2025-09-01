import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict

class DataService:
    def __init__(self):
        """Initialize the data service with sample datasets"""
        self.datasets = {
            'sales': self._generate_sales_data(),
            'customers': self._generate_customer_data(),
            'marketing': self._generate_marketing_data()
        }
    
    def get_dataset(self, dataset_name: str) -> pd.DataFrame:
        """Get a specific dataset"""
        if dataset_name not in self.datasets:
            raise ValueError(f"Dataset '{dataset_name}' not found")
        return self.datasets[dataset_name].copy()
    
    def get_available_datasets(self) -> list:
        """Get list of available datasets"""
        return list(self.datasets.keys())
    
    def _generate_sales_data(self) -> pd.DataFrame:
        """Generate sample sales data"""
        np.random.seed(42)
        
        # Date range for the last 12 months
        start_date = datetime.now() - timedelta(days=365)
        dates = pd.date_range(start=start_date, periods=365, freq='D')
        
        products = ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smart Watch']
        regions = ['North', 'South', 'East', 'West']
        
        data = []
        for date in dates:
            # Create multiple sales records per day
            num_sales = np.random.poisson(5)  # Average 5 sales per day
            for _ in range(num_sales):
                product = np.random.choice(products)
                region = np.random.choice(regions)
                
                # Product-specific pricing and seasonal trends
                base_prices = {
                    'Laptop': 1200,
                    'Smartphone': 800,
                    'Tablet': 400,
                    'Headphones': 150,
                    'Smart Watch': 300
                }
                
                base_price = base_prices[product]
                # Add some seasonality and randomness
                seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * date.dayofyear / 365)
                price = base_price * seasonal_factor * np.random.uniform(0.8, 1.2)
                
                quantity = np.random.randint(1, 5)
                sales_amount = price * quantity
                
                data.append({
                    'date': date.date(),
                    'product': product,
                    'region': region,
                    'quantity': quantity,
                    'unit_price': round(price, 2),
                    'sales': round(sales_amount, 2),
                    'customer_id': f"CUST_{np.random.randint(1000, 9999)}"
                })
        
        return pd.DataFrame(data)
    
    def _generate_customer_data(self) -> pd.DataFrame:
        """Generate sample customer data"""
        np.random.seed(42)
        
        num_customers = 1000
        
        # Generate customer demographics
        ages = np.random.normal(40, 15, num_customers).astype(int)
        ages = np.clip(ages, 18, 80)  # Reasonable age range
        
        genders = np.random.choice(['Male', 'Female', 'Other'], num_customers, p=[0.48, 0.48, 0.04])
        
        segments = np.random.choice(['Premium', 'Standard', 'Basic'], num_customers, p=[0.2, 0.5, 0.3])
        
        cities = np.random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'], num_customers)
        
        # Generate spending based on segment and age
        base_spending = {'Premium': 2000, 'Standard': 800, 'Basic': 300}
        annual_spending = []
        for segment, age in zip(segments, ages):
            base = base_spending[segment]
            # Age factor (higher spending in middle age)
            age_factor = 1 + 0.5 * np.sin(np.pi * (age - 18) / 62)
            spending = base * age_factor * np.random.uniform(0.5, 1.5)
            annual_spending.append(round(spending, 2))
        
        satisfaction_scores = np.random.normal(7, 1.5, num_customers)
        satisfaction_scores = np.clip(satisfaction_scores, 1, 10)
        
        data = []
        for i in range(num_customers):
            data.append({
                'customer_id': f"CUST_{1000 + i}",
                'age': ages[i],
                'gender': genders[i],
                'segment': segments[i],
                'city': cities[i],
                'annual_spending': annual_spending[i],
                'satisfaction_score': round(satisfaction_scores[i], 1),
                'join_date': (datetime.now() - timedelta(days=np.random.randint(30, 1000))).date()
            })
        
        return pd.DataFrame(data)
    
    def _generate_marketing_data(self) -> pd.DataFrame:
        """Generate sample marketing campaign data"""
        np.random.seed(42)
        
        channels = ['Google Ads', 'Facebook', 'Instagram', 'LinkedIn', 'Twitter', 'Email']
        campaigns = ['Summer Sale', 'Back to School', 'Black Friday', 'New Year', 'Spring Promo']
        
        data = []
        
        # Generate 6 months of daily data
        start_date = datetime.now() - timedelta(days=180)
        dates = pd.date_range(start=start_date, periods=180, freq='D')
        
        for date in dates:
            for channel in channels:
                campaign = np.random.choice(campaigns)
                
                # Channel-specific metrics
                channel_multipliers = {
                    'Google Ads': {'impressions': 10000, 'ctr': 0.03, 'cpc': 1.2},
                    'Facebook': {'impressions': 15000, 'ctr': 0.02, 'cpc': 0.8},
                    'Instagram': {'impressions': 12000, 'ctr': 0.025, 'cpc': 0.9},
                    'LinkedIn': {'impressions': 5000, 'ctr': 0.02, 'cpc': 2.0},
                    'Twitter': {'impressions': 8000, 'ctr': 0.015, 'cpc': 1.0},
                    'Email': {'impressions': 20000, 'ctr': 0.05, 'cpc': 0.1}
                }
                
                base_impressions = channel_multipliers[channel]['impressions']
                base_ctr = channel_multipliers[channel]['ctr']
                base_cpc = channel_multipliers[channel]['cpc']
                
                # Add randomness and day-of-week effects
                weekday_factor = 1.2 if date.weekday() < 5 else 0.8  # Higher on weekdays
                
                impressions = int(base_impressions * weekday_factor * np.random.uniform(0.7, 1.3))
                ctr = base_ctr * np.random.uniform(0.8, 1.2)
                clicks = int(impressions * ctr)
                cpc = base_cpc * np.random.uniform(0.9, 1.1)
                ad_spend = clicks * cpc
                
                # Conversion rate varies by channel
                conversion_rates = {
                    'Google Ads': 0.05,
                    'Facebook': 0.03,
                    'Instagram': 0.025,
                    'LinkedIn': 0.04,
                    'Twitter': 0.02,
                    'Email': 0.08
                }
                
                conversion_rate = conversion_rates[channel] * np.random.uniform(0.7, 1.3)
                conversions = int(clicks * conversion_rate)
                
                # Revenue per conversion varies
                avg_order_value = np.random.normal(150, 50)
                avg_order_value = max(50, avg_order_value)  # Minimum order value
                revenue = conversions * avg_order_value
                
                data.append({
                    'date': date.date(),
                    'channel': channel,
                    'campaign': campaign,
                    'impressions': impressions,
                    'clicks': clicks,
                    'ad_spend': round(ad_spend, 2),
                    'conversions': conversions,
                    'revenue': round(revenue, 2),
                    'ctr': round(ctr * 100, 2),  # Convert to percentage
                    'conversion_rate': round(conversion_rate * 100, 2),  # Convert to percentage
                    'roas': round(revenue / ad_spend if ad_spend > 0 else 0, 2)  # Return on ad spend
                })
        
        return pd.DataFrame(data)
    
    def get_dataset_info(self, dataset_name: str) -> Dict:
        """Get information about a dataset"""
        if dataset_name not in self.datasets:
            raise ValueError(f"Dataset '{dataset_name}' not found")
        
        df = self.datasets[dataset_name]
        
        return {
            'name': dataset_name,
            'rows': len(df),
            'columns': len(df.columns),
            'column_names': df.columns.tolist(),
            'data_types': df.dtypes.to_dict(),
            'memory_usage': df.memory_usage().sum(),
            'missing_values': df.isnull().sum().to_dict()
        }