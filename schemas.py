from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Activities(BaseModel):
    title: str
    activity_type: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    stress_category_id: Optional[Union[int, float]]=None
    content_steps: Optional[str]=None
    difficulty_level: Optional[str]=None
    is_unlocked: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadActivities(BaseModel):
    title: str
    activity_type: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    stress_category_id: Optional[Union[int, float]]=None
    content_steps: Optional[str]=None
    difficulty_level: Optional[str]=None
    is_unlocked: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Badges(BaseModel):
    badge_name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadBadges(BaseModel):
    badge_name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatMessages(BaseModel):
    user_id: int
    sender_type: str
    message_text: str
    sent_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    user_id: int
    sender_type: str
    message_text: str
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CheckIns(BaseModel):
    user_id: int
    stress_score: int
    mood: Optional[str]=None
    stress_category_id: Optional[Union[int, float]]=None
    custom_note: Optional[str]=None
    quest_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCheckIns(BaseModel):
    user_id: int
    stress_score: int
    mood: Optional[str]=None
    stress_category_id: Optional[Union[int, float]]=None
    custom_note: Optional[str]=None
    quest_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CompletedActivities(BaseModel):
    user_id: int
    activity_id: int
    completed_at_dt: Optional[Any]=None


class ReadCompletedActivities(BaseModel):
    user_id: int
    activity_id: int
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CrisisResources(BaseModel):
    resource_name: str
    description: Optional[str]=None
    contact_info: Optional[str]=None
    url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCrisisResources(BaseModel):
    resource_name: str
    description: Optional[str]=None
    contact_info: Optional[str]=None
    url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuestSteps(BaseModel):
    quest_id: int
    step_order: int
    description: Optional[str]=None
    activity_id: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None


class ReadQuestSteps(BaseModel):
    quest_id: int
    step_order: int
    description: Optional[str]=None
    activity_id: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Quests(BaseModel):
    user_id: int
    stress_category_id: Optional[Union[int, float]]=None
    title: str
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadQuests(BaseModel):
    user_id: int
    stress_category_id: Optional[Union[int, float]]=None
    title: str
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StressCategories(BaseModel):
    category_name: str
    icon_url: Optional[str]=None
    color_hex: Optional[str]=None
    response_template: Optional[str]=None
    default_quest_steps: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStressCategories(BaseModel):
    category_name: str
    icon_url: Optional[str]=None
    color_hex: Optional[str]=None
    response_template: Optional[str]=None
    default_quest_steps: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserBadges(BaseModel):
    user_id: int
    badge_id: int
    earned_at_dt: Optional[Any]=None


class ReadUserBadges(BaseModel):
    user_id: int
    badge_id: int
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_config: Optional[str]=None
    current_xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    streak_count: Optional[Union[int, float]]=None
    onboarding_completed: Optional[Union[int, float]]=None
    notification_preferences: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_config: Optional[str]=None
    current_xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    streak_count: Optional[Union[int, float]]=None
    onboarding_completed: Optional[Union[int, float]]=None
    notification_preferences: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostStressCategories(BaseModel):
    category_name: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    color_hex: Optional[str]=None
    response_template: Optional[str]=None
    default_quest_steps: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStressCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    category_name: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    color_hex: Optional[str]=None
    response_template: Optional[str]=None
    default_quest_steps: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserBadges(BaseModel):
    user_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompletedActivities(BaseModel):
    user_id: Union[int, float] = Field(...)
    activity_id: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompletedActivitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    activity_id: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_config: Optional[str]=None
    current_xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    streak_count: Optional[Union[int, float]]=None
    onboarding_completed: Optional[Union[int, float]]=None
    notification_preferences: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestSteps(BaseModel):
    quest_id: Union[int, float] = Field(...)
    step_order: Union[int, float] = Field(...)
    description: Optional[str]=None
    activity_id: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestStepsId(BaseModel):
    id: str = Field(..., max_length=100)
    quest_id: Union[int, float] = Field(...)
    step_order: Union[int, float] = Field(...)
    description: Optional[str]=None
    activity_id: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    user_id: Union[int, float] = Field(...)
    sender_type: str = Field(..., max_length=20)
    message_text: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    sender_type: str = Field(..., max_length=20)
    message_text: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCrisisResources(BaseModel):
    resource_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    contact_info: Optional[str]=None
    url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCrisisResourcesId(BaseModel):
    id: str = Field(..., max_length=100)
    resource_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    contact_info: Optional[str]=None
    url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuests(BaseModel):
    user_id: Union[int, float] = Field(...)
    stress_category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    stress_category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostActivities(BaseModel):
    title: str = Field(..., max_length=100)
    activity_type: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    stress_category_id: Optional[Union[int, float]]=None
    content_steps: Optional[str]=None
    difficulty_level: Optional[str]=None
    is_unlocked: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutActivitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=100)
    activity_type: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    stress_category_id: Optional[Union[int, float]]=None
    content_steps: Optional[str]=None
    difficulty_level: Optional[str]=None
    is_unlocked: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_config: Optional[str]=None
    current_xp: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    streak_count: Optional[Union[int, float]]=None
    onboarding_completed: Optional[Union[int, float]]=None
    notification_preferences: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBadges(BaseModel):
    badge_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCheckIns(BaseModel):
    user_id: Union[int, float] = Field(...)
    stress_score: Union[int, float] = Field(...)
    mood: Optional[str]=None
    stress_category_id: Optional[Union[int, float]]=None
    custom_note: Optional[str]=None
    quest_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    badge_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCheckInsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    stress_score: Union[int, float] = Field(...)
    mood: Optional[str]=None
    stress_category_id: Optional[Union[int, float]]=None
    custom_note: Optional[str]=None
    quest_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStressCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_stress_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStressCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_stress_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompletedActivitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_completed_activities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestStepsIdQueryParams(BaseModel):
    """Query parameter validation for get_quest_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCrisisResourcesIdQueryParams(BaseModel):
    """Query parameter validation for get_crisis_resources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCrisisResourcesIdQueryParams(BaseModel):
    """Query parameter validation for delete_crisis_resources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestsIdQueryParams(BaseModel):
    """Query parameter validation for get_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetActivitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_activities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteActivitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_activities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCheckInsIdQueryParams(BaseModel):
    """Query parameter validation for get_check_ins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestStepsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quest_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompletedActivitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_completed_activities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCheckInsIdQueryParams(BaseModel):
    """Query parameter validation for delete_check_ins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
