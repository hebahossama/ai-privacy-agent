# app_agent.py
# Streamlit UI for AI Privacy Agent

import streamlit as st
import fitz
import os
import json
import tempfile
from dotenv import load_dotenv
load_dotenv()

from PIL import Image
import io
import time
import re

from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import PromptTemplate

# ============================================================================
# Import Handling - Compatible with LangChain 0.3.x and 1.x
# ============================================================================

try:
    from langchain.agents import AgentExecutor, create_react_agent as create_react_agent_v0
    AGENT_CREATOR = create_react_agent_v0
    LANGCHAIN_VERSION = "0.3.x"
    USE_LANGGRAPH = False
except ImportError:
    AGENT_CREATOR = None
    LANGCHAIN_VERSION = "unknown"
    USE_LANGGRAPH = False

if AGENT_CREATOR is None:
    try:
        from langgraph.prebuilt import create_react_agent as create_react_agent_v1
        AGENT_CREATOR = create_react_agent_v1
        LANGCHAIN_VERSION = "1.x (langgraph)"
        USE_LANGGRAPH = True
    except ImportError:
        pass

if AGENT_CREATOR is None:
    st.error("""
    ❌ Cannot import LangChain agent tools!
    
    Please install one of these:
    
    **Option 1 - LangChain 0.3.x:**
```
    pip install "langchain<1.0" "langchain-anthropic<1.0" "langchain-community<1.0"
```
    
    **Option 2 - LangChain 1.x with LangGraph:**
```
    pip install langchain langchain-anthropic langgraph
```
    """)
    st.stop()

# Import agent tools
try:
    from agent_tools import AGENT_TOOLS
except ImportError:
    st.error("❌ Cannot import agent_tools.py - make sure it exists!")
    st.stop()

# ============================================================================
# Configuration
# ============================================================================

MAX_FILE_SIZE_MB = 5
MAX_PAGES = 3

# Agent prompt template
AGENT_PROMPT = """You are a Privacy Protection Agent that uses tools to protect PDFs and evaluate PII detection.

AVAILABLE TOOLS:
{tools}

TOOL NAMES: {tool_names}

USAGE EXAMPLES:

Example 1 - Protect PDF:
Thought: I need to protect this PDF file
Action: protect_pdf
Action Input: /tmp/document.pdf
Observation: {{"status": "success", "path": "/tmp/document_redacted.pdf", ...}}

Example 2 - Ground Truth Evaluation:
Thought: I need to test detection accuracy
Action: evaluate_ground_truth
Action Input: 10
Observation: {{"status": "success", "metrics": {{...}}}}

Example 3 - AI File Analysis:
Thought: I need to analyze the detections in detail
Action: evaluate_file_ai
Action Input: pdf_path=/tmp/doc.pdf detections=[{{"type":"EMAIL","value":"test@email.com"}}]
Observation: {{"status": "success", "analysis": [...]}}

IMPORTANT RULES:
- For evaluate_ground_truth: Pass just a number like "10" or "50"
- For evaluate_file_ai: Pass "pdf_path=PATH detections=JSON_ARRAY"
- Always check the tool's output for success/error status

RESPONSE FORMAT:
Thought: [your reasoning]
Action: [tool name]
Action Input: [the input]
Observation: [tool output]
... (repeat as needed)
Thought: I now have the final answer
Final Answer: [your response]

Current Question: {input}

{agent_scratchpad}"""

# ============================================================================
# Agent Creation
# ============================================================================

def create_agent():
    """Create agent compatible with multiple LangChain versions"""
    
    llm = ChatAnthropic(
        model="claude-sonnet-4-20250514",
        temperature=0,
        max_tokens=12000,
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
    )
    
    if not USE_LANGGRAPH:
        # LangChain 0.3.x approach
        prompt = PromptTemplate(
            template=AGENT_PROMPT,
            input_variables=["input", "agent_scratchpad", "tools", "tool_names"]
        )
        
        from langchain.agents import AgentExecutor
        
        agent = AGENT_CREATOR(llm=llm, tools=AGENT_TOOLS, prompt=prompt)
        
        return AgentExecutor(
            agent=agent,
            tools=AGENT_TOOLS,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=6,
            max_execution_time=180,
            return_intermediate_steps=True
        )
    
    else:
        # LangGraph approach (LangChain 1.x)
        agent_executor = AGENT_CREATOR(
            llm,
            AGENT_TOOLS,
            state_modifier=AGENT_PROMPT
        )
        
        return agent_executor

# ============================================================================
# Utility Functions
# ============================================================================

def validate_pdf(path):
    """Validate PDF file"""
    with open(path, 'rb') as f:
        if not f.read(5).startswith(b'%PDF'):
            raise ValueError("Not a valid PDF")
    
    doc = fitz.open(path)
    if doc.is_encrypted:
        doc.close()
        raise ValueError("Password-protected PDF not supported")
    if len(doc) == 0:
        doc.close()
        raise ValueError("Empty PDF")
    pages = len(doc)
    doc.close()
    return pages

def pdf_to_images(path):
    """Convert PDF pages to images for preview"""
    doc = fitz.open(path)
    images = []
    for page in doc:
        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
        images.append(Image.open(io.BytesIO(pix.tobytes("png"))))
    doc.close()
    return images

def cleanup():
    """Clean up temporary files"""
    for key in ['pdf_path', 'redacted_path']:
        if key in st.session_state:
            path = st.session_state.get(key)
            if path and os.path.exists(path):
                try:
                    os.unlink(path)
                except:
                    pass

# ============================================================================
# Processing Functions
# ============================================================================

def process_pdf(pdf_path, progress_fn=None):
    """Process PDF through agent"""
    try:
        if progress_fn:
            progress_fn("🤖 Creating agent...", 10)
        
        agent = create_agent()
        
        if progress_fn:
            progress_fn("📄 Analyzing...", 30)
        
        result = agent.invoke({"input": f"Protect the PDF file at: {pdf_path}"})
        
        if progress_fn:
            progress_fn("✅ Done", 90)
        
        return result
    except Exception as e:
        st.error(f"❌ Agent error: {str(e)}")
        import traceback
        st.code(traceback.format_exc())
        raise

def extract_path(result):
    """Extract redacted PDF path from agent result"""
    output = result.get('output', '')
    steps = result.get('intermediate_steps', [])
    
    # Check output for path
    if '_redacted.pdf' in output:
        for pattern in [r'[A-Z]:\\[^"\'<>|\r\n]+_redacted\.pdf', r'/tmp/[^\s]+_redacted\.pdf']:
            match = re.search(pattern, output)
            if match and os.path.exists(match.group(0)):
                return match.group(0)
    
    # Check intermediate steps
    for step in reversed(steps):
        if len(step) >= 2:
            obs = step[1]
            if isinstance(obs, str):
                try:
                    data = json.loads(obs)
                    path = data.get('path')
                    if path and os.path.exists(path):
                        return path
                except:
                    pass
    return None

def extract_detections(result):
    """Extract detections list from agent result"""
    steps = result.get('intermediate_steps', [])
    for step in reversed(steps):
        if len(step) >= 2:
            obs = step[1]
            if isinstance(obs, str):
                try:
                    data = json.loads(obs)
                    dets = data.get('detections')
                    if dets:
                        return dets
                except:
                    pass
    return []

# ============================================================================
# Evaluation Functions
# ============================================================================

def run_ground_truth_eval(sample_size):
    """Run ground truth evaluation"""
    try:
        agent = create_agent()
        
        result = agent.invoke({
            "input": f"Evaluate the PII detection system using {sample_size} test samples."
        })
        
        # Extract results
        steps = result.get('intermediate_steps', [])
        for step in reversed(steps):
            if len(step) >= 2:
                obs = step[1]
                if isinstance(obs, str):
                    try:
                        data = json.loads(obs)
                        if 'metrics' in data and 'status' in data:
                            return data
                    except:
                        pass
        
        # Fallback
        output = result.get('output', '')
        try:
            if '{' in output:
                json_match = re.search(r'\{.*\}', output, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group(0))
        except:
            pass
        
        return {"error": "Could not parse evaluation results"}
        
    except Exception as e:
        return {"error": str(e)}

def run_ai_eval(pdf_path, detections):
    """Run AI evaluation of detections"""
    try:
        agent = create_agent()
        
        dets_json = json.dumps(detections)
        
        result = agent.invoke({
            "input": f"Perform deep AI analysis of PII detections for {pdf_path} with detections: {dets_json}"
        })
        
        # Extract results
        steps = result.get('intermediate_steps', [])
        for step in reversed(steps):
            if len(step) >= 2:
                obs = step[1]
                if isinstance(obs, str):
                    try:
                        data = json.loads(obs)
                        if 'analysis' in data and 'status' in data:
                            return data
                    except:
                        pass
        
        return {"error": "Could not parse analysis results"}
        
    except Exception as e:
        return {"error": str(e)}

# ============================================================================
# UI - Main Application
# ============================================================================

st.set_page_config(page_title="AI Privacy Agent", page_icon="🤖", layout="wide")
st.title("🤖 AI Privacy Agent")
st.caption(f"Context-aware PII protection • LangChain {LANGCHAIN_VERSION}")

# Sidebar
with st.sidebar:
    st.header("💡 How to Use")
    st.markdown("""
    **Simple 3-Step Process:**
    1. 📤 Upload a PDF file
    2. ⏳ Wait for analysis
    3. 📥 Download protected file
    """)
    
    st.divider()
    
    st.markdown("""
    **PII Types Detected:**
    - Names (First, Last, Full)
    - Birthdates
    - Emails
    - Phone numbers
    - Dates
    """)

# Initialize session state
if 'stage' not in st.session_state:
    st.session_state.stage = 'upload'

# ============================================================================
# Stage 1: Upload
# ============================================================================

if st.session_state.stage == 'upload':
    st.subheader("📤 Upload Document")
    st.info(f"Max {MAX_FILE_SIZE_MB} MB • {MAX_PAGES} pages")
    
    uploaded = st.file_uploader("Choose PDF", type=['pdf'], label_visibility="collapsed")
    
    if uploaded:
        size_mb = uploaded.size / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            st.error(f"❌ File too large: {size_mb:.1f} MB")
            st.stop()
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            tmp.write(uploaded.read())
            tmp_path = tmp.name
        
        # Validate
        try:
            pages = validate_pdf(tmp_path)
        except ValueError as e:
            st.error(f"❌ {str(e)}")
            os.unlink(tmp_path)
            st.stop()
        
        if pages > MAX_PAGES:
            st.error(f"❌ Too many pages: {pages}")
            os.unlink(tmp_path)
            st.stop()
        
        # Store in session
        st.session_state.pdf_path = tmp_path
        st.session_state.pdf_name = uploaded.name
        st.session_state.page_count = pages
        
        st.success(f"✅ {uploaded.name} ({pages} pages)")
        st.session_state.stage = 'choice'
        st.rerun()

# ============================================================================
# Stage 2: Choice
# ============================================================================

elif st.session_state.stage == 'choice':
    st.subheader(f"📄 {st.session_state.pdf_name}")
    st.caption(f"{st.session_state.page_count} pages")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("👁️ Preview", use_container_width=True):
            st.session_state.stage = 'preview'
            st.rerun()
    
    with col2:
        if st.button("🤖 Protect", type="primary", use_container_width=True):
            st.session_state.stage = 'processing'
            st.rerun()

# ============================================================================
# Stage 3: Preview
# ============================================================================

elif st.session_state.stage == 'preview':
    st.subheader("👁️ Preview")
    
    for i, img in enumerate(pdf_to_images(st.session_state.pdf_path), 1):
        st.image(img, caption=f"Page {i}", use_container_width=True)
    
    if st.button("← Back"):
        st.session_state.stage = 'choice'
        st.rerun()

# ============================================================================
# Stage 4: Processing
# ============================================================================

elif st.session_state.stage == 'processing':
    st.subheader("🤖 Processing")
    
    progress = st.progress(0)
    status = st.empty()
    
    def update(msg, prog):
        status.text(msg)
        progress.progress(prog)
    
    try:
        result = process_pdf(st.session_state.pdf_path, update)
        
        # Check for no PII
        output = result.get('output', '').lower()
        if 'no pii' in output or 'no sensitive' in output:
            progress.progress(100)
            st.success("✅ No PII found!")
            if st.button("← Back"):
                st.session_state.stage = 'choice'
                st.rerun()
            st.stop()
        
        # Extract results
        redacted = extract_path(result)
        detections = extract_detections(result)
        
        if redacted and os.path.exists(redacted):
            st.session_state.redacted_path = redacted
            st.session_state.detections = detections
            
            progress.progress(100)
            status.text("✅ Complete!")
            time.sleep(0.5)
            
            st.session_state.stage = 'result'
            st.rerun()
        else:
            st.error("❌ Could not find redacted PDF")
            if st.button("← Retry"):
                st.session_state.stage = 'choice'
                st.rerun()
    
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        if st.button("← Back"):
            st.session_state.stage = 'choice'
            st.rerun()

# ============================================================================
# Stage 5: Result
# ============================================================================

elif st.session_state.stage == 'result':
    st.success("✅ Document Protected!")
    
    # Show detections
    dets = st.session_state.get('detections', [])
    if dets:
        with st.expander(f"🔍 {len(dets)} PII Items Detected", expanded=True):
            for d in dets[:10]:
                conf = d.get('confidence', 0)
                st.write(f"**{d.get('type')}**: {d.get('value')} ({conf:.2f})")
                if d.get('explanation'):
                    st.caption(f"  {d.get('explanation')}")
    
    st.divider()
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("👁️ Preview", use_container_width=True):
            st.session_state.show_preview = not st.session_state.get('show_preview', False)
            st.rerun()
    
    with col2:
        with open(st.session_state.redacted_path, 'rb') as f:
            st.download_button(
                "📥 Download",
                f.read(),
                file_name=f"protected_{st.session_state.pdf_name}",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )
    
    with col3:
        if st.button("📊 Evaluate", use_container_width=True):
            st.session_state.stage = 'evaluate'
            st.rerun()
    
    # Show preview if toggled
    if st.session_state.get('show_preview'):
        st.divider()
        for i, img in enumerate(pdf_to_images(st.session_state.redacted_path), 1):
            st.image(img, caption=f"Page {i}", use_container_width=True)
    
    st.divider()
    if st.button("🔄 New Document", use_container_width=True):
        cleanup()
        st.session_state.clear()
        st.rerun()

# ============================================================================
# Stage 6: Evaluate
# ============================================================================

elif st.session_state.stage == 'evaluate':
    st.subheader("📊 Evaluation")
    
    tab1, tab2 = st.tabs(["🧪 Ground Truth", "🤖 AI Analysis"])
    
    # Tab 1: Ground Truth Testing
    with tab1:
        st.write("**Test against known PII datasets**")
        st.info("💡 Try 10 samples for quick tests, 50+ for comprehensive evaluation")
        sample_size = st.slider("Test samples", 1, 100, 10)
        
        if st.button("▶️ Run Ground Truth", type="primary", key="btn_ground"):
            with st.spinner("Testing accuracy..."):
                results = run_ground_truth_eval(sample_size)
            
            if results and 'error' not in results:
                st.success("✅ Evaluation complete!")
                
                # Metrics
                metrics = results.get('metrics', {})
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.metric("Accuracy", f"{metrics.get('accuracy', 0):.1%}")
                with c2:
                    st.metric("Precision", f"{metrics.get('precision', 0):.1%}")
                with c3:
                    st.metric("Recall", f"{metrics.get('recall', 0):.1%}")
                with c4:
                    st.metric("F1 Score", f"{metrics.get('f1_score', 0):.1%}")
                
                st.divider()
                
                # Totals
                totals = results.get('totals', {})
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.write(f"✅ True Positives: {totals.get('true_positives', 0)}")
                with c2:
                    st.write(f"❌ False Positives: {totals.get('false_positives', 0)}")
                with c3:
                    st.write(f"⚠️ False Negatives: {totals.get('false_negatives', 0)}")
                
                st.divider()
                
                # Detailed results
                with st.expander("📋 Detailed Results", expanded=False):
                    for res in results.get('per_sample_results', []):
                        st.write(f"**Sample {res['sample']}:**")
                        st.caption(res['text_preview'])
                        for detail in res.get('details', []):
                            st.write(f"  {detail}")
                        st.divider()
            else:
                st.error(f"❌ Evaluation failed: {results.get('error', 'Unknown error')}")
    
    # Tab 2: AI Analysis
    with tab2:
        st.write("**Deep AI analysis of detected PII items**")
        
        dets = st.session_state.get('detections', [])
        if not dets:
            st.warning("⚠️ No detections to analyze")
        else:
            st.info(f"Will analyze {len(dets)} detections from your file")
            
            if st.button("▶️ Run AI Analysis", type="primary", key="btn_ai"):
                with st.spinner("Analyzing detections..."):
                    results = run_ai_eval(st.session_state.pdf_path, dets)
                
                if results and 'error' not in results:
                    st.success("✅ Analysis complete!")
                    
                    # Summary
                    summary = results.get('summary', {})
                    c1, c2 = st.columns(2)
                    with c1:
                        st.metric("Avg Confidence", f"{summary.get('average_confidence', 0):.2f}")
                    with c2:
                        st.metric("Total Analyzed", results.get('total_detections', 0))
                    
                    st.divider()
                    
                    # Type distribution
                    st.write("**Type Distribution:**")
                    type_dist = summary.get('type_distribution', {})
                    for pii_type, count in type_dist.items():
                        st.write(f"- {pii_type}: {count}")
                    
                    st.divider()
                    
                    # Detailed analysis
                    st.write("**Detailed Analysis:**")
                    for analysis in results.get('analysis', []):
                        with st.expander(f"{analysis.get('type')} - {analysis.get('value')}", expanded=False):
                            st.write(f"**Confidence:** {analysis.get('confidence', 0):.2f}")
                            st.write(f"**Explanation:** {analysis.get('explanation', 'N/A')}")
                            st.write(f"**Context:** {analysis.get('context', 'N/A')}")
                else:
                    st.error(f"❌ Analysis failed: {results.get('error', 'Unknown error')}")
    
    st.divider()
    if st.button("← Back to Results"):
        st.session_state.stage = 'result'
        st.rerun()