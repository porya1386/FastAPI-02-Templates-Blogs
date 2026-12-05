from typing import Annotated

from fastapi import APIRouter  , Depends , HTTPException , status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models

from database import get_db
from schemas import PostResponse , UserResponse , UserCreate , UserUpdate


router = APIRouter()

"""main.py if we add a route we gonna have for prefix so in main
py its gonna have a "/api/users" we can add it in main.py
"""

@router.post(
        "",
        response_model=UserResponse,
        status_code=status.HTTP_201_CREATED
)
# every func that need db will need a session and before that check that if yield is already created or not and check that kinda check the migrationg and makemigrations
async def create_user(user: UserCreate, db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.User).where(models.User.username == user.username)) # check if there is a exisitng user 
    existing_user = result.scalars().first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail = "User Already Exist",
        )

    result = await db.execute(select(models.User).where(models.User.email == user.email)) # check if there is a exisitng user 
    existing_user = result.scalars().first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail = "Email Already Exist",
        )

    
    new_user = models.User(
        username=user.username,
        email=user.email,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@router.get("",response_model=list[UserResponse])
async def get_users(db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.User).order_by(models.Post.date_posted.desc()))
    users = result.scalars().all()
    return users


@router.delete("/{user_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int , db:Annotated[AsyncSession,Depends(get_db)]):
    user = await db.get(models.User,user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found"
        )
    await db.delete(user)
    await db.commit()

@router.get("/{user_id}",response_model=UserResponse)
async def get_user(user_id: int, db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(
        select(models.User).where(models.User.id == user_id),
    )
    user = result.scalars().first()

    if user:
        return user

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,detail="User Not Found"
    )
     
@router.get("/{user_id}/posts",response_model=list[PostResponse])
async def get_user_posts(user_id: int, db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found"
        )

    result = await db.execute(select(models.Post).options(selectinload(models.Post.author)).where(models.Post.user_id == user_id).order_by(models.Post.date_posted.desc()))
    posts = result.scalars().all()

    return posts


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user( user_id: int, user_update: UserUpdate, db:Annotated[AsyncSession,Depends(get_db)],):
    # Check user exist
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found"
        )

    if user_update.username is not None and user_update.username != user.username:
        result = await db.execute(select(models.User).where(models.User.username == user_update.username))
        existing_user = result.scalars().first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username Already Exist"
            )

    if user_update.email is not None and user_update.email != user.email:
        result = await db.execute(select(models.User.email).where (models.User.email == user_update.email))
        existing_email = result.scalars.first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User Email Already Registered"
            )
    # if we wanted we could use a loop for it but we can check it by hand either 
    # update_data = user_update.model_dump(exclude_unset=True)
    # for field , value in update_data:
    #     setattr(user,field , value )
    if  user_update.username is not None:
        user.username = user_update.username
    if user_update.email is not None:
        user.email = user_update.email
    if user_update.image_file is not None:
        user.image_file = user_update.image_file

    await db.commit()
    await db.refresh(user)
    return user   
