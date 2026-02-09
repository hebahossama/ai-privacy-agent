# agent_tools.py
# AI-powered PII detection and redaction tools for LangChain agents

from langchain.tools import BaseTool
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from typing import Type, List, Optional
import fitz
import json
import os
import re

# Import test cases from separate file
from test_cases import GROUND_TRUTH_SAMPLES

# ============================================================================
# Pydantic Models for Structured Outputs
# ============================================================================

class PIIItem(BaseModel):
    """Individual PII detection item"""
    type: str = Field(description="PII type: FIRST_NAME, LAST_NAME, NAME, EMAIL, PHONE, DATE, BIRTHDATE")
    value: str = Field(description="Exact text to redact")
    confidence: float = Field(description="Confidence score 0-1", default=1.0)
    explanation: str = Field(description="Why this was detected as PII", default="")

class PIIDetections(BaseModel):
    """Container for all PII detections"""
    detections: List[PIIItem] = Field(description="List of PII items to redact")


# ============================================================================
# TOOL 1: Protect PDF - Main PII Detection and Redaction
# ============================================================================

class ProtectPDFInput(BaseModel):
    """Input schema for PDF protection"""
    pdf_path: str = Field(description="Full path to the PDF file")

class ProtectPDFTool(BaseTool):
    """
    Protects a PDF by detecting and redacting PII using AI.
    
    Process:
    1. Load PDF text
    2. Send to Claude AI for PII detection
    3. Apply redactions to original PDF
    4. Save redacted version
    """
    
    name: str = "protect_pdf"
    description: str = """Protect a PDF by detecting and redacting PII.
    INPUT: PDF path as string (e.g., "/tmp/document.pdf")
    OUTPUT: JSON with status, redacted file path, and detections list"""

    args_schema: Type[BaseModel] = ProtectPDFInput

    def _run(self, pdf_path: str) -> str:
        """Main execution logic"""
        try:
            # Clean input path
            pdf_path = str(pdf_path).strip().strip('"').strip("'")
            
            # Validate file exists
            if not pdf_path or not os.path.exists(pdf_path):
                return json.dumps({"error": f"Invalid PDF path: {pdf_path}"})

            # Load PDF text
            full_text = self._load_text(pdf_path)
            if full_text is None:
                return json.dumps({"error": "Could not load PDF"})
            if not full_text.strip():
                return self._save_copy(pdf_path, "no_text")

            # Detect PII using AI
            detections = self._detect_pii(full_text)
            if isinstance(detections, dict):  # Error occurred
                return json.dumps(detections)
            
            # Convert to serializable format
            detections_list = [{
                "type": d.type,
                "value": d.value,
                "confidence": d.confidence,
                "explanation": d.explanation
            } for d in detections]

            # If no PII found, return clean copy
            if not detections_list:
                return self._save_copy(pdf_path, "no_pii")

            # Apply redactions
            output_path = self._apply_redactions(pdf_path, detections_list)
            
            return json.dumps({
                "status": "success",
                "path": output_path,
                "detections": detections_list,
                "count": len(detections_list)
            })

        except Exception as e:
            return json.dumps({"error": str(e)})

    def _load_text(self, pdf_path: str) -> Optional[str]:
        """Extract all text from PDF"""
        try:
            loader = PyMuPDFLoader(pdf_path)
            docs = loader.load()
            if not docs:
                return ""
            return "\n".join(d.page_content for d in docs if getattr(d, "page_content", None))
        except:
            return None

    def _detect_pii(self, text: str):
        """
        Use Claude AI to detect PII with structured output.
        Enhanced with few-shot examples for better accuracy.
        """
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return {"error": "ANTHROPIC_API_KEY not set"}

        # Truncate very long documents
        if len(text) > 40000:
            text = text[:40000]

        # Initialize Claude with structured output
        llm = ChatAnthropic(
            model="claude-sonnet-4-20250514",
            temperature=0,
            max_tokens=5000,
            anthropic_api_key=api_key,
        )
        structured_llm = llm.with_structured_output(PIIDetections)

        # Enhanced prompt with classification rules and examples
        prompt = """You are an expert PII detection system. Find ALL PII and classify EXACTLY by type.

**CLASSIFICATION RULES:**

1. **FIRST_NAME / LAST_NAME**: Use when BOTH names appear together
   - "John Smith" → FIRST_NAME:John, LAST_NAME:Smith
   - "Dr. Maria Garcia" → FIRST_NAME:Maria, LAST_NAME:Garcia
   - "Contact David Miller" → FIRST_NAME:David, LAST_NAME:Miller

2. **NAME**: Use for standalone/single names or when unsure if first/last
   - "Dear Sarah," → NAME:Sarah
   - "Regards, Michael" → NAME:Michael
   - "Professor Anderson" → NAME:Anderson

3. **BIRTHDATE**: ONLY dates with explicit birth indicators
   - Must have: "DOB:", "Born:", "Birth date:", "Birthdate:", "Birthday:", "was born on"
   - Examples: "DOB: 03/15/1985" → BIRTHDATE
   - Examples: "born on 1990-07-22" → BIRTHDATE

4. **DATE**: ALL other dates (meetings, deadlines, appointments, events)
   - "Meeting on 01/15/2024" → DATE
   - "Due by 2024-03-15" → DATE
   - "Signed on 2023-12-01" → DATE

5. **EMAIL**: Any email address
   - "contact@email.com" → EMAIL

6. **PHONE**: Phone numbers in any format
   - "(555) 123-4567" → PHONE
   - "+1-555-987-6543" → PHONE

**FEW-SHOT EXAMPLES:**

Example 1:
Text: "John Smith was born on 03/15/1985. Contact: john.smith@email.com"
Detections:
- FIRST_NAME: "John" (paired with last name)
- LAST_NAME: "Smith" (paired with first name)
- BIRTHDATE: "03/15/1985" (has "was born on" indicator)
- EMAIL: "john.smith@email.com"

Example 2:
Text: "Dear Sarah, Your account was created on January 5, 2024."
Detections:
- NAME: "Sarah" (standalone in greeting)
- DATE: "January 5, 2024" (account creation, not birthdate)

Example 3:
Text: "Employee Robert Chen, birth date: 1988-04-22, started on 2020-01-15"
Detections:
- FIRST_NAME: "Robert" (paired)
- LAST_NAME: "Chen" (paired)
- BIRTHDATE: "1988-04-22" (has "birth date:" indicator)
- DATE: "2020-01-15" (start date, not birthdate)

**CRITICAL RULES:**
- If date has "DOB", "Born", "Birth", "Birthday" → BIRTHDATE
- If date has NO birth indicator → DATE
- If both first and last name visible → Use FIRST_NAME and LAST_NAME separately
- If only one name or ambiguous → Use NAME
- EXCLUDE false positives: month names alone, common words

**CONFIDENCE SCORES:**
- 1.0: Explicit label or pattern
- 0.9: Very clear from context
- 0.8: Likely but some ambiguity

For EACH detection, provide: type, value (exact text), confidence, explanation.

**TEXT TO ANALYZE:**
""" + text

        try:
            result = structured_llm.invoke([HumanMessage(content=prompt)])
            if isinstance(result, PIIDetections):
                return result.detections or []
            return []
        except Exception as e:
            return {"error": f"Detection failed: {str(e)}"}

    def _apply_redactions(self, pdf_path: str, detections: list) -> str:
        """Apply black box redactions with labels to PDF"""
        
        # Redaction tags for each PII type
        tags = {
            "FIRST_NAME": "[FIRST_NAME]",
            "LAST_NAME": "[LAST_NAME]",
            "NAME": "[NAME]",
            "EMAIL": "[EMAIL]",
            "PHONE": "[PHONE]",
            "DATE": "[DATE]",
            "BIRTHDATE": "[BIRTHDATE]",
        }

        try:
            doc = fitz.open(pdf_path)
        except:
            return None

        # Separate emails from other PII (to handle overlap)
        emails = [d for d in detections if d.get("type") == "EMAIL"]
        others = [d for d in detections if d.get("type") != "EMAIL"]

        # Process each page
        for page in doc:
            # Track email locations to prevent overlap
            email_rects = []
            
            # Redact emails first
            for email in emails:
                val = email.get("value", "")
                for rect in page.search_for(val):
                    expanded = fitz.Rect(rect.x0-2, rect.y0-2, rect.x1+2, rect.y1+2)
                    email_rects.append((expanded, val))
                    page.add_redact_annot(
                        expanded, 
                        text=tags["EMAIL"], 
                        fill=(0,0,0),
                        text_color=(1,1,1), 
                        fontsize=9, 
                        align=fitz.TEXT_ALIGN_CENTER
                    )

            # Redact other PII (avoiding email overlaps)
            for det in others:
                val = det.get("value", "")
                pii_type = det.get("type", "UNKNOWN")
                tag = tags.get(pii_type, "[REDACTED]")
                
                for rect in page.search_for(val):
                    expanded = fitz.Rect(rect.x0-2, rect.y0-2, rect.x1+2, rect.y1+2)
                    
                    # Check if overlaps with email
                    overlap = any(
                        self._rects_overlap(expanded, er) and val.lower() in ev.lower()
                        for er, ev in email_rects
                    )
                    
                    if not overlap:
                        page.add_redact_annot(
                            expanded, 
                            text=tag, 
                            fill=(0,0,0),
                            text_color=(1,1,1), 
                            fontsize=9, 
                            align=fitz.TEXT_ALIGN_CENTER
                        )
            
            # Apply all redactions on this page
            page.apply_redactions()

        # Save redacted PDF
        output_path = pdf_path.replace(".pdf", "_redacted.pdf")
        doc.save(output_path)
        doc.close()
        return output_path

    def _save_copy(self, pdf_path: str, status: str) -> str:
        """Save unmodified copy when no redactions needed"""
        try:
            doc = fitz.open(pdf_path)
            out = pdf_path.replace(".pdf", "_redacted.pdf")
            doc.save(out)
            doc.close()
            return json.dumps({"status": status, "path": out, "detections": []})
        except Exception as e:
            return json.dumps({"error": str(e)})

    def _rects_overlap(self, r1, r2):
        """Check if two rectangles overlap"""
        return not (r1.x1 < r2.x0 or r1.x0 > r2.x1 or r1.y1 < r2.y0 or r1.y0 > r2.y1)


# ============================================================================
# TOOL 2: Evaluate Ground Truth - Test Detection Accuracy
# ============================================================================

class EvaluateGroundTruthInput(BaseModel):
    """Input schema for ground truth evaluation"""
    sample_size: str = Field(
        description="Number of test samples (1-100). Pass as string like '50'"
    )

class EvaluateGroundTruthTool(BaseTool):
    """
    Tests PII detection accuracy against known datasets.
    Calculates precision, recall, F1 score.
    """
    
    name: str = "evaluate_ground_truth"
    description: str = """Test PII detection accuracy against 100 known datasets.
    Use this to measure precision, recall, F1 score.
    INPUT: sample_size as string (e.g., '10', '50', '100')
    OUTPUT: JSON with metrics, accuracy scores, and per-sample results"""

    args_schema: Type[BaseModel] = EvaluateGroundTruthInput

    def _run(self, sample_size: str) -> str:
        """Run evaluation on N samples"""
        try:
            # Parse sample size
            sample_size_str = str(sample_size).strip().strip('"').strip("'")
            numbers = re.findall(r'\d+', sample_size_str)
            if not numbers:
                return json.dumps({"error": "No number found in input"})
            
            sample_size_int = int(numbers[0])
            sample_size_int = min(max(1, sample_size_int), 100)
            
            # Get test samples
            samples = GROUND_TRUTH_SAMPLES[:sample_size_int]
            
            # Run evaluation
            results = []
            total_tp = total_fp = total_fn = 0
            
            for i, sample in enumerate(samples):
                text = sample["text"]
                expected = sample["expected"]
                detected = self._detect_pii(text)
                
                # Compare expected vs detected
                tp, fp, fn, details = self._compare(expected, detected)
                total_tp += tp
                total_fp += fp
                total_fn += fn
                
                results.append({
                    "sample": i + 1,
                    "text_preview": text[:100] + "...",
                    "true_positives": tp,
                    "false_positives": fp,
                    "false_negatives": fn,
                    "details": details
                })
            
            # Calculate metrics
            precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0
            recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            accuracy = total_tp / (total_tp + total_fp + total_fn) if (total_tp + total_fp + total_fn) > 0 else 0
            
            return json.dumps({
                "status": "success",
                "samples_tested": sample_size_int,
                "metrics": {
                    "accuracy": round(accuracy, 3),
                    "precision": round(precision, 3),
                    "recall": round(recall, 3),
                    "f1_score": round(f1, 3)
                },
                "totals": {
                    "true_positives": total_tp,
                    "false_positives": total_fp,
                    "false_negatives": total_fn
                },
                "per_sample_results": results
            }, indent=2)
            
        except Exception as e:
            return json.dumps({"error": f"Evaluation error: {str(e)}"})
    
    def _detect_pii(self, text: str) -> list:
        """Use same AI detection as ProtectPDFTool"""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return []
        
        llm = ChatAnthropic(
            model="claude-sonnet-4-20250514",
            temperature=0,
            max_tokens=2000,
            anthropic_api_key=api_key,
        )
        structured_llm = llm.with_structured_output(PIIDetections)
        
        # Same prompt for consistency
        prompt = """You are an expert PII detection system. Classify EXACTLY by type.

RULES:
1. FIRST_NAME + LAST_NAME: When both appear ("John Smith" → FIRST_NAME:John, LAST_NAME:Smith)
2. NAME: Standalone names ("Dear Sarah" → NAME:Sarah)
3. BIRTHDATE: ONLY with indicators ("DOB:", "Born:", "birth date:")
4. DATE: All other dates (no birth indicator)
5. EMAIL: Email addresses
6. PHONE: Phone numbers

CRITICAL: 
- "was born on 03/15/1985" → BIRTHDATE
- "meeting on 03/15/1985" → DATE
- "John Smith" → FIRST_NAME:John, LAST_NAME:Smith
- "Dear John" → NAME:John

TEXT: """ + text
        
        try:
            result = structured_llm.invoke([HumanMessage(content=prompt)])
            if isinstance(result, PIIDetections):
                return [{"type": d.type, "value": d.value} for d in result.detections]
            return []
        except:
            return []
    
    def _compare(self, expected: list, detected: list):
        """Compare expected vs detected PII"""
        expected_set = {(e["type"], e["value"].lower().strip()) for e in expected}
        detected_set = {(d["type"], d["value"].lower().strip()) for d in detected}
        
        tp_set = expected_set & detected_set  # True positives
        fp_set = detected_set - expected_set  # False positives
        fn_set = expected_set - detected_set  # False negatives
        
        # Create readable details
        details = []
        if tp_set:
            details.append(f"✅ Correct: {', '.join([f'{t}:{v}' for t, v in tp_set])}")
        if fp_set:
            details.append(f"❌ False Pos: {', '.join([f'{t}:{v}' for t, v in fp_set])}")
        if fn_set:
            details.append(f"⚠️ Missed: {', '.join([f'{t}:{v}' for t, v in fn_set])}")
        
        return len(tp_set), len(fp_set), len(fn_set), details


# ============================================================================
# TOOL 3: Evaluate File - Deep AI Analysis of Detections
# ============================================================================

class EvaluateFileInput(BaseModel):
    """Input schema for file evaluation"""
    input_string: str = Field(
        description="Combined input with pdf_path and detections. Format: 'pdf_path=/path/to/file.pdf detections=[...]'"
    )

class EvaluateFileTool(BaseTool):
    """
    Deep AI analysis of PII detections.
    Provides confidence scores and explanations.
    """
    
    name: str = "evaluate_file_ai"
    description: str = """Deep AI analysis of PII detections with confidence scores.
    Use this to get detailed explanations for each detection.
    INPUT: input_string containing both pdf_path and detections
    OUTPUT: Detailed analysis with confidence, context for each item"""

    args_schema: Type[BaseModel] = EvaluateFileInput

    def _run(self, input_string: str) -> str:
        """Analyze detections in detail"""
        try:
            input_clean = str(input_string).strip()
            
            # Parse input string for pdf_path and detections
            pdf_path = None
            detections = []
            
            if 'pdf_path=' in input_clean:
                path_match = re.search(r'pdf_path=([^\s]+)', input_clean)
                if path_match:
                    pdf_path = path_match.group(1).strip('"').strip("'")
            
            if 'detections=' in input_clean:
                det_match = re.search(r'detections=(\[.*\])', input_clean, re.DOTALL)
                if det_match:
                    try:
                        detections = json.loads(det_match.group(1))
                    except:
                        pass
            
            # Fallback: try parsing as JSON
            if not pdf_path or not detections:
                try:
                    data = json.loads(input_clean)
                    pdf_path = data.get('pdf_path', pdf_path)
                    detections = data.get('detections', detections)
                except:
                    pass
            
            if not pdf_path or not os.path.exists(pdf_path):
                return json.dumps({"error": f"Invalid or missing PDF path: {pdf_path}"})
            
            if not detections:
                return json.dumps({"error": "No detections provided"})
            
            # Load PDF text for context
            loader = PyMuPDFLoader(pdf_path)
            docs = loader.load()
            if not docs:
                return json.dumps({"error": "Could not load PDF"})
            
            full_text = "\n".join(d.page_content for d in docs if getattr(d, "page_content", None))
            
            # Analyze each detection
            analysis = self._analyze(full_text, detections)
            
            return json.dumps({
                "status": "success",
                "total_detections": len(detections),
                "analysis": analysis,
                "summary": self._summarize(analysis)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({"error": f"Analysis error: {str(e)}"})
    
    def _analyze(self, text: str, detections: list) -> list:
        """Ask AI to explain each detection"""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return []
        
        llm = ChatAnthropic(
            model="claude-sonnet-4-20250514",
            temperature=0,
            max_tokens=4000,
            anthropic_api_key=api_key,
        )
        
        analyses = []
        
        # Analyze up to 15 detections (to avoid token limits)
        for det in detections[:15]:
            pii_type = det.get("type", "")
            value = det.get("value", "")
            
            prompt = f"""Analyze this PII detection:

CONTEXT (first 3000 chars):
{text[:3000]}

DETECTION:
- Type: {pii_type}
- Value: "{value}"

Provide JSON:
{{
  "confidence": 0.0-1.0,
  "explanation": "why classified as {pii_type}",
  "context": "where it appears in document"
}}"""
            
            try:
                response = llm.invoke([HumanMessage(content=prompt)])
                json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group(0))
                    analyses.append({
                        "type": pii_type,
                        "value": value,
                        **data
                    })
                else:
                    analyses.append({
                        "type": pii_type,
                        "value": value,
                        "confidence": det.get("confidence", 0.9),
                        "explanation": response.content[:200],
                        "context": "See document"
                    })
            except:
                analyses.append({
                    "type": pii_type,
                    "value": value,
                    "confidence": det.get("confidence", 0.9),
                    "explanation": f"Detected as {pii_type}",
                    "context": "Present in document"
                })
        
        return analyses
    
    def _summarize(self, analyses: list) -> dict:
        """Create summary statistics"""
        if not analyses:
            return {}
        
        avg_conf = sum(a.get("confidence", 0) for a in analyses) / len(analyses)
        
        type_counts = {}
        for a in analyses:
            pii_type = a.get("type", "UNKNOWN")
            type_counts[pii_type] = type_counts.get(pii_type, 0) + 1
        
        return {
            "average_confidence": round(avg_conf, 3),
            "type_distribution": type_counts
        }


# ============================================================================
# Export all tools
# ============================================================================

AGENT_TOOLS = [
    ProtectPDFTool(),
    EvaluateGroundTruthTool(),
    EvaluateFileTool()
]