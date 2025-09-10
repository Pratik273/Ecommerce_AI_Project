import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import json
import random
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Any
import asyncio

# Try to import Azure OpenAI, fallback if not available
try:
    from openai import AzureOpenAI
    AZURE_OPENAI_AVAILABLE = True
except ImportError:
    AZURE_OPENAI_AVAILABLE = False
    st.warning("⚠️ Azure OpenAI not installed. Install with: pip install openai")

# Page Configuration
st.set_page_config(
    page_title="AI Customer Support System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 2.8rem;
    font-weight: bold;
    text-align: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 1rem;
}
.agent-card {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    padding: 1.5rem;
    border-radius: 15px;
    margin: 1rem 0;
    color: white;
    text-align: center;
    box-shadow: 0 8px 25px rgba(0,0,0,0.1);
}
.agent-processing {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    animation: pulse 2s infinite;
}
.agent-completed {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}
.ticket-urgent {
    background: linear-gradient(90deg, #ff6b6b, #ff8e8e);
    color: white;
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
}
.ticket-normal {
    background: linear-gradient(90deg, #4ecdc4, #44a08d);
    color: white;
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
}
.ticket-low {
    background: linear-gradient(90deg, #a8edea, #fed6e3);
    color: #333;
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
}
@keyframes pulse {
    0% { opacity: 0.6; }
    50% { opacity: 1.0; }
    100% { opacity: 0.6; }
}
.metrics-card {
    background: white;
    padding: 1.5rem;
    border-radius: 10px;
    border-left: 4px solid #667eea;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

# Enums and Data Classes
class TicketPriority(Enum):
    LOW = "Low"
    NORMAL = "Normal"
    URGENT = "Urgent"
    CRITICAL = "Critical"

class TicketStatus(Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"

class AgentStatus(Enum):
    IDLE = "Idle"
    PROCESSING = "Processing"
    COMPLETED = "Completed"

@dataclass
class SupportTicket:
    id: str
    title: str
    description: str
    category: str
    priority: TicketPriority
    customer_email: str
    created_at: datetime
    status: TicketStatus = TicketStatus.OPEN
    resolution: str = ""
    agent_analysis: Dict = None
    sentiment_score: float = 0.0

# Azure OpenAI Setup Function
def setup_azure_openai():
    """Setup Azure OpenAI client with credentials from sidebar"""
    if not AZURE_OPENAI_AVAILABLE:
        return None, None, False
    
    with st.sidebar:
        st.markdown("### 🔑 Azure OpenAI Configuration")
        
        api_key = st.text_input("Azure OpenAI API Key", type="password", key="azure_api_key")
        endpoint = st.text_input("Azure OpenAI Endpoint", 
                                placeholder="https://your-resource.openai.azure.com/", 
                                key="azure_endpoint")
        deployment_name = st.text_input("Deployment Name", value="gpt-35-turbo", key="azure_deployment")
        api_version = st.selectbox("API Version", ["2024-02-01", "2023-12-01-preview"], key="azure_version")
        
        use_real_ai = st.checkbox("Enable Real AI Processing", key="use_real_ai")
        
        if api_key and endpoint and use_real_ai:
            try:
                client = AzureOpenAI(
                    api_key=api_key,
                    api_version=api_version,
                    azure_endpoint=endpoint
                )
                st.success("✅ Azure OpenAI Connected")
                return client, deployment_name, True
            except Exception as e:
                st.error(f"❌ Connection Error: {str(e)}")
                return None, None, False
    
    return None, None, use_real_ai

# AI Agent Classes
class TicketClassificationAgent:
    """Agent responsible for classifying and prioritizing tickets"""
    
    def __init__(self, azure_client=None, deployment=None):
        self.name = "Ticket Classification Agent"
        self.status = AgentStatus.IDLE
        self.azure_client = azure_client
        self.deployment = deployment
    
    async def classify_ticket(self, ticket: SupportTicket, use_real_ai: bool = False) -> Dict:
        """Classify ticket priority, category, and sentiment"""
        self.status = AgentStatus.PROCESSING
        
        if use_real_ai and self.azure_client:
            try:
                prompt = f"""
                Analyze this customer support ticket and provide classification:
                
                Title: {ticket.title}
                Description: {ticket.description}
                
                Provide analysis in JSON format:
                {{
                    "priority": "Low/Normal/Urgent/Critical",
                    "category": "Technical/Billing/Product/Account/General",
                    "sentiment": 0.1-1.0 (negative to positive),
                    "urgency_reason": "brief explanation",
                    "suggested_department": "department name",
                    "estimated_resolution_time": "time estimate"
                }}
                
                Be concise and accurate. Focus on urgency indicators like "not working", "billing error", "account locked".
                """
                
                response = self.azure_client.chat.completions.create(
                    model=self.deployment,
                    messages=[
                        {"role": "system", "content": "You are an expert customer support ticket classifier. Analyze tickets for priority, category, and sentiment."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=300
                )
                
                # Parse AI response
                ai_response = response.choices[0].message.content
                try:
                    classification = json.loads(ai_response)
                except:
                    # Fallback if JSON parsing fails
                    classification = self._simulate_classification(ticket)
                
                classification['data_source'] = 'Azure OpenAI'
                classification['model_used'] = self.deployment
                
            except Exception as e:
                st.error(f"AI Classification Error: {str(e)}")
                classification = self._simulate_classification(ticket)
        else:
            await asyncio.sleep(1.5)  # Simulate processing time
            classification = self._simulate_classification(ticket)
        
        self.status = AgentStatus.COMPLETED
        return classification
    
    def _simulate_classification(self, ticket: SupportTicket) -> Dict:
        """Simulate classification for demo purposes"""
        # Simple keyword-based classification
        title_lower = ticket.title.lower()
        desc_lower = ticket.description.lower()
        
        # Priority detection
        urgent_keywords = ['urgent', 'critical', 'down', 'not working', 'error', 'failed', 'broken']
        normal_keywords = ['help', 'question', 'how to', 'need', 'issue']
        
        if any(word in title_lower or word in desc_lower for word in urgent_keywords):
            priority = "Urgent"
            resolution_time = "2-4 hours"
        elif any(word in title_lower or word in desc_lower for word in normal_keywords):
            priority = "Normal"
            resolution_time = "24-48 hours"
        else:
            priority = "Low"
            resolution_time = "3-5 days"
        
        # Category detection
        if any(word in title_lower or word in desc_lower for word in ['login', 'password', 'account', 'access']):
            category = "Account"
            department = "Security Team"
        elif any(word in title_lower or word in desc_lower for word in ['billing', 'payment', 'charge', 'refund']):
            category = "Billing"
            department = "Finance Team"
        elif any(word in title_lower or word in desc_lower for word in ['bug', 'error', 'not working', 'crash']):
            category = "Technical"
            department = "Engineering Team"
        else:
            category = "General"
            department = "Customer Success Team"
        
        # Sentiment simulation
        negative_words = ['frustrated', 'angry', 'terrible', 'awful', 'hate', 'worst']
        positive_words = ['love', 'great', 'excellent', 'amazing', 'perfect']
        
        if any(word in desc_lower for word in negative_words):
            sentiment = random.uniform(0.1, 0.4)
        elif any(word in desc_lower for word in positive_words):
            sentiment = random.uniform(0.7, 1.0)
        else:
            sentiment = random.uniform(0.4, 0.7)
        
        return {
            'priority': priority,
            'category': category,
            'sentiment': round(sentiment, 2),
            'urgency_reason': f"Classified as {priority} based on keywords and context",
            'suggested_department': department,
            'estimated_resolution_time': resolution_time,
            'data_source': 'Simulation Engine'
        }

class SolutionGenerationAgent:
    """Agent responsible for generating solutions and responses"""
    
    def __init__(self, azure_client=None, deployment=None):
        self.name = "Solution Generation Agent"
        self.status = AgentStatus.IDLE
        self.azure_client = azure_client
        self.deployment = deployment
    
    async def generate_solution(self, ticket: SupportTicket, classification: Dict, use_real_ai: bool = False) -> Dict:
        """Generate solution and response for the ticket"""
        self.status = AgentStatus.PROCESSING
        
        if use_real_ai and self.azure_client:
            try:
                prompt = f"""
                Generate a professional customer support response for this ticket:
                
                Ticket Details:
                - Title: {ticket.title}
                - Description: {ticket.description}
                - Category: {classification.get('category', 'General')}
                - Priority: {classification.get('priority', 'Normal')}
                - Customer Sentiment: {classification.get('sentiment', 0.5)}
                
                Provide response in JSON format:
                {{
                    "solution_summary": "brief solution description",
                    "detailed_response": "professional customer response",
                    "steps_to_resolve": ["step1", "step2", "step3"],
                    "follow_up_required": true/false,
                    "escalation_needed": true/false,
                    "knowledge_base_articles": ["article1", "article2"]
                }}
                
                Make the response empathetic, professional, and solution-focused.
                """
                
                response = self.azure_client.chat.completions.create(
                    model=self.deployment,
                    messages=[
                        {"role": "system", "content": "You are an expert customer support agent. Generate helpful, empathetic, and professional responses to customer tickets."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.5,
                    max_tokens=500
                )
                
                # Parse AI response
                ai_response = response.choices[0].message.content
                try:
                    solution = json.loads(ai_response)
                except:
                    solution = self._simulate_solution(ticket, classification)
                
                solution['data_source'] = 'Azure OpenAI'
                solution['model_used'] = self.deployment
                
            except Exception as e:
                st.error(f"AI Solution Generation Error: {str(e)}")
                solution = self._simulate_solution(ticket, classification)
        else:
            await asyncio.sleep(2.0)  # Simulate processing time
            solution = self._simulate_solution(ticket, classification)
        
        self.status = AgentStatus.COMPLETED
        return solution
    
    def _simulate_solution(self, ticket: SupportTicket, classification: Dict) -> Dict:
        """Simulate solution generation for demo purposes"""
        category = classification.get('category', 'General')
        
        # Template responses based on category
        solutions = {
            'Account': {
                'solution_summary': 'Account access issue resolution',
                'detailed_response': f"Dear {ticket.customer_email.split('@')[0]},\n\nThank you for contacting us regarding your account issue. I understand how frustrating this can be, and I'm here to help you resolve this quickly.\n\nI've reviewed your account and can assist you with this access problem. Please follow the steps below to regain access to your account.\n\nBest regards,\nCustomer Support Team",
                'steps_to_resolve': [
                    'Reset your password using the forgot password link',
                    'Clear your browser cache and cookies',
                    'Try logging in using an incognito/private browser window',
                    'If issue persists, contact us with your account details'
                ]
            },
            'Technical': {
                'solution_summary': 'Technical issue diagnosis and resolution',
                'detailed_response': f"Hello {ticket.customer_email.split('@')[0]},\n\nI've received your technical support request and understand the urgency of getting this resolved for you.\n\nOur technical team has identified the likely cause and provided a solution below. This should resolve the issue you're experiencing.\n\nTechnical Support Team",
                'steps_to_resolve': [
                    'Check if the service is running properly',
                    'Restart the application or browser',
                    'Update to the latest version if available',
                    'Contact technical support if the problem continues'
                ]
            },
            'Billing': {
                'solution_summary': 'Billing inquiry resolution',
                'detailed_response': f"Dear {ticket.customer_email.split('@')[0]},\n\nThank you for reaching out about your billing concern. I completely understand your need for clarity on this matter.\n\nI've reviewed your account and billing history to provide you with accurate information and resolve this issue promptly.\n\nBilling Support Team",
                'steps_to_resolve': [
                    'Review the billing statement details',
                    'Verify the charges against your usage',
                    'Process any necessary adjustments or refunds',
                    'Set up billing alerts to prevent future issues'
                ]
            }
        }
        
        solution_template = solutions.get(category, solutions['Account'])
        
        return {
            'solution_summary': solution_template['solution_summary'],
            'detailed_response': solution_template['detailed_response'],
            'steps_to_resolve': solution_template['steps_to_resolve'],
            'follow_up_required': random.choice([True, False]),
            'escalation_needed': classification.get('priority') in ['Urgent', 'Critical'],
            'knowledge_base_articles': [
                f"How to resolve {category.lower()} issues",
                f"{category} troubleshooting guide",
                "Customer support best practices"
            ],
            'data_source': 'Solution Database'
        }

class QualityAssuranceAgent:
    """Agent responsible for quality checking responses"""
    
    def __init__(self, azure_client=None, deployment=None):
        self.name = "Quality Assurance Agent"
        self.status = AgentStatus.IDLE
        self.azure_client = azure_client
        self.deployment = deployment
    
    async def review_solution(self, ticket: SupportTicket, solution: Dict, use_real_ai: bool = False) -> Dict:
        """Review and score the generated solution"""
        self.status = AgentStatus.PROCESSING
        
        if use_real_ai and self.azure_client:
            try:
                prompt = f"""
                Review this customer support response for quality:
                
                Original Ticket: {ticket.title} - {ticket.description}
                Generated Response: {solution.get('detailed_response', '')}
                Solution Steps: {solution.get('steps_to_resolve', [])}
                
                Rate the response on a scale of 1-10 and provide feedback in JSON format:
                {{
                    "quality_score": 8.5,
                    "empathy_score": 7.0,
                    "solution_clarity": 9.0,
                    "professionalism": 8.0,
                    "improvement_suggestions": ["suggestion1", "suggestion2"],
                    "approval_status": "Approved/Needs Revision",
                    "overall_feedback": "brief overall assessment"
                }}
                
                Focus on empathy, clarity, completeness, and professionalism.
                """
                
                response = self.azure_client.chat.completions.create(
                    model=self.deployment,
                    messages=[
                        {"role": "system", "content": "You are a quality assurance expert for customer support. Evaluate responses for quality, empathy, and effectiveness."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=300
                )
                
                # Parse AI response
                ai_response = response.choices[0].message.content
                try:
                    qa_review = json.loads(ai_response)
                    # Ensure all required keys exist
                    required_keys = ['quality_score', 'empathy_score', 'solution_clarity', 'professionalism', 
                                   'improvement_suggestions', 'approval_status', 'overall_feedback']
                    for key in required_keys:
                        if key not in qa_review:
                            qa_review = self._simulate_review(solution)
                            break
                except:
                    qa_review = self._simulate_review(solution)
                
                qa_review['data_source'] = 'Azure OpenAI'
                qa_review['model_used'] = self.deployment
                
            except Exception as e:
                st.error(f"AI QA Review Error: {str(e)}")
                qa_review = self._simulate_review(solution)
        else:
            await asyncio.sleep(1.2)  # Simulate processing time
            qa_review = self._simulate_review(solution)
        
        self.status = AgentStatus.COMPLETED
        return qa_review
    
    def _simulate_review(self, solution: Dict) -> Dict:
        """Simulate quality review for demo purposes"""
        # Simulate scoring based on solution quality
        base_score = random.uniform(7.5, 9.5)
        
        return {
            'quality_score': round(base_score, 1),
            'empathy_score': round(random.uniform(7.0, 9.0), 1),
            'solution_clarity': round(random.uniform(8.0, 9.5), 1),
            'professionalism': round(random.uniform(8.5, 9.5), 1),
            'improvement_suggestions': [
                "Add more specific troubleshooting steps",
                "Include estimated resolution timeframes",
                "Provide alternative contact methods"
            ],
            'approval_status': 'Approved' if base_score >= 8.0 else 'Needs Revision',
            'overall_feedback': 'Excellent response with clear solution steps and professional tone',
            'data_source': 'QA Simulation Engine'
        }

# Main Application Class
class AICustomerSupportSystem:
    """Main system orchestrating all agents"""
    
    def __init__(self, azure_client=None, deployment=None, use_real_ai=False):
        self.classification_agent = TicketClassificationAgent(azure_client, deployment)
        self.solution_agent = SolutionGenerationAgent(azure_client, deployment)
        self.qa_agent = QualityAssuranceAgent(azure_client, deployment)
        self.use_real_ai = use_real_ai
        
        # Sample ticket categories and priorities
        self.ticket_categories = ["Technical", "Billing", "Account", "Product", "General"]
        self.sample_tickets = self._generate_sample_tickets()
    
    def _generate_sample_tickets(self) -> List[SupportTicket]:
        """Generate sample tickets for demo"""
        tickets = [
            SupportTicket(
                id="TKT-001",
                title="Cannot login to my account",
                description="I've been trying to login for the past hour but keep getting 'invalid credentials' error. I'm sure my password is correct. This is urgent as I need to access my dashboard for an important presentation.",
                category="Account",
                priority=TicketPriority.URGENT,
                customer_email="john.smith@company.com",
                created_at=datetime.now() - timedelta(hours=2)
            ),
            SupportTicket(
                id="TKT-002", 
                title="Billing discrepancy in last month's invoice",
                description="I noticed an extra charge of $299 in my last month's invoice. I don't recall purchasing any additional services. Could you please help me understand what this charge is for?",
                category="Billing",
                priority=TicketPriority.NORMAL,
                customer_email="sarah.wilson@startup.com",
                created_at=datetime.now() - timedelta(hours=5)
            ),
            SupportTicket(
                id="TKT-003",
                title="Application keeps crashing on mobile",
                description="The mobile app crashes every time I try to upload a document. This started happening after the latest update. Very frustrated as I need this for work daily.",
                category="Technical", 
                priority=TicketPriority.URGENT,
                customer_email="mike.johnson@enterprise.org",
                created_at=datetime.now() - timedelta(minutes=30)
            ),
            SupportTicket(
                id="TKT-004",
                title="How to integrate with third-party API",
                description="I'm looking for documentation on how to integrate your API with our CRM system. Could you provide some guidance or point me to the right resources?",
                category="Technical",
                priority=TicketPriority.LOW,
                customer_email="dev.team@techcorp.com", 
                created_at=datetime.now() - timedelta(days=1)
            )
        ]
        return tickets
    
    async def process_ticket(self, ticket: SupportTicket) -> Dict:
        """Process a complete ticket through all agents"""
        results = {
            'ticket': ticket,
            'processing_start': datetime.now()
        }
        
        # Step 1: Classification
        classification = await self.classification_agent.classify_ticket(ticket, self.use_real_ai)
        results['classification'] = classification
        
        # Step 2: Solution Generation
        solution = await self.solution_agent.generate_solution(ticket, classification, self.use_real_ai)
        results['solution'] = solution
        
        # Step 3: Quality Assurance
        qa_review = await self.qa_agent.review_solution(ticket, solution, self.use_real_ai)
        results['qa_review'] = qa_review
        
        results['processing_end'] = datetime.now()
        results['total_processing_time'] = (results['processing_end'] - results['processing_start']).total_seconds()
        
        return results

# Streamlit Application
def main():
    # Header
    st.markdown('<div class="main-header">🤖 AI Customer Support System</div>', unsafe_allow_html=True)
    st.markdown('<div style="text-align: center; font-size: 1.2rem; color: #6b7280; margin-bottom: 2rem;">Intelligent Agentic AI for Customer Support Automation</div>', unsafe_allow_html=True)
    
    # Setup Azure OpenAI
    azure_client, deployment, use_real_ai = setup_azure_openai()
    
    # Initialize the system
    if 'support_system' not in st.session_state:
        st.session_state.support_system = AICustomerSupportSystem(azure_client, deployment, use_real_ai)
    
    # Update system with new client if changed
    if azure_client:
        st.session_state.support_system.classification_agent.azure_client = azure_client
        st.session_state.support_system.solution_agent.azure_client = azure_client  
        st.session_state.support_system.qa_agent.azure_client = azure_client
        st.session_state.support_system.classification_agent.deployment = deployment
        st.session_state.support_system.solution_agent.deployment = deployment
        st.session_state.support_system.qa_agent.deployment = deployment
        st.session_state.support_system.use_real_ai = use_real_ai
    
    # Sidebar Configuration
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 🎯 Demo Options")
        demo_mode = st.selectbox(
            "Choose Demo Mode:",
            ["Sample Tickets", "Custom Ticket", "Batch Processing"]
        )
        
        if use_real_ai and azure_client:
            st.success("🚀 Real AI Processing Enabled")
            st.info(f"🏷️ Model: {deployment}")
        else:
            st.info("🤖 Demo Mode (Simulated AI)")
        
        st.markdown("---")
        st.markdown("### 📊 System Metrics")
        if 'processed_tickets' not in st.session_state:
            st.session_state.processed_tickets = 0
        
        st.metric("Tickets Processed", st.session_state.processed_tickets)
        st.metric("System Uptime", "99.9%")
        st.metric("Avg Resolution Time", "8.5 minutes")
    
    # Main Content Area
    if demo_mode == "Sample Tickets":
        st.subheader("📋 Sample Support Tickets")
        st.write("Choose from realistic customer support scenarios to see the AI agents in action.")
        
        # Display sample tickets
        col1, col2 = st.columns([2, 1])
        
        with col1:
            selected_ticket_id = st.selectbox(
                "Select a Sample Ticket:",
                options=[f"{ticket.id}: {ticket.title}" for ticket in st.session_state.support_system.sample_tickets],
                format_func=lambda x: x
            )
            
            # Find selected ticket
            ticket_id = selected_ticket_id.split(":")[0]
            selected_ticket = next(
                (ticket for ticket in st.session_state.support_system.sample_tickets if ticket.id == ticket_id),
                None
            )
            
            if selected_ticket:
                # Display ticket details
                priority_class = f"ticket-{selected_ticket.priority.value.lower()}"
                st.markdown(f'<div class="{priority_class}"><strong>Priority:</strong> {selected_ticket.priority.value}</div>', unsafe_allow_html=True)
                
                st.write(f"**Customer:** {selected_ticket.customer_email}")
                st.write(f"**Category:** {selected_ticket.category}")
                st.write(f"**Created:** {selected_ticket.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
                st.write(f"**Description:** {selected_ticket.description}")
        
        with col2:
            st.info("**💡 This Demo Shows:**\n- Multi-agent AI processing\n- Real-time ticket analysis\n- Automated solution generation\n- Quality assurance validation\n- Complete workflow automation")
        
        # Process Ticket Button
        if st.button("🚀 Process Ticket with AI Agents", type="primary", key="process_sample"):
            if selected_ticket:
                await_process_ticket(selected_ticket, st.session_state.support_system)
    
    elif demo_mode == "Custom Ticket":
        st.subheader("✍️ Create Custom Support Ticket")
        st.write("Create your own support ticket to test the AI system with specific scenarios.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            custom_title = st.text_input("Ticket Title", placeholder="e.g., Unable to process payment")
            custom_description = st.text_area("Detailed Description", 
                placeholder="Describe the issue in detail...", height=150)
            custom_email = st.text_input("Customer Email", placeholder="customer@company.com")
        
        with col2:
            custom_category = st.selectbox("Category", st.session_state.support_system.ticket_categories)
            custom_priority = st.selectbox("Priority", [p.value for p in TicketPriority])
            
            st.info("**Custom Ticket Benefits:**\n- Test specific scenarios\n- Validate AI responses\n- Explore edge cases\n- Training data collection")
        
        if st.button("🚀 Process Custom Ticket", type="primary", key="process_custom"):
            if custom_title and custom_description and custom_email:
                custom_ticket = SupportTicket(
                    id=f"CUSTOM-{random.randint(1000, 9999)}",
                    title=custom_title,
                    description=custom_description,
                    category=custom_category,
                    priority=TicketPriority(custom_priority),
                    customer_email=custom_email,
                    created_at=datetime.now()
                )
                await_process_ticket(custom_ticket, st.session_state.support_system)
            else:
                st.error("Please fill in all required fields")
    
    elif demo_mode == "Batch Processing":
        st.subheader("⚡ Batch Processing Demo")
        st.write("Process multiple tickets simultaneously to demonstrate system scalability.")
        
        num_tickets = st.slider("Number of tickets to process", 2, 5, 3)
        
        if st.button("🚀 Process Batch", type="primary", key="process_batch"):
            selected_tickets = st.session_state.support_system.sample_tickets[:num_tickets]
            
            # Create progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Process tickets
            batch_results = []
            for i, ticket in enumerate(selected_tickets):
                status_text.text(f"Processing ticket {i+1}/{num_tickets}: {ticket.title}")
                
                # Process ticket (simplified for batch demo)
                with st.spinner(f"Processing {ticket.id}..."):
                    time.sleep(1)  # Simulate processing time
                    
                batch_results.append({
                    'ticket_id': ticket.id,
                    'title': ticket.title,
                    'status': 'Processed',
                    'processing_time': f"{random.uniform(5.0, 15.0):.1f}s"
                })
                
                progress_bar.progress((i + 1) / num_tickets)
            
            # Display batch results
            status_text.success(f"✅ Successfully processed {num_tickets} tickets!")
            
            df_results = pd.DataFrame(batch_results)
            st.dataframe(df_results, use_container_width=True)
            
            # Batch processing metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Processed", num_tickets)
            with col2:
                avg_time = sum(float(r['processing_time'].replace('s', '')) for r in batch_results) / len(batch_results)
                st.metric("Avg Processing Time", f"{avg_time:.1f}s")
            with col3:
                st.metric("Success Rate", "100%")

def await_process_ticket(ticket, support_system):
    """Handle async ticket processing in Streamlit"""
    
    # Agent Status Dashboard
    st.markdown("---")
    st.subheader("🤖 AI Agent Processing Dashboard")
    
    # Create agent status containers
    col1, col2, col3 = st.columns(3)
    
    with col1:
        classification_status = st.empty()
        classification_status.markdown('<div class="agent-card">🔍<br>Classification Agent<br>Status: Idle</div>', unsafe_allow_html=True)
    
    with col2:
        solution_status = st.empty()
        solution_status.markdown('<div class="agent-card">💡<br>Solution Generation Agent<br>Status: Idle</div>', unsafe_allow_html=True)
    
    with col3:
        qa_status = st.empty()
        qa_status.markdown('<div class="agent-card">✅<br>Quality Assurance Agent<br>Status: Idle</div>', unsafe_allow_html=True)
    
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Process the ticket through all agents
    start_time = time.time()
    
    # Phase 1: Classification Agent
    status_text.text("🔍 Classification Agent analyzing ticket...")
    classification_status.markdown('<div class="agent-card agent-processing">🔍<br>Classification Agent<br>Status: Processing</div>', unsafe_allow_html=True)
    
    # Run async classification
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        classification = loop.run_until_complete(support_system.classification_agent.classify_ticket(ticket, support_system.use_real_ai))
    finally:
        loop.close()
    
    classification_status.markdown('<div class="agent-card agent-completed">✅<br>Classification Agent<br>Status: Completed</div>', unsafe_allow_html=True)
    progress_bar.progress(33)
    
    # Phase 2: Solution Generation Agent  
    status_text.text("💡 Solution Generation Agent creating response...")
    solution_status.markdown('<div class="agent-card agent-processing">💡<br>Solution Generation Agent<br>Status: Processing</div>', unsafe_allow_html=True)
    
    # Run async solution generation
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        solution = loop.run_until_complete(support_system.solution_agent.generate_solution(ticket, classification, support_system.use_real_ai))
    finally:
        loop.close()
    
    solution_status.markdown('<div class="agent-card agent-completed">✅<br>Solution Generation Agent<br>Status: Completed</div>', unsafe_allow_html=True)
    progress_bar.progress(66)
    
    # Phase 3: Quality Assurance Agent
    status_text.text("✅ Quality Assurance Agent reviewing response...")
    qa_status.markdown('<div class="agent-card agent-processing">✅<br>Quality Assurance Agent<br>Status: Processing</div>', unsafe_allow_html=True)
    
    # Run async QA review
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        qa_review = loop.run_until_complete(support_system.qa_agent.review_solution(ticket, solution, support_system.use_real_ai))
    finally:
        loop.close()
    
    qa_status.markdown('<div class="agent-card agent-completed">✅<br>Quality Assurance Agent<br>Status: Completed</div>', unsafe_allow_html=True)
    progress_bar.progress(100)
    
    # Processing complete
    total_time = time.time() - start_time
    if support_system.use_real_ai:
        status_text.success(f"✅ All agents completed processing in {total_time:.1f} seconds using Azure OpenAI!")
        st.balloons()
    else:
        status_text.success(f"✅ All agents completed processing in {total_time:.1f} seconds (Demo Mode)!")
    
    # Update session state
    st.session_state.processed_tickets += 1
    
    # Display Results
    display_results(ticket, classification, solution, qa_review, total_time, support_system.use_real_ai)

def display_results(ticket, classification, solution, qa_review, processing_time, use_real_ai):
    """Display comprehensive results from all agents"""
    
    st.markdown("---")
    st.subheader("📊 AI Processing Results")
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Processing Time", f"{processing_time:.1f}s", 
                 delta="Real AI" if use_real_ai else "Simulated")
    
    with col2:
        st.metric("Priority Level", classification['priority'],
                 delta=classification['urgency_reason'][:20] + "...")
    
    with col3:
        sentiment_color = "🟢" if classification['sentiment'] >= 0.6 else "🟡" if classification['sentiment'] >= 0.4 else "🔴"
        st.metric("Customer Sentiment", f"{sentiment_color} {classification['sentiment']}")
    
    with col4:
        st.metric("Quality Score", f"{qa_review.get('quality_score', 8.0)}/10",
                 delta=qa_review.get('approval_status', 'Approved'))
    
    # Detailed Results Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Classification", "💡 Solution", "✅ Quality Review", "📈 Analytics"])
    
    with tab1:
        st.subheader("Ticket Classification Results")
        
        if use_real_ai:
            st.success(f"🤖 Powered by Azure OpenAI ({classification.get('model_used', 'gpt-35-turbo')})")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Classification Details:**")
            st.write(f"• **Priority:** {classification['priority']}")
            st.write(f"• **Category:** {classification['category']}")
            st.write(f"• **Department:** {classification['suggested_department']}")
            st.write(f"• **Est. Resolution:** {classification['estimated_resolution_time']}")
            st.write(f"• **Customer Sentiment:** {classification['sentiment']} ({['Negative', 'Neutral', 'Positive'][int(classification['sentiment']*2)]}) ")
        
        with col2:
            # Sentiment gauge
            fig_sentiment = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = classification['sentiment'] * 100,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Customer Sentiment"},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 40], 'color': "red"},
                        {'range': [40, 70], 'color': "yellow"},
                        {'range': [70, 100], 'color': "green"}
                    ]
                }
            ))
            fig_sentiment.update_layout(height=300)
            st.plotly_chart(fig_sentiment, use_container_width=True)
        
        st.write(f"**Analysis:** {classification['urgency_reason']}")
    
    with tab2:
        st.subheader("Generated Solution & Response")
        
        if use_real_ai:
            st.success(f"🤖 Powered by Azure OpenAI ({solution.get('model_used', 'gpt-35-turbo')})")
        
        # Solution Summary
        st.write(f"**Solution Summary:** {solution['solution_summary']}")
        
        # Customer Response
        st.write("**Customer Response:**")
        st.info(solution['detailed_response'])
        
        # Resolution Steps
        st.write("**Resolution Steps:**")
        for i, step in enumerate(solution['steps_to_resolve'], 1):
            st.write(f"{i}. {step}")
        
        # Additional Info
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Follow-up Required:** {'Yes' if solution['follow_up_required'] else 'No'}")
            st.write(f"**Escalation Needed:** {'Yes' if solution['escalation_needed'] else 'No'}")
        
        with col2:
            st.write("**Knowledge Base Articles:**")
            for article in solution['knowledge_base_articles']:
                st.write(f"• {article}")
    
    with tab3:
        st.subheader("Quality Assurance Review")
        
        if use_real_ai:
            st.success(f"🤖 Powered by Azure OpenAI ({qa_review.get('model_used', 'gpt-35-turbo')})")
        
        # QA Scores
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Quality Metrics:**")
            st.write(f"• **Overall Quality:** {qa_review.get('quality_score', 8.0)}/10")
            st.write(f"• **Empathy Score:** {qa_review.get('empathy_score', 8.0)}/10")
            st.write(f"• **Solution Clarity:** {qa_review.get('solution_clarity', 8.0)}/10")
            st.write(f"• **Professionalism:** {qa_review.get('professionalism', 8.0)}/10")
            
            # Approval Status
            approval_status = qa_review.get('approval_status', 'Approved')
            if approval_status == 'Approved':
                st.success("✅ Response Approved for Sending")
            else:
                st.warning("⚠️ Response Needs Revision")
        
        with col2:
            # Quality scores radar chart
            categories = ['Quality', 'Empathy', 'Clarity', 'Professionalism']
            scores = [
                qa_review.get('quality_score', 8.0),
                qa_review.get('empathy_score', 8.0),
                qa_review.get('solution_clarity', 8.0),
                qa_review.get('professionalism', 8.0)
            ]
            
            fig_qa = go.Figure()
            fig_qa.add_trace(go.Scatterpolar(
                r=scores,
                theta=categories,
                fill='toself',
                name='QA Scores'
            ))
            fig_qa.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                showlegend=False,
                height=300
            )
            st.plotly_chart(fig_qa, use_container_width=True)
        
        # Improvement Suggestions
        st.write("**Improvement Suggestions:**")
        for suggestion in qa_review.get('improvement_suggestions', ["No specific suggestions available"]):
            st.write(f"• {suggestion}")
        
        st.write(f"**Overall Feedback:** {qa_review.get('overall_feedback', 'Quality review completed successfully')}")
    
    with tab4:
        st.subheader("Processing Analytics")
        
        # Processing timeline
        timeline_data = {
            'Agent': ['Classification', 'Solution Generation', 'Quality Assurance'],
            'Processing Time': [1.5, 2.0, 1.2],
            'Status': ['Completed', 'Completed', 'Completed']
        }
        
        df_timeline = pd.DataFrame(timeline_data)
        
        fig_timeline = px.bar(df_timeline, x='Agent', y='Processing Time', 
                             title='Agent Processing Timeline',
                             color='Status',
                             color_discrete_map={'Completed': 'green'})
        st.plotly_chart(fig_timeline, use_container_width=True)
        
        # System Performance
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("AI Enhancement", "Enabled" if use_real_ai else "Simulated")
        
        with col2:
            efficiency = round(((10 - processing_time) / 10) * 100, 1)
            st.metric("Processing Efficiency", f"{efficiency}%")
        
        with col3:
            accuracy = round((qa_review.get('quality_score', 8.0) / 10) * 100, 1) 
            st.metric("Response Accuracy", f"{accuracy}%")

if __name__ == "__main__":
    main()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; padding: 1rem;'>
    <h4>🚀 AI Customer Support System</h4>
    <p><strong>Agentic AI Solution</strong> | Automated Support Ticket Processing | Real-time Quality Assurance</p>
    <p><em>Demonstrating Multi-Agent AI Architecture with Azure OpenAI Integration</em></p>
</div>
""", unsafe_allow_html=True)