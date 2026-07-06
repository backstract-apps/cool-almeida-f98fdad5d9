from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_stress_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStressCategories,
):
    category_name: str = raw_data.category_name
    icon_url: str = raw_data.icon_url
    color_hex: str = raw_data.color_hex
    response_template: str = raw_data.response_template
    default_quest_steps: str = raw_data.default_quest_steps
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon_url": icon_url,
        "color_hex": color_hex,
        "category_name": category_name,
        "created_at_dt": created_at_dt,
        "response_template": response_template,
        "default_quest_steps": default_quest_steps,
    }
    new_stress_categories = models.StressCategories(**record_to_be_added)
    db.add(new_stress_categories)
    db.commit()
    db.refresh(new_stress_categories)
    stress_categories_inserted_record = new_stress_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stress_categories_inserted_record": stress_categories_inserted_record
        },
    }
    return res


async def put_stress_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStressCategoriesId,
):
    id: str = raw_data.id
    category_name: str = raw_data.category_name
    icon_url: str = raw_data.icon_url
    color_hex: str = raw_data.color_hex
    response_template: str = raw_data.response_template
    default_quest_steps: str = raw_data.default_quest_steps
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StressCategories)
    query = query.filter(and_(models.StressCategories.id == id))
    stress_categories_edited_record = query.first()

    if stress_categories_edited_record:
        for key, value in {
            "id": id,
            "icon_url": icon_url,
            "color_hex": color_hex,
            "category_name": category_name,
            "created_at_dt": created_at_dt,
            "response_template": response_template,
            "default_quest_steps": default_quest_steps,
        }.items():
            setattr(stress_categories_edited_record, key, value)

        db.commit()

        db.refresh(stress_categories_edited_record)

        stress_categories_edited_record = (
            stress_categories_edited_record.to_dict()
            if hasattr(stress_categories_edited_record, "to_dict")
            else vars(stress_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stress_categories_edited_record": stress_categories_edited_record},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_stress_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.StressCategories)

    stress_categories_all = query.all()
    stress_categories_all = (
        [new_data.to_dict() for new_data in stress_categories_all]
        if stress_categories_all
        else stress_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stress_categories_all": stress_categories_all},
    }
    return res


async def get_stress_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StressCategories)
    query = query.filter(and_(models.StressCategories.id == id))

    stress_categories_one = query.first()

    stress_categories_one = (
        (
            stress_categories_one.to_dict()
            if hasattr(stress_categories_one, "to_dict")
            else vars(stress_categories_one)
        )
        if stress_categories_one
        else stress_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stress_categories_one": stress_categories_one},
    }
    return res


async def delete_stress_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StressCategories)
    query = query.filter(and_(models.StressCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stress_categories_deleted = record_to_delete.to_dict()
    else:
        stress_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stress_categories_deleted": stress_categories_deleted},
    }
    return res


async def get_user_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.UserBadges)

    user_badges_all = query.all()
    user_badges_all = (
        [new_data.to_dict() for new_data in user_badges_all]
        if user_badges_all
        else user_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_all": user_badges_all},
    }
    return res


async def get_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    user_badges_one = query.first()

    user_badges_one = (
        (
            user_badges_one.to_dict()
            if hasattr(user_badges_one, "to_dict")
            else vars(user_badges_one)
        )
        if user_badges_one
        else user_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_one": user_badges_one},
    }
    return res


async def post_user_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_id": badge_id,
        "earned_at_dt": earned_at_dt,
    }
    new_user_badges = models.UserBadges(**record_to_be_added)
    db.add(new_user_badges)
    db.commit()
    db.refresh(new_user_badges)
    user_badges_inserted_record = new_user_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_inserted_record": user_badges_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """H-eZm1vgDLF0sC2alomPCKNg8ozv3Ov4S-lalNSWEuw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_completed_activities(
    request: Request,
    db: Session,
):

    query = db.query(models.CompletedActivities)

    completed_activities_all = query.all()
    completed_activities_all = (
        [new_data.to_dict() for new_data in completed_activities_all]
        if completed_activities_all
        else completed_activities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"completed_activities_all": completed_activities_all},
    }
    return res


async def get_completed_activities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompletedActivities)
    query = query.filter(and_(models.CompletedActivities.id == id))

    completed_activities_one = query.first()

    completed_activities_one = (
        (
            completed_activities_one.to_dict()
            if hasattr(completed_activities_one, "to_dict")
            else vars(completed_activities_one)
        )
        if completed_activities_one
        else completed_activities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"completed_activities_one": completed_activities_one},
    }
    return res


async def post_completed_activities(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompletedActivities,
):
    user_id: Union[int, float] = raw_data.user_id
    activity_id: Union[int, float] = raw_data.activity_id
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "activity_id": activity_id,
        "completed_at_dt": completed_at_dt,
    }
    new_completed_activities = models.CompletedActivities(**record_to_be_added)
    db.add(new_completed_activities)
    db.commit()
    db.refresh(new_completed_activities)
    completed_activities_inserted_record = new_completed_activities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "completed_activities_inserted_record": completed_activities_inserted_record
        },
    }
    return res


async def put_completed_activities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompletedActivitiesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    activity_id: Union[int, float] = raw_data.activity_id
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.CompletedActivities)
    query = query.filter(and_(models.CompletedActivities.id == id))
    completed_activities_edited_record = query.first()

    if completed_activities_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "activity_id": activity_id,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(completed_activities_edited_record, key, value)

        db.commit()

        db.refresh(completed_activities_edited_record)

        completed_activities_edited_record = (
            completed_activities_edited_record.to_dict()
            if hasattr(completed_activities_edited_record, "to_dict")
            else vars(completed_activities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "completed_activities_edited_record": completed_activities_edited_record
        },
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def get_activities(
    request: Request,
    db: Session,
):

    query = db.query(models.Activities)

    activities_all = query.all()
    activities_all = (
        [new_data.to_dict() for new_data in activities_all]
        if activities_all
        else activities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activities_all": activities_all},
    }
    return res


async def get_check_ins(
    request: Request,
    db: Session,
):

    query = db.query(models.CheckIns)

    check_ins_all = query.all()
    check_ins_all = (
        [new_data.to_dict() for new_data in check_ins_all]
        if check_ins_all
        else check_ins_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"check_ins_all": check_ins_all},
    }
    return res


async def get_crisis_resources(
    request: Request,
    db: Session,
):

    query = db.query(models.CrisisResources)

    crisis_resources_all = query.all()
    crisis_resources_all = (
        [new_data.to_dict() for new_data in crisis_resources_all]
        if crisis_resources_all
        else crisis_resources_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crisis_resources_all": crisis_resources_all},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_config: str = raw_data.avatar_config
    current_xp: Union[int, float] = raw_data.current_xp
    level: Union[int, float] = raw_data.level
    streak_count: Union[int, float] = raw_data.streak_count
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    notification_preferences: str = raw_data.notification_preferences
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "level": level,
        "user_id": user_id,
        "username": username,
        "current_xp": current_xp,
        "streak_count": streak_count,
        "avatar_config": avatar_config,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "onboarding_completed": onboarding_completed,
        "notification_preferences": notification_preferences,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def get_quest_steps(
    request: Request,
    db: Session,
):

    query = db.query(models.QuestSteps)

    quest_steps_all = query.all()
    quest_steps_all = (
        [new_data.to_dict() for new_data in quest_steps_all]
        if quest_steps_all
        else quest_steps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_steps_all": quest_steps_all},
    }
    return res


async def get_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.Badges)

    badges_all = query.all()
    badges_all = (
        [new_data.to_dict() for new_data in badges_all] if badges_all else badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_all": badges_all},
    }
    return res


async def get_quest_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestSteps)
    query = query.filter(and_(models.QuestSteps.id == id))

    quest_steps_one = query.first()

    quest_steps_one = (
        (
            quest_steps_one.to_dict()
            if hasattr(quest_steps_one, "to_dict")
            else vars(quest_steps_one)
        )
        if quest_steps_one
        else quest_steps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_steps_one": quest_steps_one},
    }
    return res


async def post_quest_steps(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestSteps,
):
    quest_id: Union[int, float] = raw_data.quest_id
    step_order: Union[int, float] = raw_data.step_order
    description: str = raw_data.description
    activity_id: Union[int, float] = raw_data.activity_id
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "quest_id": quest_id,
        "step_order": step_order,
        "activity_id": activity_id,
        "description": description,
        "is_completed": is_completed,
        "completed_at_dt": completed_at_dt,
    }
    new_quest_steps = models.QuestSteps(**record_to_be_added)
    db.add(new_quest_steps)
    db.commit()
    db.refresh(new_quest_steps)
    quest_steps_inserted_record = new_quest_steps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_steps_inserted_record": quest_steps_inserted_record},
    }
    return res


async def put_quest_steps_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestStepsId,
):
    id: str = raw_data.id
    quest_id: Union[int, float] = raw_data.quest_id
    step_order: Union[int, float] = raw_data.step_order
    description: str = raw_data.description
    activity_id: Union[int, float] = raw_data.activity_id
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.QuestSteps)
    query = query.filter(and_(models.QuestSteps.id == id))
    quest_steps_edited_record = query.first()

    if quest_steps_edited_record:
        for key, value in {
            "id": id,
            "quest_id": quest_id,
            "step_order": step_order,
            "activity_id": activity_id,
            "description": description,
            "is_completed": is_completed,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(quest_steps_edited_record, key, value)

        db.commit()

        db.refresh(quest_steps_edited_record)

        quest_steps_edited_record = (
            quest_steps_edited_record.to_dict()
            if hasattr(quest_steps_edited_record, "to_dict")
            else vars(quest_steps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_steps_edited_record": quest_steps_edited_record},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    user_id: Union[int, float] = raw_data.user_id
    sender_type: str = raw_data.sender_type
    message_text: str = raw_data.message_text
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "sent_at_dt": sent_at_dt,
        "sender_type": sender_type,
        "message_text": message_text,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    sender_type: str = raw_data.sender_type
    message_text: str = raw_data.message_text
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "sent_at_dt": sent_at_dt,
            "sender_type": sender_type,
            "message_text": message_text,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_crisis_resources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrisisResources)
    query = query.filter(and_(models.CrisisResources.id == id))

    crisis_resources_one = query.first()

    crisis_resources_one = (
        (
            crisis_resources_one.to_dict()
            if hasattr(crisis_resources_one, "to_dict")
            else vars(crisis_resources_one)
        )
        if crisis_resources_one
        else crisis_resources_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crisis_resources_one": crisis_resources_one},
    }
    return res


async def post_crisis_resources(
    request: Request,
    db: Session,
    raw_data: schemas.PostCrisisResources,
):
    resource_name: str = raw_data.resource_name
    description: str = raw_data.description
    contact_info: str = raw_data.contact_info
    url: str = raw_data.url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "url": url,
        "description": description,
        "contact_info": contact_info,
        "created_at_dt": created_at_dt,
        "resource_name": resource_name,
    }
    new_crisis_resources = models.CrisisResources(**record_to_be_added)
    db.add(new_crisis_resources)
    db.commit()
    db.refresh(new_crisis_resources)
    crisis_resources_inserted_record = new_crisis_resources.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crisis_resources_inserted_record": crisis_resources_inserted_record},
    }
    return res


async def put_crisis_resources_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCrisisResourcesId,
):
    id: str = raw_data.id
    resource_name: str = raw_data.resource_name
    description: str = raw_data.description
    contact_info: str = raw_data.contact_info
    url: str = raw_data.url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CrisisResources)
    query = query.filter(and_(models.CrisisResources.id == id))
    crisis_resources_edited_record = query.first()

    if crisis_resources_edited_record:
        for key, value in {
            "id": id,
            "url": url,
            "description": description,
            "contact_info": contact_info,
            "created_at_dt": created_at_dt,
            "resource_name": resource_name,
        }.items():
            setattr(crisis_resources_edited_record, key, value)

        db.commit()

        db.refresh(crisis_resources_edited_record)

        crisis_resources_edited_record = (
            crisis_resources_edited_record.to_dict()
            if hasattr(crisis_resources_edited_record, "to_dict")
            else vars(crisis_resources_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crisis_resources_edited_record": crisis_resources_edited_record},
    }
    return res


async def put_user_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))
    user_badges_edited_record = query.first()

    if user_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_id": badge_id,
            "earned_at_dt": earned_at_dt,
        }.items():
            setattr(user_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_badges_edited_record)

        user_badges_edited_record = (
            user_badges_edited_record.to_dict()
            if hasattr(user_badges_edited_record, "to_dict")
            else vars(user_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_edited_record": user_badges_edited_record},
    }
    return res


async def delete_crisis_resources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrisisResources)
    query = query.filter(and_(models.CrisisResources.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crisis_resources_deleted = record_to_delete.to_dict()
    else:
        crisis_resources_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crisis_resources_deleted": crisis_resources_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_quests(
    request: Request,
    db: Session,
):

    query = db.query(models.Quests)

    quests_all = query.all()
    quests_all = (
        [new_data.to_dict() for new_data in quests_all] if quests_all else quests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_all": quests_all},
    }
    return res


async def get_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))

    quests_one = query.first()

    quests_one = (
        (quests_one.to_dict() if hasattr(quests_one, "to_dict") else vars(quests_one))
        if quests_one
        else quests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_one": quests_one},
    }
    return res


async def delete_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_badges_deleted = record_to_delete.to_dict()
    else:
        user_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_deleted": user_badges_deleted},
    }
    return res


async def post_quests(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuests,
):
    user_id: Union[int, float] = raw_data.user_id
    stress_category_id: Union[int, float] = raw_data.stress_category_id
    title: str = raw_data.title
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "stress_category_id": stress_category_id,
    }
    new_quests = models.Quests(**record_to_be_added)
    db.add(new_quests)
    db.commit()
    db.refresh(new_quests)
    quests_inserted_record = new_quests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_inserted_record": quests_inserted_record},
    }
    return res


async def put_quests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    stress_category_id: Union[int, float] = raw_data.stress_category_id
    title: str = raw_data.title
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))
    quests_edited_record = query.first()

    if quests_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "stress_category_id": stress_category_id,
        }.items():
            setattr(quests_edited_record, key, value)

        db.commit()

        db.refresh(quests_edited_record)

        quests_edited_record = (
            quests_edited_record.to_dict()
            if hasattr(quests_edited_record, "to_dict")
            else vars(quests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_edited_record": quests_edited_record},
    }
    return res


async def get_activities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Activities)
    query = query.filter(and_(models.Activities.id == id))

    activities_one = query.first()

    activities_one = (
        (
            activities_one.to_dict()
            if hasattr(activities_one, "to_dict")
            else vars(activities_one)
        )
        if activities_one
        else activities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activities_one": activities_one},
    }
    return res


async def post_activities(
    request: Request,
    db: Session,
    raw_data: schemas.PostActivities,
):
    title: str = raw_data.title
    activity_type: str = raw_data.activity_type
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    xp_reward: Union[int, float] = raw_data.xp_reward
    stress_category_id: Union[int, float] = raw_data.stress_category_id
    content_steps: str = raw_data.content_steps
    difficulty_level: str = raw_data.difficulty_level
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "xp_reward": xp_reward,
        "is_unlocked": is_unlocked,
        "activity_type": activity_type,
        "content_steps": content_steps,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "difficulty_level": difficulty_level,
        "duration_minutes": duration_minutes,
        "stress_category_id": stress_category_id,
    }
    new_activities = models.Activities(**record_to_be_added)
    db.add(new_activities)
    db.commit()
    db.refresh(new_activities)
    activities_inserted_record = new_activities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activities_inserted_record": activities_inserted_record},
    }
    return res


async def put_activities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutActivitiesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    activity_type: str = raw_data.activity_type
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    xp_reward: Union[int, float] = raw_data.xp_reward
    stress_category_id: Union[int, float] = raw_data.stress_category_id
    content_steps: str = raw_data.content_steps
    difficulty_level: str = raw_data.difficulty_level
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Activities)
    query = query.filter(and_(models.Activities.id == id))
    activities_edited_record = query.first()

    if activities_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "xp_reward": xp_reward,
            "is_unlocked": is_unlocked,
            "activity_type": activity_type,
            "content_steps": content_steps,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "difficulty_level": difficulty_level,
            "duration_minutes": duration_minutes,
            "stress_category_id": stress_category_id,
        }.items():
            setattr(activities_edited_record, key, value)

        db.commit()

        db.refresh(activities_edited_record)

        activities_edited_record = (
            activities_edited_record.to_dict()
            if hasattr(activities_edited_record, "to_dict")
            else vars(activities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activities_edited_record": activities_edited_record},
    }
    return res


async def delete_activities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Activities)
    query = query.filter(and_(models.Activities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        activities_deleted = record_to_delete.to_dict()
    else:
        activities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activities_deleted": activities_deleted},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_config: str = raw_data.avatar_config
    current_xp: Union[int, float] = raw_data.current_xp
    level: Union[int, float] = raw_data.level
    streak_count: Union[int, float] = raw_data.streak_count
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    notification_preferences: str = raw_data.notification_preferences
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "level": level,
            "user_id": user_id,
            "username": username,
            "current_xp": current_xp,
            "streak_count": streak_count,
            "avatar_config": avatar_config,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "onboarding_completed": onboarding_completed,
            "notification_preferences": notification_preferences,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    badges_one = query.first()

    badges_one = (
        (badges_one.to_dict() if hasattr(badges_one, "to_dict") else vars(badges_one))
        if badges_one
        else badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_one": badges_one},
    }
    return res


async def post_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostBadges,
):
    badge_name: str = raw_data.badge_name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    xp_threshold: Union[int, float] = raw_data.xp_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon_url": icon_url,
        "badge_name": badge_name,
        "description": description,
        "xp_threshold": xp_threshold,
        "created_at_dt": created_at_dt,
    }
    new_badges = models.Badges(**record_to_be_added)
    db.add(new_badges)
    db.commit()
    db.refresh(new_badges)
    badges_inserted_record = new_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_inserted_record": badges_inserted_record},
    }
    return res


async def get_check_ins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CheckIns)
    query = query.filter(and_(models.CheckIns.id == id))

    check_ins_one = query.first()

    check_ins_one = (
        (
            check_ins_one.to_dict()
            if hasattr(check_ins_one, "to_dict")
            else vars(check_ins_one)
        )
        if check_ins_one
        else check_ins_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"check_ins_one": check_ins_one},
    }
    return res


async def delete_quest_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestSteps)
    query = query.filter(and_(models.QuestSteps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quest_steps_deleted = record_to_delete.to_dict()
    else:
        quest_steps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_steps_deleted": quest_steps_deleted},
    }
    return res


async def post_check_ins(
    request: Request,
    db: Session,
    raw_data: schemas.PostCheckIns,
):
    user_id: Union[int, float] = raw_data.user_id
    stress_score: Union[int, float] = raw_data.stress_score
    mood: str = raw_data.mood
    stress_category_id: Union[int, float] = raw_data.stress_category_id
    custom_note: str = raw_data.custom_note
    quest_generated: Union[int, float] = raw_data.quest_generated
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "mood": mood,
        "user_id": user_id,
        "custom_note": custom_note,
        "stress_score": stress_score,
        "created_at_dt": created_at_dt,
        "quest_generated": quest_generated,
        "stress_category_id": stress_category_id,
    }
    new_check_ins = models.CheckIns(**record_to_be_added)
    db.add(new_check_ins)
    db.commit()
    db.refresh(new_check_ins)
    check_ins_inserted_record = new_check_ins.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"check_ins_inserted_record": check_ins_inserted_record},
    }
    return res


async def delete_completed_activities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompletedActivities)
    query = query.filter(and_(models.CompletedActivities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        completed_activities_deleted = record_to_delete.to_dict()
    else:
        completed_activities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"completed_activities_deleted": completed_activities_deleted},
    }
    return res


async def put_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBadgesId,
):
    id: str = raw_data.id
    badge_name: str = raw_data.badge_name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    xp_threshold: Union[int, float] = raw_data.xp_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))
    badges_edited_record = query.first()

    if badges_edited_record:
        for key, value in {
            "id": id,
            "icon_url": icon_url,
            "badge_name": badge_name,
            "description": description,
            "xp_threshold": xp_threshold,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(badges_edited_record, key, value)

        db.commit()

        db.refresh(badges_edited_record)

        badges_edited_record = (
            badges_edited_record.to_dict()
            if hasattr(badges_edited_record, "to_dict")
            else vars(badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_edited_record": badges_edited_record},
    }
    return res


async def delete_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        badges_deleted = record_to_delete.to_dict()
    else:
        badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_deleted": badges_deleted},
    }
    return res


async def delete_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quests_deleted = record_to_delete.to_dict()
    else:
        quests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_deleted": quests_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaG9iaGl0YW1pbmoyNUBuYXZndXJ1a3VsLm9yZyIsICJ1c2VyX2lkIjogIjU0ZTNjNjI5NDllZDQ5ZDdiYTc0NWYzMjQ0NTA4ZTIwIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlNob2JoaXRhTWluaiIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzkyNDAxMCwgImV4cGlyeV90aW1lIjogMTc4MzkyNDAxMH0GecPg9pp34vNqQYe4Q_pmS3wMwWVFn83GXROGpzghGoKTwG6S47EdDs0VyUKJ5bakfTzj5Tiz_78FFhPtRhgG",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_b86b76bd4ed244a4b12b4f2a57c82bef",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_check_ins_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCheckInsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    stress_score: Union[int, float] = raw_data.stress_score
    mood: str = raw_data.mood
    stress_category_id: Union[int, float] = raw_data.stress_category_id
    custom_note: str = raw_data.custom_note
    quest_generated: Union[int, float] = raw_data.quest_generated
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CheckIns)
    query = query.filter(and_(models.CheckIns.id == id))
    check_ins_edited_record = query.first()

    if check_ins_edited_record:
        for key, value in {
            "id": id,
            "mood": mood,
            "user_id": user_id,
            "custom_note": custom_note,
            "stress_score": stress_score,
            "created_at_dt": created_at_dt,
            "quest_generated": quest_generated,
            "stress_category_id": stress_category_id,
        }.items():
            setattr(check_ins_edited_record, key, value)

        db.commit()

        db.refresh(check_ins_edited_record)

        check_ins_edited_record = (
            check_ins_edited_record.to_dict()
            if hasattr(check_ins_edited_record, "to_dict")
            else vars(check_ins_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"check_ins_edited_record": check_ins_edited_record},
    }
    return res


async def delete_check_ins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CheckIns)
    query = query.filter(and_(models.CheckIns.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        check_ins_deleted = record_to_delete.to_dict()
    else:
        check_ins_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"check_ins_deleted": check_ins_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """H-eZm1vgDLF0sC2alomPCKNg8ozv3Ov4S-lalNSWEuw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """H-eZm1vgDLF0sC2alomPCKNg8ozv3Ov4S-lalNSWEuw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
