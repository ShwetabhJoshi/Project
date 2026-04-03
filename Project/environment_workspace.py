"""
Environment Workspace Application
A Python/Streamlit implementation of the multi-environment document generation system
with Groq AI integration.
"""

import streamlit as st
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
import requests
from pathlib import Path
import markdown
import re

# Page config
st.set_page_config(
    page_title="Environment Workspace",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CONFIGURATION & CONSTANTS
# ============================================================================

# Groq API Configuration
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "mixtral-8x7b-32768"

# Data directory
DATA_DIR = Path("workspace_data")
DATA_DIR.mkdir(exist_ok=True)

# Document Templates
TEMPLATES = {
    "MOM": """# Meeting Minutes

**Date:** {date}
**Meeting Type:** {meeting_types}

## Goal
{goal}

## Agenda
{agenda}

## Next Steps
{next_steps}
""",
    
    "NOTES": """# Technical Notes

**Date:** {date}

## Design Considerations
{design}

## Constraints / Limitations
{constraints}

## Open Technical Questions
{questions}

## Follow-up Analysis Required
{followup}

## Tools / Environments Mentioned
{tools}
""",
    
    "RISKS": """# Risks & Blockers

**Date:** {date}

## Identified Risks
{risks}

## Dependencies
{dependencies}

## Escalation Points
{escalation}
"""
}

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def convert_to_markdown(text: str) -> str:
    """Convert plain text to Markdown format."""
    markdown_text = text
    
    # Convert bullet points
    markdown_text = re.sub(r'^[\-\*]\s+(.+)$', r'* \1', markdown_text, flags=re.MULTILINE)
    
    # Convert numbered lists
    markdown_text = re.sub(r'^(\d+)\.\s+(.+)$', r'\1. \2', markdown_text, flags=re.MULTILINE)
    
    # Detect headings (lines ending with colon or ALL CAPS)
    markdown_text = re.sub(r'^([A-Z][A-Za-z\s]+):$', r'## \1', markdown_text, flags=re.MULTILINE)
    markdown_text = re.sub(r'^([A-Z\s]{3,})$', r'## \1', markdown_text, flags=re.MULTILINE)
    
    return markdown_text


def convert_markdown_to_text(markdown_text: str) -> str:
    """Convert Markdown to readable plain text."""
    text = markdown_text
    
    # Remove markdown headers
    text = re.sub(r'^#{1,6}\s+(.+)$', r'\1', text, flags=re.MULTILINE)
    
    # Remove bold/italic
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'__(.+?)__', r'\1', text)
    text = re.sub(r'_(.+?)_', r'\1', text)
    
    # Convert markdown lists to plain
    text = re.sub(r'^\* ', '• ', text, flags=re.MULTILINE)
    
    # Remove links but keep text
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)
    
    return text


# ============================================================================
# DATA STORAGE LAYER
# ============================================================================

class StorageManager:
    """Manages persistent storage for environments and their data."""
    
    @staticmethod
    def get_environments() -> List[Dict[str, Any]]:
        """Get list of all environments."""
        env_file = DATA_DIR / "environments.json"
        if env_file.exists():
            with open(env_file, 'r') as f:
                return json.load(f)
        return []
    
    @staticmethod
    def save_environments(environments: List[Dict[str, Any]]) -> bool:
        """Save environments list."""
        try:
            env_file = DATA_DIR / "environments.json"
            with open(env_file, 'w') as f:
                json.dump(environments, f, indent=2)
            return True
        except Exception as e:
            st.error(f"Failed to save environments: {e}")
            return False
    
    @staticmethod
    def get_environment_data(env_id: str) -> Optional[Dict[str, Any]]:
        """Get data for a specific environment."""
        env_file = DATA_DIR / f"{env_id}.json"
        if env_file.exists():
            with open(env_file, 'r') as f:
                return json.load(f)
        return None
    
    @staticmethod
    def save_environment_data(env_id: str, data: Dict[str, Any]) -> bool:
        """Save data for a specific environment."""
        try:
            env_file = DATA_DIR / f"{env_id}.json"
            with open(env_file, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            st.error(f"Failed to save environment data: {e}")
            return False
    
    @staticmethod
    def delete_environment(env_id: str) -> bool:
        """Delete an environment's data."""
        try:
            env_file = DATA_DIR / f"{env_id}.json"
            if env_file.exists():
                env_file.unlink()
            return True
        except Exception as e:
            st.error(f"Failed to delete environment: {e}")
            return False


# ============================================================================
# GROQ API INTEGRATION
# ============================================================================

class GroqAPI:
    """Interface for Groq AI API."""
    
    @staticmethod
    def chat(messages: List[Dict[str, str]], system_prompt: str = "", api_key: str = "") -> str:
        """Send chat request to Groq API."""
        if not api_key:
            raise ValueError("Groq API key not configured")
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": GROQ_MODEL,
            "messages": messages if not system_prompt else [
                {"role": "system", "content": system_prompt},
                *messages
            ],
            "temperature": 0.7,
            "max_tokens": 4000
        }
        
        try:
            response = requests.post(GROQ_API_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except requests.exceptions.RequestException as e:
            raise Exception(f"Groq API error: {str(e)}")


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_session_state():
    """Initialize Streamlit session state."""
    if 'current_env' not in st.session_state:
        st.session_state.current_env = None
    
    if 'env_data' not in st.session_state:
        st.session_state.env_data = None
    
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []
    
    if 'api_key' not in st.session_state:
        st.session_state.api_key = os.getenv('GROQ_API_KEY', '')
    
    if 'view' not in st.session_state:
        st.session_state.view = 'environments'


# ============================================================================
# ENVIRONMENT MANAGEMENT
# ============================================================================

def create_environment(name: str):
    """Create a new environment."""
    environments = StorageManager.get_environments()
    
    new_env = {
        "id": f"env-{int(datetime.now().timestamp() * 1000)}",
        "name": name,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    environments.append(new_env)
    StorageManager.save_environments(environments)
    
    # Initialize environment data
    env_data = {
        "chat_messages": [],
        "uploaded_files": [],
        "documents": [],
        "sessions": [],
        "history": []
    }
    StorageManager.save_environment_data(new_env["id"], env_data)
    
    st.success(f"Environment '{name}' created successfully!")
    return new_env


def delete_environment(env_id: str):
    """Delete an environment."""
    environments = StorageManager.get_environments()
    environments = [e for e in environments if e["id"] != env_id]
    StorageManager.save_environments(environments)
    StorageManager.delete_environment(env_id)
    
    if st.session_state.current_env and st.session_state.current_env["id"] == env_id:
        st.session_state.current_env = None
        st.session_state.env_data = None
        st.session_state.view = 'environments'
    
    st.success("Environment deleted!")


def load_environment(env_id: str):
    """Load an environment."""
    environments = StorageManager.get_environments()
    env = next((e for e in environments if e["id"] == env_id), None)
    
    if env:
        st.session_state.current_env = env
        env_data = StorageManager.get_environment_data(env_id)
        
        if env_data:
            st.session_state.env_data = env_data
            st.session_state.chat_messages = env_data.get("chat_messages", [])
        else:
            # Initialize if doesn't exist
            env_data = {
                "chat_messages": [],
                "uploaded_files": [],
                "documents": [],
                "sessions": [],
                "history": []
            }
            StorageManager.save_environment_data(env_id, env_data)
            st.session_state.env_data = env_data
        
        st.session_state.view = 'workspace'


# ============================================================================
# DOCUMENT GENERATION
# ============================================================================

def generate_document(doc_type: str, user_message: str, api_key: str) -> str:
    """Generate a document using Groq AI."""
    
    # Build context from uploaded files
    uploaded_files = st.session_state.env_data.get("uploaded_files", [])
    file_context = "\n".join([f"File: {f['name']}" for f in uploaded_files])
    
    # Create system prompt with template
    template = TEMPLATES.get(doc_type, "")
    system_prompt = f"""You are a professional document generator.
Current date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Uploaded files:
{file_context}

Generate a {doc_type} document using this exact format:
{template}

Instructions:
- Use formal, professional language
- Include specific dates and deadlines
- Reference uploaded files when relevant
- Follow the template structure exactly
- Fill in all sections appropriately
"""
    
    # Prepare messages
    messages = [{"role": "user", "content": user_message}]
    
    # Get response from Groq
    response = GroqAPI.chat(messages, system_prompt, api_key)
    
    return response


def save_document(doc_type: str, content: str):
    """Save a generated document."""
    doc_id = f"doc-{int(datetime.now().timestamp() * 1000)}"
    
    document = {
        "id": doc_id,
        "type": doc_type,
        "title": f"{doc_type} - {datetime.now().strftime('%Y-%m-%d')}",
        "content": content,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "version": 1,
        "history": [{
            "version": 1,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }]
    }
    
    env_data = st.session_state.env_data
    env_data["documents"].append(document)
    StorageManager.save_environment_data(st.session_state.current_env["id"], env_data)
    
    return document


def update_document(doc_id: str, update_instructions: str, api_key: str):
    """Update an existing document via chat."""
    env_data = st.session_state.env_data
    doc = next((d for d in env_data["documents"] if d["id"] == doc_id), None)
    
    if not doc:
        return None
    
    system_prompt = f"""You are updating an existing document.

Current content:
{doc['content']}

User's update instructions: {update_instructions}

Provide the updated document maintaining the same format."""
    
    messages = [{"role": "user", "content": update_instructions}]
    updated_content = GroqAPI.chat(messages, system_prompt, api_key)
    
    # Create new version
    new_version = doc["version"] + 1
    doc["content"] = updated_content
    doc["updated_at"] = datetime.now().isoformat()
    doc["version"] = new_version
    doc["history"].append({
        "version": new_version,
        "content": updated_content,
        "timestamp": datetime.now().isoformat(),
        "update_instructions": update_instructions
    })
    
    StorageManager.save_environment_data(st.session_state.current_env["id"], env_data)
    
    return doc


# ============================================================================
# UI COMPONENTS
# ============================================================================

def render_environments_list():
    """Render the environments list view."""
    st.title("🗂️ Environment Workspaces")
    st.markdown("Manage your isolated workspaces for documents, chats, and AI-powered generation")
    
    # Settings in sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        api_key = st.text_input(
            "Groq API Key",
            value=st.session_state.api_key,
            type="password",
            help="Get your free API key at console.groq.com"
        )
        if api_key != st.session_state.api_key:
            st.session_state.api_key = api_key
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("Environment Workspace allows you to create isolated workspaces for managing documents, chat sessions, and AI-generated content.")
    
    # Create new environment
    st.markdown("### Create New Environment")
    col1, col2 = st.columns([3, 1])
    with col1:
        new_env_name = st.text_input("Environment Name", placeholder="e.g., Project Alpha")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ Create", use_container_width=True):
            if new_env_name:
                create_environment(new_env_name)
                st.rerun()
    
    # List existing environments
    st.markdown("### Your Environments")
    environments = StorageManager.get_environments()
    
    if not environments:
        st.info("No environments yet. Create your first one above!")
    else:
        cols = st.columns(3)
        for idx, env in enumerate(environments):
            with cols[idx % 3]:
                with st.container():
                    st.markdown(f"#### 📁 {env['name']}")
                    st.caption(f"Created: {datetime.fromisoformat(env['created_at']).strftime('%Y-%m-%d')}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Open", key=f"open-{env['id']}", use_container_width=True):
                            load_environment(env['id'])
                            st.rerun()
                    with col2:
                        if st.button("🗑️", key=f"delete-{env['id']}", use_container_width=True):
                            if st.session_state.get(f"confirm_delete_{env['id']}", False):
                                delete_environment(env['id'])
                                st.rerun()
                            else:
                                st.session_state[f"confirm_delete_{env['id']}"] = True
                                st.warning("Click again to confirm deletion")


def render_workspace():
    """Render the workspace view."""
    if not st.session_state.current_env:
        st.session_state.view = 'environments'
        st.rerun()
        return
    
    # Header
    col1, col2 = st.columns([6, 1])
    with col1:
        st.title(f"📁 {st.session_state.current_env['name']}")
    with col2:
        if st.button("← Back"):
            st.session_state.view = 'environments'
            st.rerun()
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["💬 Chat & Generate", "📄 Documents", "📎 Uploaded Files"])
    
    with tab1:
        render_chat_tab()
    
    with tab2:
        render_documents_tab()
    
    with tab3:
        render_files_tab()


def render_chat_tab():
    """Render the chat and generation tab."""
    env_data = st.session_state.env_data
    uploaded_files = env_data.get("uploaded_files", [])
    
    # Quick Actions
    st.markdown("### Quick Generate")
    col1, col2, col3 = st.columns(3)
    
    quick_actions = {
        "Meeting Minutes (MOM)": ("MOM", "Generate meeting minutes from the uploaded files"),
        "Technical Notes": ("NOTES", "Create technical notes from the uploaded documents"),
        "Risks & Blockers": ("RISKS", "Identify risks and blockers from the uploaded content")
    }
    
    for idx, (label, (doc_type, prompt)) in enumerate(quick_actions.items()):
        with [col1, col2, col3][idx]:
            if st.button(label, use_container_width=True, disabled=len(uploaded_files) == 0):
                if st.session_state.api_key:
                    with st.spinner(f"Generating {doc_type}..."):
                        try:
                            content = generate_document(doc_type, prompt, st.session_state.api_key)
                            save_document(doc_type, content)
                            
                            # Add to chat
                            st.session_state.chat_messages.append({
                                "role": "user",
                                "content": prompt,
                                "timestamp": datetime.now().isoformat()
                            })
                            st.session_state.chat_messages.append({
                                "role": "assistant",
                                "content": content,
                                "timestamp": datetime.now().isoformat()
                            })
                            
                            env_data["chat_messages"] = st.session_state.chat_messages
                            StorageManager.save_environment_data(st.session_state.current_env["id"], env_data)
                            
                            st.success(f"{doc_type} generated!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                else:
                    st.error("Please configure your Groq API key in the sidebar")
    
    if len(uploaded_files) == 0:
        st.info("Upload files in the 'Uploaded Files' tab to enable quick generation")
    
    st.markdown("---")
    
    # Chat Interface
    st.markdown("### Chat")
    
    # Display messages
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                st.caption(datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S"))
    
    # Chat input
    if prompt := st.chat_input("Ask a question or request document generation..."):
        if not st.session_state.api_key:
            st.error("Please configure your Groq API key in settings")
            return
        
        # Add user message
        st.session_state.chat_messages.append({
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now().isoformat()
        })
        
        # Detect document type
        doc_type = None
        if "mom" in prompt.lower() or "meeting minutes" in prompt.lower():
            doc_type = "MOM"
        elif "notes" in prompt.lower() or "technical notes" in prompt.lower():
            doc_type = "NOTES"
        elif "risks" in prompt.lower() or "blockers" in prompt.lower():
            doc_type = "RISKS"
        
        # Generate response
        with st.spinner("Thinking..."):
            try:
                if doc_type:
                    response = generate_document(doc_type, prompt, st.session_state.api_key)
                    save_document(doc_type, response)
                else:
                    # Regular chat
                    file_context = "\n".join([f"File: {f['name']}" for f in uploaded_files])
                    system_prompt = f"""You are a helpful assistant in a workspace environment.
Current date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Uploaded files:
{file_context}"""
                    
                    messages = [{"role": m["role"], "content": m["content"]} 
                               for m in st.session_state.chat_messages[-5:]]  # Last 5 messages for context
                    
                    response = GroqAPI.chat(messages, system_prompt, st.session_state.api_key)
                
                # Add assistant response
                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": response,
                    "timestamp": datetime.now().isoformat()
                })
                
                # Save to environment
                env_data["chat_messages"] = st.session_state.chat_messages
                StorageManager.save_environment_data(st.session_state.current_env["id"], env_data)
                
                st.rerun()
                
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.session_state.chat_messages.pop()  # Remove user message on error


def render_documents_tab():
    """Render the documents tab."""
    env_data = st.session_state.env_data
    documents = env_data.get("documents", [])
    
    st.markdown("### Generated Documents")
    
    if not documents:
        st.info("No documents generated yet. Use the chat to create MOMs, notes, or risk assessments.")
    else:
        for doc in reversed(documents):  # Show newest first
            with st.expander(f"{doc['type']} - {doc['title']}", expanded=False):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.caption(f"Created: {datetime.fromisoformat(doc['created_at']).strftime('%Y-%m-%d %H:%M:%S')}")
                    st.caption(f"Version: {doc['version']} | {len(doc['history'])} revision(s)")
                with col2:
                    # Download as Markdown
                    st.download_button(
                        "📥 .md",
                        data=doc['content'],
                        file_name=f"{doc['title'].replace(' ', '-')}.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
                with col3:
                    # Download as Text
                    text_content = convert_markdown_to_text(doc['content'])
                    st.download_button(
                        "📥 .txt",
                        data=text_content,
                        file_name=f"{doc['title'].replace(' ', '-')}.txt",
                        mime="text/plain",
                        use_container_width=True
                    )
                
                # Display content
                st.markdown("#### Content")
                st.markdown(doc['content'])
                
                # Version history
                if len(doc['history']) > 1:
                    st.markdown("#### Version History")
                    for version in reversed(doc['history']):
                        st.caption(f"**v{version['version']}** - {datetime.fromisoformat(version['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}")
                        if 'update_instructions' in version:
                            st.caption(f"  └─ {version['update_instructions']}")


def render_files_tab():
    """Render the uploaded files tab."""
    env_data = st.session_state.env_data
    uploaded_files = env_data.get("uploaded_files", [])
    
    st.markdown("### Upload Files")
    
    uploaded = st.file_uploader(
        "Upload documents to use as context",
        accept_multiple_files=True,
        type=['txt', 'md', 'pdf', 'docx', 'csv']
    )
    
    if uploaded:
        for file in uploaded:
            # Check if already uploaded
            if not any(f['name'] == file.name for f in uploaded_files):
                file_data = {
                    "id": f"file-{int(datetime.now().timestamp() * 1000)}",
                    "name": file.name,
                    "size": file.size,
                    "type": file.type,
                    "uploaded_at": datetime.now().isoformat()
                }
                uploaded_files.append(file_data)
        
        env_data["uploaded_files"] = uploaded_files
        StorageManager.save_environment_data(st.session_state.current_env["id"], env_data)
        st.success(f"{len(uploaded)} file(s) uploaded!")
        st.rerun()
    
    st.markdown("---")
    st.markdown("### Uploaded Files")
    
    if not uploaded_files:
        st.info("No files uploaded yet.")
    else:
        for file in uploaded_files:
            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(f"📄 **{file['name']}**")
                st.caption(f"{file['size'] / 1024:.1f} KB | Uploaded: {datetime.fromisoformat(file['uploaded_at']).strftime('%Y-%m-%d %H:%M:%S')}")
            with col2:
                if st.button("🗑️", key=f"delete-file-{file['id']}"):
                    uploaded_files = [f for f in uploaded_files if f['id'] != file['id']]
                    env_data["uploaded_files"] = uploaded_files
                    StorageManager.save_environment_data(st.session_state.current_env["id"], env_data)
                    st.rerun()


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application entry point."""
    init_session_state()
    
    # Custom CSS
    st.markdown("""
    <style>
    .stButton>button {
        border-radius: 8px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        padding-top: 10px;
        padding-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Route to appropriate view
    if st.session_state.view == 'environments':
        render_environments_list()
    else:
        render_workspace()


if __name__ == "__main__":
    main()
