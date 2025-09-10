import streamlit as st
import time
import asyncio
from openai import AzureOpenAI

# Page config
st.set_page_config(page_title="Simple Multi-Agent AI", page_icon="🤖", layout="wide")

class Agent:
    def __init__(self, name, role, client, deployment):
        self.name = name
        self.role = role
        self.client = client
        self.deployment = deployment

    async def process(self, query):
        """Process user query with AI"""
        try:
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": self.role},
                    {"role": "user", "content": query}
                ],
                max_tokens=300,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

class MultiAgentSystem:
    def __init__(self, client, deployment):
        self.agents = {
            "Researcher": Agent(
                "Research Agent",
                "You are a research specialist. Provide factual information and data about the topic.",
                client, deployment
            ),
            "Analyst": Agent(
                "Analysis Agent",
                "You are an analytical expert. Analyze the information and provide insights.",
                client, deployment
            ),
            "Advisor": Agent(
                "Advisory Agent",
                "You are a strategic advisor. Provide actionable recommendations based on analysis.",
                client, deployment
            )
        }

    async def run_analysis(self, user_query):
        """Run all agents on the query"""
        results = {}

        # Agent 1: Research
        st.write("🔍 Research Agent working...")
        research_result = await self.agents["Researcher"].process(f"Research this topic: {user_query}")
        results["Research"] = research_result
        time.sleep(1)

        # Agent 2: Analysis (uses research context)
        st.write("📊 Analysis Agent working...")
        analysis_query = f"Analyze this information about '{user_query}': {research_result[:500]}"
        analysis_result = await self.agents["Analyst"].process(analysis_query)
        results["Analysis"] = analysis_result
        time.sleep(1)

        # Agent 3: Recommendations (uses both previous results)
        st.write("💡 Advisory Agent working...")
        advisor_query = f"Based on this research and analysis about '{user_query}', provide actionable recommendations. Research: {research_result[:300]} Analysis: {analysis_result[:300]}"
        advisor_result = await self.agents["Advisor"].process(advisor_query)
        results["Recommendations"] = advisor_result

        return results

def main():
    st.title("🤖 Simple Multi-Agent AI System")
    st.write("Ask any question - 3 AI agents will work together to give you comprehensive answers")

    # Azure OpenAI Setup
    st.sidebar.header("Azure OpenAI Setup")
    api_key = st.sidebar.text_input("API Key", type="password")
    endpoint = st.sidebar.text_input("Endpoint URL")
    deployment = st.sidebar.text_input("Deployment Name", value="gpt-35-turbo")

    # Check if Azure OpenAI is configured
    if not all([api_key, endpoint, deployment]):
        st.warning("Please configure Azure OpenAI in the sidebar to continue")
        st.info("**How it works:** Enter your question, and 3 AI agents will collaborate:\n- Research Agent: Gathers information\n- Analysis Agent: Analyzes the data\n- Advisory Agent: Provides recommendations")
        return

    try:
        client = AzureOpenAI(
            api_key=api_key,
            api_version="2024-02-01",
            azure_endpoint=endpoint
        )
        st.sidebar.success("✅ Connected to Azure OpenAI")
    except Exception as e:
        st.sidebar.error(f"❌ Connection failed: {str(e)}")
        return

    # User Input
    st.subheader("Ask Your Question")
    user_query = st.text_input("Enter your question:", placeholder="e.g., What are the business opportunities in electric vehicles in India?")

    if st.button("🚀 Run Multi-Agent Analysis"):
        if not user_query.strip():
            st.warning("Please enter a question")
            return

        # Initialize system
        system = MultiAgentSystem(client, deployment)

        # Create progress container
        progress_container = st.container()
        results_container = st.container()

        with progress_container:
            st.write("**Multi-Agent Processing Started...**")

            # Run async analysis
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                results = loop.run_until_complete(system.run_analysis(user_query))
            finally:
                loop.close()

            st.success("✅ All agents completed successfully!")

        # Display Results
        with results_container:
            st.markdown("---")
            st.subheader("🎯 Multi-Agent Results")

            # Create tabs for each agent result
            tab1, tab2, tab3 = st.tabs(["🔍 Research", "📊 Analysis", "💡 Recommendations"])

            with tab1:
                st.write("**Research Agent Findings:**")
                st.write(results["Research"])

            with tab2:
                st.write("**Analysis Agent Insights:**")
                st.write(results["Analysis"])

            with tab3:
                st.write("**Advisory Agent Recommendations:**")
                st.write(results["Recommendations"])

            # Summary
            st.markdown("---")
            st.subheader("📋 Summary")
            st.info(f"**Question:** {user_query}")
            st.info("**Process:** Research Agent gathered information → Analysis Agent provided insights → Advisory Agent gave recommendations")
            st.success("**Result:** Comprehensive multi-perspective answer using 3 specialized AI agents")

if __name__ == "__main__":
    main()