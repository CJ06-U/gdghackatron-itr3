from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func
from models import TopicAnalysis, AnswerSheet, Student, ExamPaper
from schemas import DashboardStats, TopicStats
import statistics

async def calculate_statistics(teacher_id: int, exam_paper_id: Optional[int], db: Session) -> DashboardStats:
    """Calculate overall statistics for dashboard"""
    # Get all answer sheets for this teacher
    query = db.query(AnswerSheet).join(ExamPaper).filter(ExamPaper.teacher_id == teacher_id)
    if exam_paper_id:
        query = query.filter(AnswerSheet.exam_paper_id == exam_paper_id)
    
    answer_sheets = query.all()
    answer_sheet_ids = [asheet.id for asheet in answer_sheets]
    
    if not answer_sheet_ids:
        return DashboardStats(
            overall_mean=0.0,
            overall_median=0.0,
            overall_mode=None,
            most_understood_topics=[],
            least_understood_topics=[],
            topic_stats=[],
            total_students=0,
            total_answer_sheets=0
        )
    
    # Get all scores
    all_scores = db.query(TopicAnalysis.score).filter(
        TopicAnalysis.answer_sheet_id.in_(answer_sheet_ids)
    ).all()
    scores = [score[0] for score in all_scores]
    
    if not scores:
        return DashboardStats(
            overall_mean=0.0,
            overall_median=0.0,
            overall_mode=None,
            most_understood_topics=[],
            least_understood_topics=[],
            topic_stats=[],
            total_students=len(set(asheet.student_id for asheet in answer_sheets)),
            total_answer_sheets=len(answer_sheets)
        )
    
    # Calculate overall statistics
    mean = statistics.mean(scores)
    median = statistics.median(scores)
    try:
        mode = statistics.mode(scores)
    except statistics.StatisticsError:
        mode = None
    
    # Get topic-wise statistics
    # Note: Using Python statistics for median as percentile_cont may not be available in all PostgreSQL versions
    topic_stats_query = db.query(
        TopicAnalysis.topic,
        func.avg(TopicAnalysis.score).label('mean'),
        func.min(TopicAnalysis.score).label('min'),
        func.max(TopicAnalysis.score).label('max'),
        func.count(TopicAnalysis.id).label('count')
    ).filter(
        TopicAnalysis.answer_sheet_id.in_(answer_sheet_ids)
    ).group_by(TopicAnalysis.topic).all()
    
    topic_stats_list = []
    topic_means = {}
    
    for row in topic_stats_query:
        topic = row.topic
        mean_score = float(row.mean)
        min_score = float(row.min)
        max_score = float(row.max)
        count = int(row.count)
        
        # Get all scores for this topic to calculate median and mode
        topic_scores = db.query(TopicAnalysis.score).filter(
            TopicAnalysis.topic == topic,
            TopicAnalysis.answer_sheet_id.in_(answer_sheet_ids)
        ).all()
        topic_score_list = [s[0] for s in topic_scores]
        
        # Calculate median
        median_score = statistics.median(topic_score_list) if topic_score_list else 0.0
        
        # Calculate mode
        try:
            topic_mode = statistics.mode(topic_score_list)
        except statistics.StatisticsError:
            topic_mode = None
        
        topic_stats_list.append(TopicStats(
            topic=topic,
            mean=mean_score,
            median=median_score,
            mode=topic_mode,
            min_score=min_score,
            max_score=max_score,
            count=count
        ))
        
        topic_means[topic] = mean_score
    
    # Find most and least understood topics
    sorted_topics = sorted(topic_means.items(), key=lambda x: x[1], reverse=True)
    most_understood = [t[0] for t in sorted_topics[:5]] if sorted_topics else []
    least_understood = [t[0] for t in sorted_topics[-5:]] if sorted_topics else []
    
    # Get unique students
    unique_students = len(set(asheet.student_id for asheet in answer_sheets))
    
    return DashboardStats(
        overall_mean=mean,
        overall_median=median,
        overall_mode=mode,
        most_understood_topics=most_understood,
        least_understood_topics=least_understood,
        topic_stats=topic_stats_list,
        total_students=unique_students,
        total_answer_sheets=len(answer_sheets)
    )

async def get_topic_analytics(topic_name: str, teacher_id: int, exam_paper_id: Optional[int], db: Session) -> Dict:
    """Get detailed analytics for a specific topic"""
    query = db.query(AnswerSheet).join(ExamPaper).filter(ExamPaper.teacher_id == teacher_id)
    if exam_paper_id:
        query = query.filter(AnswerSheet.exam_paper_id == exam_paper_id)
    
    answer_sheets = query.all()
    answer_sheet_ids = [asheet.id for asheet in answer_sheets]
    
    # Get scores for this topic
    topic_analyses = db.query(TopicAnalysis).filter(
        TopicAnalysis.topic == topic_name,
        TopicAnalysis.answer_sheet_id.in_(answer_sheet_ids)
    ).all()
    
    if not topic_analyses:
        return {
            "topic": topic_name,
            "mean": 0.0,
            "median": 0.0,
            "mode": None,
            "min": 0.0,
            "max": 0.0,
            "count": 0,
            "scores": []
        }
    
    scores = [ta.score for ta in topic_analyses]
    
    mean = statistics.mean(scores)
    median = statistics.median(scores)
    try:
        mode = statistics.mode(scores)
    except statistics.StatisticsError:
        mode = None
    
    return {
        "topic": topic_name,
        "mean": mean,
        "median": median,
        "mode": mode,
        "min": min(scores),
        "max": max(scores),
        "count": len(scores),
        "scores": scores
    }

