import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import random

# Page config
st.set_page_config(
    page_title="AI Market Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    text-align: center;
    color: #1f2937;
    margin-bottom: 1rem;
}
.sub-header {
    font-size: 1.2rem;
    text-align: center;
    color: #6b7280;
    margin-bottom: 2rem;
}
.metric-card {
    background: white;
    padding: 1rem;
    border-radius: 10px;
    border-left: 4px solid #3b82f6;
    margin: 1rem 0;
}
.opportunity-high {
    background: linear-gradient(90deg, #10b981, #34d399);
    color: white;
    padding: 1rem;
    border-radius: 10px;
    text-align: center;
    font-weight: bold;
}
.opportunity-medium {
    background: linear-gradient(90deg, #f59e0b, #fbbf24);
    color: white;
    padding: 1rem;
    border-radius: 10px;
    text-align: center;
    font-weight: bold;
}
.opportunity-low {
    background: linear-gradient(90deg, #ef4444, #f87171);
    color: white;
    padding: 1rem;
    border-radius: 10px;
    text-align: center;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# Mock data generator
class MarketAnalyzer:
    def __init__(self):
        self.products_db = {
            'Wireless Earbuds': {
                'demand_score': 92,
                'supply_gap': 'High',
                'profit_potential': 85,
                'import_cost': 800,
                'selling_price': 2500,
                'competition_level': 'Medium',
                'growth_trend': 15.2,
                'market_size': '₹45 Cr',
                'make_in_india_score': 78
            },
            'Smart Home Devices': {
                'demand_score': 78,
                'supply_gap': 'Medium',
                'profit_potential': 72,
                'import_cost': 1200,
                'selling_price': 4500,
                'competition_level': 'Low',
                'growth_trend': 12.8,
                'market_size': '₹32 Cr',
                'make_in_india_score': 85
            },
            'Fitness Trackers': {
                'demand_score': 88,
                'supply_gap': 'High',
                'profit_potential': 90,
                'import_cost': 600,
                'selling_price': 3200,
                'competition_level': 'High',
                'growth_trend': 18.5,
                'market_size': '₹28 Cr',
                'make_in_india_score': 82
            },
            'Gaming Accessories': {
                'demand_score': 85,
                'supply_gap': 'Medium',
                'profit_potential': 77,
                'import_cost': 400,
                'selling_price': 1800,
                'competition_level': 'Medium',
                'growth_trend': 22.1,
                'market_size': '₹38 Cr',
                'make_in_india_score': 65
            },
            'Kitchen Appliances': {
                'demand_score': 75,
                'supply_gap': 'Low',
                'profit_potential': 65,
                'import_cost': 1500,
                'selling_price': 5500,
                'competition_level': 'High',
                'growth_trend': 8.9,
                'market_size': '₹52 Cr',
                'make_in_india_score': 90
            }
        }

    def analyze_product(self, product_name):
        return self.products_db.get(product_name, self.products_db['Wireless Earbuds'])

    def get_marketplace_data(self, product_name):
        base_data = self.analyze_product(product_name)
        base_price = base_data['selling_price']

        return {
            'Amazon': {
                'demand': random.choice(['High', 'Very High']),
                'avg_price': base_price + random.randint(-200, 300),
                'competition': random.choice(['Low', 'Medium', 'High']),
                'commission': '15-20%'
            },
            'Flipkart': {
                'demand': random.choice(['Medium', 'High']),
                'avg_price': base_price + random.randint(-300, 200),
                'competition': random.choice(['Medium', 'High']),
                'commission': '12-18%'
            },
            'Meesho': {
                'demand': random.choice(['Medium', 'High']),
                'avg_price': base_price + random.randint(-400, 100),
                'competition': random.choice(['Low', 'Medium']),
                'commission': '8-12%'
            }
        }

    def generate_trend_data(self, product_name):
        dates = [datetime.now() - timedelta(days=x) for x in range(30, 0, -1)]
        base_demand = self.analyze_product(product_name)['demand_score']

        demands = []
        for i, date in enumerate(dates):
            trend = base_demand + random.randint(-10, 15) + (i * 0.5)  # Slight upward trend
            demands.append(max(0, min(100, trend)))

        return pd.DataFrame({
            'Date': dates,
            'Demand_Score': demands
        })

# Initialize analyzer
analyzer = MarketAnalyzer()

# Main app
def main():
    # Header
    st.markdown('<div class="main-header">🚀 AI Market Analyzer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-Powered Product Opportunity Analysis for Indian Market</div>', unsafe_allow_html=True)

    # Sidebar
    st.sidebar.header("🎯 Product Analysis")

    product_options = list(analyzer.products_db.keys())
    selected_product = st.sidebar.selectbox(
        "Select Product Category:",
        product_options
    )

    analyze_button = st.sidebar.button("🔍 Analyze Market Opportunity", type="primary")

    st.sidebar.markdown("---")
    st.sidebar.markdown("** Mission:**")
    st.sidebar.info("Promoting Make In India by identifying supply gaps and connecting with local manufacturers")

    # Main content
    if analyze_button:
        # Loading animation
        with st.spinner('🤖 AI analyzing market data...'):
            time.sleep(2)

        # Get analysis data
        product_data = analyzer.analyze_product(selected_product)
        marketplace_data = analyzer.get_marketplace_data(selected_product)
        trend_data = analyzer.generate_trend_data(selected_product)

        # Success message
        st.success(f"✅ Analysis complete for {selected_product}")

        # Main metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Demand Score", f"{product_data['demand_score']}/100",
                     delta=f"+{product_data['growth_trend']}%")

        with col2:
            profit_margin = ((product_data['selling_price'] - product_data['import_cost']) / product_data['selling_price'] * 100)
            st.metric("Profit Margin", f"{profit_margin:.1f}%",
                     delta="Excellent" if profit_margin > 60 else "Good")

        with col3:
            st.metric("Market Size", product_data['market_size'],
                     delta=f"{product_data['supply_gap']} Gap")

        with col4:
            st.metric("Make in India Score", f"{product_data['make_in_india_score']}/100",
                     delta="High Potential" if product_data['make_in_india_score'] > 80 else "Medium")

        # Opportunity Assessment
        st.markdown("---")
        st.subheader("🎯 Market Opportunity Assessment")

        col1, col2 = st.columns([2, 1])

        with col1:
            # Recommendation based on scores
            avg_score = (product_data['demand_score'] + product_data['profit_potential'] + product_data['make_in_india_score']) / 3

            if avg_score >= 85:
                st.markdown('<div class="opportunity-high">🚀 HIGH OPPORTUNITY - Recommended for Immediate Import</div>',
                           unsafe_allow_html=True)
                recommendation = "Strong import opportunity with high profit potential"
            elif avg_score >= 70:
                st.markdown('<div class="opportunity-medium">⚡ MEDIUM OPPORTUNITY - Consider Strategic Import</div>',
                           unsafe_allow_html=True)
                recommendation = "Moderate opportunity, analyze competition carefully"
            else:
                st.markdown('<div class="opportunity-low">⚠️ LOW OPPORTUNITY - Focus on Make in India</div>',
                           unsafe_allow_html=True)
                recommendation = "Better suited for local manufacturing partnerships"

            st.write(f"**Recommendation:** {recommendation}")

        with col2:
            # Opportunity radar chart
            categories = ['Demand', 'Profit Potential', 'Make in India', 'Market Size']
            scores = [
                product_data['demand_score'],
                product_data['profit_potential'],
                product_data['make_in_india_score'],
                min(100, int(product_data['market_size'].replace('₹', '').replace(' Cr', '')) * 2)
            ]

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=scores,
                theta=categories,
                fill='toself',
                name='Opportunity Score'
            ))
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 100])
                ),
                showlegend=False,
                height=300
            )
            st.plotly_chart(fig_radar, use_container_width=True)

        # Marketplace Analysis
        st.markdown("---")
        st.subheader("🛒 Marketplace Analysis")

        marketplace_df = pd.DataFrame.from_dict(marketplace_data, orient='index')
        marketplace_df['avg_price'] = marketplace_df['avg_price'].apply(lambda x: f"₹{x:,}")

        st.dataframe(marketplace_df, use_container_width=True)

        # Financial Projections
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("💰 Financial Projections")

            import_cost = product_data['import_cost']
            selling_price = product_data['selling_price']
            monthly_orders = st.slider("Expected Monthly Orders", 100, 10000, 1000)

            monthly_revenue = selling_price * monthly_orders
            monthly_profit = (selling_price - import_cost) * monthly_orders
            annual_profit = monthly_profit * 12

            st.metric("Monthly Revenue", f"₹{monthly_revenue:,}")
            st.metric("Monthly Profit", f"₹{monthly_profit:,}")
            st.metric("Annual Profit Projection", f"₹{annual_profit:,}")

        with col2:
            st.subheader("📈 Demand Trend (30 Days)")

            fig_trend = px.line(trend_data, x='Date', y='Demand_Score',
                               title=f"{selected_product} Demand Trend")
            fig_trend.update_layout(height=300)
            st.plotly_chart(fig_trend, use_container_width=True)

        # Make in India Analysis
        st.markdown("---")
        st.subheader("🇮🇳 Make in India Opportunity")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.info(f"**Manufacturing Readiness Score:** {product_data['make_in_india_score']}/100")

        with col2:
            potential_savings = import_cost * 0.3  # Assume 30% cost reduction
            st.info(f"**Potential Cost Savings:** ₹{potential_savings:,.0f} per unit")

        with col3:
            timeline = "6-12 months" if product_data['make_in_india_score'] > 80 else "12-18 months"
            st.info(f"**Manufacturing Timeline:** {timeline}")

        # Action Plan
        st.markdown("---")
        st.subheader("📋 Recommended Action Plan")

        action_steps = [
            "1. **Import Phase:** Start with small batch imports to test market response",
            "2. **Market Testing:** List on Amazon, Flipkart, and Meesho simultaneously",
            "3. **Demand Validation:** Monitor sales for 3-6 months to confirm demand",
            "4. **Manufacturing Partner Search:** Identify potential Indian manufacturers",
            "5. **Make in India Transition:** Gradually shift to local production",
            "6. **Scale Operations:** Expand distribution network across India"
        ]

        for step in action_steps:
            st.write(step)

        # Risk Assessment
        with st.expander("⚠️ Risk Assessment & Mitigation"):
            st.write("**Potential Risks:**")
            st.write("• Quality control challenges")
            st.write("• Currency fluctuation impact")
            st.write("• Regulatory changes")
            st.write("• Competition from established brands")

            st.write("\n**Mitigation Strategies:**")
            st.write("• Partner with certified suppliers")
            st.write("• Use forward contracts for currency hedging")
            st.write("• Stay updated with import regulations")
            st.write("• Focus on unique value propositions")

if __name__ == "__main__":
    main()

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #6b7280;'>
    🚀 Powered by  AI | Connecting Opportunities with Make in India Mission
    </div>
    """,
    unsafe_allow_html=True
)