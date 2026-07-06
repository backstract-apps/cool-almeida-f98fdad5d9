from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Activities(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    activity_type = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    xp_reward = Column(Integer, nullable=True)
    stress_category_id = Column(Integer, nullable=True)
    content_steps = Column(String, nullable=True)
    difficulty_level = Column(String, nullable=True)
    is_unlocked = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Badges(Base):
    __tablename__ = "badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    badge_name = Column(String)
    description = Column(String, nullable=True)
    icon_url = Column(String, nullable=True)
    xp_threshold = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatMessages(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    sender_type = Column(String)
    message_text = Column(String)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CheckIns(Base):
    __tablename__ = "check_ins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    stress_score = Column(Integer)
    mood = Column(String, nullable=True)
    stress_category_id = Column(Integer, nullable=True)
    custom_note = Column(String, nullable=True)
    quest_generated = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CompletedActivities(Base):
    __tablename__ = "completed_activities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    activity_id = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CrisisResources(Base):
    __tablename__ = "crisis_resources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    resource_name = Column(String)
    description = Column(String, nullable=True)
    contact_info = Column(String, nullable=True)
    url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuestSteps(Base):
    __tablename__ = "quest_steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quest_id = Column(Integer)
    step_order = Column(Integer)
    description = Column(String, nullable=True)
    activity_id = Column(Integer, nullable=True)
    is_completed = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Quests(Base):
    __tablename__ = "quests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    stress_category_id = Column(Integer, nullable=True)
    title = Column(String)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StressCategories(Base):
    __tablename__ = "stress_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_name = Column(String)
    icon_url = Column(String, nullable=True)
    color_hex = Column(String, nullable=True)
    response_template = Column(String, nullable=True)
    default_quest_steps = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserBadges(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    badge_id = Column(Integer)
    earned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String)
    avatar_config = Column(String, nullable=True)
    current_xp = Column(Integer, nullable=True)
    level = Column(Integer, nullable=True)
    streak_count = Column(Integer, nullable=True)
    onboarding_completed = Column(Integer, nullable=True)
    notification_preferences = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


