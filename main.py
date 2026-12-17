import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Simulate informal worker digital footprint data
np.random.seed(42)
n = 5000
df = pd.DataFrame({
    'mobile_usage_hours': np.random.exponential(2.5, n),
    'market_visits_per_week': np.random.poisson(3, n),
    'income_proxy': np.random.lognormal(7.2, 1.1, n),
    'sms_keywords_health': np.random.binomial(1, 0.12, n),
    'age': np.random.randint(18, 65, n),
    'insurance_enrolled': np.random.binomial(1, 0.28, n)  # baseline coverage
})

# Engineer feature: potential engagement
df['engagement_score'] = (df['mobile_usage_hours'] > 3).astype(int) + \
                        (df['sms_keywords_health']).astype(int) + \
                        (df['market_visits_per_week'] > 2).astype(int)

# Model: Predict likelihood of enrollment if contacted
X = df[['mobile_usage_hours', 'market_visits_per_week', 'income_proxy', 
        'sms_keywords_health', 'age', 'engagement_score']]
y = df['insurance_enrolled']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Predict propensity to enroll
df['enrollment_propensity'] = model.predict_proba(X)[:, 1]

# Target high-propensity group
target_group = df[df['enrollment_propensity'] > df['enrollment_propensity'].quantile(0.75)]
print(f"High-propensity outreach group size: {len(target_group)} individuals")

# Estimate ROI
projected_conversion = 0.30  # 30% expected response
avg_annual_premium = 80  # USD
avg_admin_cost_per_contact = 5
expected_revenue = len(target_group) * projected_conversion * avg_annual_premium
campaign_cost = len(target_group) * avg_admin_cost_per_contact
roi = (expected_revenue - campaign_cost) / campaign_cost

print(f"Expected ROI of campaign: {roi:.2%}")
