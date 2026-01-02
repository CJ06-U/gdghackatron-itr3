import os
from pathlib import Path
from typing import Dict, List
import PyPDF2
try:
    from pdf2image import convert_from_path
    from PIL import Image
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False
    print("Warning: pdf2image/PIL not available. OCR features will be limited.")
import torch
from transformers import (
    TrOCRProcessor, 
    VisionEncoderDecoderModel,
    AutoTokenizer,
    AutoModelForCausalLM,
    pipeline
)
import numpy as np
from sqlalchemy.orm import Session
from models import ExamPaper, TopicAnalysis

# Initialize models (lazy loading)
_ocr_processor = None
_ocr_model = None
_llm_tokenizer = None
_llm_model = None
_llm_pipeline = None

def get_ocr_model():
    global _ocr_processor, _ocr_model
    if _ocr_processor is None or _ocr_model is None:
        print("Loading OCR model...")
        _ocr_processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-handwritten")
        _ocr_model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-handwritten")
        if torch.cuda.is_available():
            _ocr_model = _ocr_model.to("cuda")
    return _ocr_processor, _ocr_model

def get_llm_pipeline():
    global _llm_pipeline
    if _llm_pipeline is None:
        print("Loading LLM model...")
        _llm_pipeline = pipeline(
            "text-generation",
            model="mistralai/Mistral-7B-Instruct-v0.2",
            tokenizer="mistralai/Mistral-7B-Instruct-v0.2",
            device=0 if torch.cuda.is_available() else -1,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            max_length=512,
            do_sample=True,
            temperature=0.7
        )
    return _llm_pipeline

async def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF using OCR"""
    try:
        # Try text extraction first
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            # If we got substantial text, return it
            if len(text.strip()) > 100:
                return text
    except Exception as e:
        print(f"Text extraction failed: {e}")
    
    # Fall back to OCR
    if not PDF2IMAGE_AVAILABLE:
        print("OCR not available - pdf2image/PIL not installed")
        return ""
    
    try:
        images = convert_from_path(pdf_path, dpi=300)
        processor, model = get_ocr_model()
        
        full_text = ""
        for image in images:
            pixel_values = processor(image, return_tensors="pt").pixel_values
            if torch.cuda.is_available():
                pixel_values = pixel_values.to("cuda")
            
            generated_ids = model.generate(pixel_values)
            generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
            full_text += generated_text + "\n"
        
        return full_text
    except Exception as e:
        print(f"OCR failed: {e}")
        return ""

async def segment_by_topics(text: str, ideal_answer_text: str = None, question_paper_text: str = None) -> Dict[str, str]:
    """Segment text into topics using AI"""
    llm_pipeline = get_llm_pipeline()
    
    # Create prompt for topic extraction
    prompt = f"""Analyze the following answer text and identify different topics covered. 
Extract segments of text that belong to each topic. Return the topics and their corresponding text segments.

Answer text:
{text[:2000]}

Identify topics and extract relevant segments. Format: TOPIC_NAME: segment_text"""
    
    try:
        response = llm_pipeline(prompt, max_new_tokens=500, return_full_text=False)
        generated_text = response[0]['generated_text'] if isinstance(response, list) else str(response)
        
        # Parse topics from response
        topics = {}
        current_topic = None
        current_text = []
        
        for line in generated_text.split('\n'):
            if ':' in line and len(line.split(':')[0].strip()) < 50:
                if current_topic:
                    topics[current_topic] = ' '.join(current_text)
                current_topic = line.split(':')[0].strip()
                current_text = [line.split(':', 1)[1].strip()] if len(line.split(':', 1)) > 1 else []
            elif current_topic:
                current_text.append(line.strip())
        
        if current_topic:
            topics[current_topic] = ' '.join(current_text)
        
        # If no topics found, create default topics
        if not topics:
            # Split text into chunks and assign to topics
            words = text.split()
            chunk_size = len(words) // 5  # 5 topics
            for i in range(5):
                start = i * chunk_size
                end = (i + 1) * chunk_size if i < 4 else len(words)
                topic_name = f"Topic_{i+1}"
                topics[topic_name] = ' '.join(words[start:end])
        
        return topics
    except Exception as e:
        print(f"Topic extraction failed: {e}")
        # Fallback: simple segmentation
        words = text.split()
        chunk_size = len(words) // 5
        topics = {}
        for i in range(5):
            start = i * chunk_size
            end = (i + 1) * chunk_size if i < 4 else len(words)
            topics[f"Topic_{i+1}"] = ' '.join(words[start:end])
        return topics

async def score_answer_segment(student_segment: str, ideal_segment: str) -> float:
    """Score a student's answer segment against ideal answer"""
    if not ideal_segment or not student_segment:
        return 0.0
    
    llm_pipeline = get_llm_pipeline()
    
    prompt = f"""Compare the student's answer with the ideal answer and provide a score from 0 to 100.

Ideal Answer:
{ideal_segment[:500]}

Student Answer:
{student_segment[:500]}

Provide only a numerical score (0-100):"""
    
    try:
        response = llm_pipeline(prompt, max_new_tokens=10, return_full_text=False)
        score_text = response[0]['generated_text'] if isinstance(response, list) else str(response)
        
        # Extract number from response
        import re
        numbers = re.findall(r'\d+', score_text)
        if numbers:
            score = float(numbers[0])
            return min(100, max(0, score))
    except Exception as e:
        print(f"Scoring failed: {e}")
    
    # Fallback: simple similarity
    student_words = set(student_segment.lower().split())
    ideal_words = set(ideal_segment.lower().split())
    if len(ideal_words) == 0:
        return 0.0
    similarity = len(student_words.intersection(ideal_words)) / len(ideal_words)
    return similarity * 100

async def process_answer_sheet(pdf_path: str, exam_paper_id: int, db: Session) -> Dict[str, float]:
    """Process answer sheet: OCR, segment by topics, and score"""
    # Extract text from PDF
    answer_text = await extract_text_from_pdf(pdf_path)
    
    if not answer_text:
        raise Exception("Could not extract text from PDF")
    
    # Get exam paper and ideal answer
    exam_paper = db.query(ExamPaper).filter(ExamPaper.id == exam_paper_id).first()
    ideal_answer_text = ""
    if exam_paper and exam_paper.ideal_answer_path:
        ideal_answer_text = await extract_text_from_pdf(exam_paper.ideal_answer_path)
    
    # Segment by topics
    topic_segments = await segment_by_topics(answer_text, ideal_answer_text)
    
    # Score each topic
    topic_scores = {}
    ideal_segments = {}
    
    if ideal_answer_text:
        ideal_segments = await segment_by_topics(ideal_answer_text)
    
    # Save topic segments to folders
    topic_segments_dir = Path("uploads/topic_segments") / f"exam_{exam_paper_id}"
    topic_segments_dir.mkdir(parents=True, exist_ok=True)
    
    for topic, segment_text in topic_segments.items():
        # Save segment to file
        segment_file = topic_segments_dir / f"{topic.replace(' ', '_')}.txt"
        with open(segment_file, 'w', encoding='utf-8') as f:
            f.write(segment_text)
        
        # Score against ideal answer
        ideal_segment = ideal_segments.get(topic, "")
        score = await score_answer_segment(segment_text, ideal_segment)
        topic_scores[topic] = score
    
    return topic_scores

async def extract_topics_from_text(text: str) -> List[str]:
    """Extract list of topics from text"""
    topics_dict = await segment_by_topics(text)
    return list(topics_dict.keys())


