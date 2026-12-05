from typing import Annotated

from fastapi import APIRouter  , Depends , HTTPException , status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models

from database import get_db
from schemas import PostResponse , PostCreate , PostUpdate


router = APIRouter()

"""main.py if we add a route we gonna have  prefix so in main
py its gonna have a "/api/users" we can add it in main.py
"""

@router.get("", response_model=list[PostResponse]) # giving it the schemas so we got a list of PostResponse data type 
async def get_posts(db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.Post)) # query all of the posts
    posts = result.scalars().all()
    return posts

@router.put("/{post_id}",response_model=PostResponse)
async def update_post_full(post_id: int,post_data: PostCreate,db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    # Check if post exists
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post Not Found"
        )
    # Check if user_id match with post.user_id so the post blongs to the guy
    if post_data.user_id != post.user_id:
        result = await db.execute(select(models.User).where(models.User.id == post_data.user_id))
        user = result.scalars().first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User Not Found"
            )

    # Updating Fields its a put method not patch
    post.title = post_data.title
    post.content = post_data.content
    post.user_id = post_data.user_id
    
    await db.commit()
    await db.refresh(post,attribute_names=['author'])
    return post

@router.patch("/{post_id}",response_model=PostResponse)
async def update_post_partial(post_id: int,post_data: PostUpdate,db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    # Check if post exists
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post Not Found"
        )

    update_data = post_data.model_dump(exclude_unset=True)

    for field , value in update_data.items():
        setattr(post, field, value)

    await db.commit()
    await db.refresh(post,attribute_names=['author'])
    return post
 
@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: int,db:Annotated[AsyncSession,Depends(get_db)]): # post_id: int - > validation so basicly if any1 try to access the endpoint with invalid type like "/api/posts/hello" he cannot and its invalid
    result = await db.execute(select(models.Post).where(models.Post.id == post_id))
    posts = result.scalars().first()
    if  posts:
        return posts
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not Found") # Basic Rest Api type shi
   

@router.post(
        "",
        response_model=PostResponse,
        status_code=status.HTTP_201_CREATED
)
async def create_post(post: PostCreate,db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.User).where(models.User.id == post.user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found"
        )

    new_post = models.Post(
        title = post.title,
        content = post.content,
        user_id = post.user_id
    )

    db.add(new_post)
    await db.commit()
    await db.refresh(new_post, attribute_names=['author'])
    return new_post

@router.delete("/{post_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id:int,db:Annotated[AsyncSession,Depends(get_db)]):
    post = await db.get(models.Post, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    await db.delete(post)
    await db.commit()
    return {
        "message":"Post Deleted",
        "post_id":post_id
    }