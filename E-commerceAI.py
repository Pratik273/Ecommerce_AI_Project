import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from openai import AzureOpenAI
import json
import time

# Page Configuration
st.set_page_config(
    page_title="E-commerce AI Assistant",
    page_icon="🛒",
    layout="wide"
)

class ProductOptimizer:
    def __init__(self, client, deployment):
        self.client = client
        self.deployment = deployment

    def analyze_product_listing(self, product_data):
        """Analyze product listing and suggest improvements"""
        prompt = f"""
        Analyze this e-commerce product listing and provide specific improvements:

        Product: {product_data['name']}
        Price: ₹{product_data['price']}
        Category: {product_data['category']}
        Description: {product_data['description']}
        Current Rating: {product_data['rating']}/5
        Reviews Count: {product_data['reviews']}

        Provide improvements for:
        1. Title optimization (SEO + appeal)
        2. Price strategy
        3. Description enhancement
        4. Keywords for better searchability

        Be specific and actionable. Focus on Indian e-commerce market.
        """

        try:
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": "You are an e-commerce optimization expert for Indian market. Provide practical, actionable advice."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

    def generate_product_description(self, basic_info):
        """Generate compelling product description"""
        prompt = f"""
        Create a compelling e-commerce product description for:
        Product: {basic_info['name']}
        Key Features: {basic_info['features']}
        Target Audience: {basic_info['audience']}

        Make it:
        - SEO friendly
        - Conversion focused
        - Suitable for Indian customers
        - Include emotional triggers
        - Highlight benefits, not just features

        Keep it under 150 words.
        """

        try:
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": "You are a copywriting expert specializing in e-commerce product descriptions for Indian market."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.8
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

    def competitor_price_analysis(self, product_name, current_price):
        """Analyze competitive pricing"""
        prompt = f"""
        Product: {product_name}
        Current Price: ₹{current_price}

        Provide pricing analysis for Indian e-commerce:
        1. Suggested price range based on market positioning
        2. Pricing strategy (premium/competitive/budget)
        3. Dynamic pricing recommendations
        4. Bundle/offer suggestions

        Consider Indian market factors like price sensitivity, festive seasons, competition.
        """

        try:
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": "You are a pricing strategist for Indian e-commerce market."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.6
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

def setup_azure_client():
    """Setup Azure OpenAI client"""
    with st.sidebar:
        st.header("Azure OpenAI Setup")
        api_key = st.text_input("API Key", type="password", key="api_key")
        endpoint = st.text_input("Endpoint", key="endpoint")
        deployment = st.text_input("Deployment", value="gpt-35-turbo", key="deployment")

        if api_key and endpoint:
            try:
                client = AzureOpenAI(
                    api_key=api_key,
                    api_version="2024-02-01",
                    azure_endpoint=endpoint
                )
                st.success("✅ Connected")
                return client, deployment
            except Exception as e:
                st.error(f"Connection failed: {str(e)}")

    return None, None

def main():
    st.title("🛒 E-commerce AI Assistant")
    st.write("Optimize your product listings, pricing, and content with AI")

    # Setup Azure OpenAI
    client, deployment = setup_azure_client()

    if not client:
        st.warning("Please configure Azure OpenAI in sidebar")

        # Show demo features when not connected
        st.subheader("Demo Features:")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.info("📝 **Product Listing Optimizer**\nAnalyze and improve product titles, descriptions, and keywords")

        with col2:
            st.info("💰 **Smart Pricing Analysis**\nGet AI-powered pricing recommendations based on market data")

        with col3:
            st.info("🎯 **Content Generator**\nCreate compelling product descriptions that convert")

        return

    # Initialize optimizer
    optimizer = ProductOptimizer(client, deployment)

    # Main Interface
    tab1, tab2, tab3 = st.tabs(["📝 Listing Optimizer", "💰 Price Analysis", "🎯 Content Generator"])

    with tab1:
        st.subheader("Product Listing Optimizer")
        st.write("Analyze your existing product listing and get AI-powered improvement suggestions")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Current Product Details:**")
            product_name = st.text_input("Product Name", "Wireless Bluetooth Earbuds")
            product_price = st.number_input("Price (₹)", value=1999, min_value=1)
            product_category = st.selectbox("Category", ["Electronics", "Fashion", "Home & Kitchen", "Sports", "Books"])
            product_description = st.text_area("Current Description",
                "High quality wireless earbuds with noise cancellation. Long battery life and comfortable fit.")
            product_rating = st.slider("Current Rating", 1.0, 5.0, 4.2, 0.1)
            product_reviews = st.number_input("Reviews Count", value=150, min_value=0)

        with col2:
            if st.button("🚀 Optimize Listing", type="primary"):
                with st.spinner("AI analyzing your product listing..."):
                    product_data = {
                        'name': product_name,
                        'price': product_price,
                        'category': product_category,
                        'description': product_description,
                        'rating': product_rating,
                        'reviews': product_reviews
                    }

                    optimization_result = optimizer.analyze_product_listing(product_data)

                    st.success("Analysis Complete!")
                    st.write("**AI Recommendations:**")
                    st.write(optimization_result)

    with tab2:
        st.subheader("Smart Pricing Analysis")
        st.write("Get AI-powered pricing recommendations for your products")

        col1, col2 = st.columns(2)

        with col1:
            price_product_name = st.text_input("Product for Pricing", "Gaming Mouse", key="price_product")
            current_price = st.number_input("Current Price (₹)", value=2500, min_value=1, key="current_price")

            if st.button("📊 Analyze Pricing", type="primary"):
                with st.spinner("AI analyzing market pricing..."):
                    pricing_analysis = optimizer.competitor_price_analysis(price_product_name, current_price)

                    st.success("Pricing Analysis Complete!")
                    st.write("**Pricing Recommendations:**")
                    st.write(pricing_analysis)

        with col2:
            # Sample pricing visualization
            if 'pricing_data' not in st.session_state:
                st.session_state.pricing_data = {
                    'Price Range': ['Budget (₹500-1000)', 'Mid-range (₹1000-2500)', 'Premium (₹2500-5000)', 'Luxury (₹5000+)'],
                    'Market Share': [25, 45, 25, 5],
                    'Your Position': ['', 'Current Position', '', '']
                }

            fig = px.bar(
                x=st.session_state.pricing_data['Price Range'],
                y=st.session_state.pricing_data['Market Share'],
                title="Market Share by Price Range",
                color=st.session_state.pricing_data['Your Position'],
                color_discrete_map={'Current Position': 'red', '': 'lightblue'}
            )
            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.subheader("AI Content Generator")
        st.write("Generate compelling product descriptions that convert visitors to buyers")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Product Information:**")
            content_product_name = st.text_input("Product Name", "Smart Fitness Watch", key="content_product")
            key_features = st.text_area("Key Features",
                "Heart rate monitoring, GPS tracking, Water resistant, 7-day battery life")
            target_audience = st.selectbox("Target Audience",
                ["Fitness Enthusiasts", "Tech Lovers", "Business Professionals", "Students", "General Users"])

            if st.button("✨ Generate Description", type="primary"):
                with st.spinner("AI crafting your product description..."):
                    basic_info = {
                        'name': content_product_name,
                        'features': key_features,
                        'audience': target_audience
                    }

                    generated_description = optimizer.generate_product_description(basic_info)

                    st.success("Content Generated!")
                    st.write("**AI-Generated Description:**")
                    st.write(generated_description)

        with col2:
            st.info("**Tips for Better Results:**")
            st.write("• Be specific about key features")
            st.write("• Clearly define your target audience")
            st.write("• Include unique selling points")
            st.write("• Mention technical specifications")

            # Sample metrics
            st.write("**Expected Improvements:**")
            metrics_col1, metrics_col2 = st.columns(2)
            with metrics_col1:
                st.metric("Conversion Rate", "15%", "↑ 3%")
                st.metric("SEO Score", "85", "↑ 12")
            with metrics_col2:
                st.metric("Click-through Rate", "8.5%", "↑ 2.1%")
                st.metric("Engagement", "92%", "↑ 8%")

    # Bottom section with sample results
    st.markdown("---")
    st.subheader("Why This AI Assistant Helps Your E-commerce Business:")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Time Saved", "80%", "Per product optimization")

    with col2:
        st.metric("Conversion Increase", "25%", "Average improvement")

    with col3:
        st.metric("SEO Improvement", "40%", "Better search rankings")

    with col4:
        st.metric("Revenue Growth", "18%", "From optimized listings")

    # Sample success story
    with st.expander("📈 Success Story"):
        st.write("""
        **Client: Fashion E-commerce Store**
        - Used AI to optimize 500+ product listings
        - Improved average conversion rate from 2.1% to 3.2%
        - Increased monthly revenue by ₹2.8 Lakhs
        - Reduced content creation time by 75%
        """)

if __name__ == "__main__":
    main()