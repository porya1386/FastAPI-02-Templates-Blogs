from fastapi import Depends ,FastAPI, Request , HTTPException , status 
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError

from starlette.exceptions import HTTPException as StarletteHTTPException # fastapi built in on starlette and starlette that raise the erorr not fastapi

from contextlib import asynccontextmanager
from fastapi.exception_handlers import ( http_exception_handler , request_validation_exception_handler)


from schemas import ( 
    PostCreate , 
    PostResponse , 
    PostUpdate ,
    UserCreate , 
    UserResponse , 
    UserUpdate
 ) # We dont need post base that other inherite from

from typing import Annotated

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models
from database import Base , engine, get_db


@asynccontextmanager
async def lifespan(app : FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all) # every time we start our app it do makemigrations with async
    yield
    # ShutDown
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"),name="static")
app.mount("/media", StaticFiles(directory="media"),name="media")
templates = Jinja2Templates(directory="templates")





@app.get("/", include_in_schema=False, name="home")
@app.get("/posts", include_in_schema=False, name="posts")
async def home(request: Request, db: Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.Post).options(selectinload(models.Post.author))) # QUERY inload eager loading so we load 2 query insted of lazy loading 
    posts = result.scalars().all() # ORM
    return templates.TemplateResponse(
        request,
        "home.html",
        {"posts": posts, "title": "Home"},
    )


@app.post(
        "/api/users",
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


@app.get("/api/users",response_model=list[UserResponse])
async def get_users(db:Annotated[AsyncSession,Depends(get_db)]):
    users = await db.execute(select(models.User)).scalars().all()
    return users


@app.delete("/api/users/{user_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int , db:Annotated[AsyncSession,Depends(get_db)]):
    user = await db.get(models.User,user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found"
        )
    await db.delete(user)
    await db.commit()

@app.get("/api/users/{user_id}",response_model=UserResponse)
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
     
@app.get("/api/users/{user_id}/posts",response_model=list[PostResponse])
async def get_user_posts(user_id: int, db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found"
        )

    result = await db.execute(select(models.Post).options(selectinload(models.Post.author)).where(models.Post.user_id == user_id))
    posts = result.scalars().all()

    return posts


@app.patch("/api/users/{user_id}", response_model=UserResponse)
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



@app.get("/api/posts", response_model=list[PostResponse]) # giving it the schemas so we got a list of PostResponse data type 
async def get_posts(db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.Post)) # query all of the posts
    posts = result.scalars().all()
    return posts

@app.put("/api/posts/{post_id}",response_model=PostResponse)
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

@app.patch("/api/posts/{post_id}",response_model=PostResponse)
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
 




@app.get("/api/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: int,db:Annotated[AsyncSession,Depends(get_db)]): # post_id: int - > validation so basicly if any1 try to access the endpoint with invalid type like "/api/posts/hello" he cannot and its invalid
    result = await db.execute(select(models.Post).where(models.Post.id == post_id))
    posts = result.scalars().first()
    if  posts:
        return posts
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not Found") # Basic Rest Api type shi
   

@app.post(
        "/api/posts",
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

@app.get("/posts/{post_id}", include_in_schema=False)
async def post_page(request: Request, post_id: int, db: Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.Post).options(selectinload(models.Post.author)).where (models.Post.id == post_id))
    post = result.scalars().first()

    if post:
        title = post.title[:50]
        return templates.TemplateResponse(
            request,
            "post.html",
            {
                "post":post,"title":title,
            }

        )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Post Not Found"
    )
@app.delete("/api/posts/{post_id}",status_code=status.HTTP_204_NO_CONTENT)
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
@app.get("/users/{user_id}/posts",include_in_schema=False, name="user_posts")
async def user_posts_page(request: Request, user_id: int,db:Annotated[AsyncSession,Depends(get_db)]):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found"
        )

    result = await db.execute(select(models.Post).options(selectinload(models.Post.author)).where(models.Post.user_id == user_id))
    posts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "user_posts.html",
        {"posts":posts, "user":user, "title": f"{user.username}'s Posts"},
    )
#custom not found error built in on starlette
@app.exception_handler(StarletteHTTPException)
async def general_http_exception_handler(request: Request,exception : StarletteHTTPException):


    if request.url.path.startswith("/api"): # if someone is calling the api we gonna show them json respone insted of html
        return await http_exception_handler(request,exception)
    
    message = (
        exception.detail
        if exception.detail # if expection.detail = True Else Custom error message
        else "An Erorr occurred. Please check youre request and try again." # Some custom general erorr message if we dont have any details already for it
    )

    return templates.TemplateResponse( # returining the function we created to the error.html like message title etc
        request,
        "error.html",
        {
            "status_code":exception.status_code,
            "title": exception.status_code,
            "message":message,
        },
        status_code=exception.status_code, # we will past this for getting the right code so we dont get 200 for every error (browser)
    )

#validation handler for custom html errors and json resposnse
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request,excpetion: RequestValidationError):
    if request.url.path.startswith("/api"):
        return await request_validation_exception_handler(request,excpetion)


    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code":status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title":status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check youre input and try again."
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )