from pydantic import BaseModel , ConfigDict , Field , EmailStr
from datetime import datetime

class UserBase(BaseModel):
    username: str = Field(min_length=1,max_length=50)
    email: str = Field(max_length=120)


class UserCreate(UserBase):
    password:str = Field(min_length=8)


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int 
    username: str
    image_file: str | None
    image_path: str

class UserPrivate(UserPublic):
    email: EmailStr

class UserUpdate(UserBase):
    username: str | None = Field(default=None,min_length=1,max_length=50)
    email: str | None = Field(default=None,max_length=120)
    image_file: str | None = Field(default=None,min_length=1,max_length=50)


class Token(BaseModel):
    access_token: str
    token_type: str



class PostBase(BaseModel):
    title: str = Field(min_length=1,max_length=100)
    content: str = Field(min_length=1)
   

class PostUpdate(PostBase):
    title: str | None = Field(default=None,min_length=1,max_length=100)
    content: str | None = Field(default=None,min_length=1)
    

class PostCreate(PostBase):
    user_id : int # TEMPORARY


class PostResponse(PostBase):
    model_config =  ConfigDict(from_attributes=True) # We allow it to read attr so insted of post.title we can get post.1 an attr so we get both kwrgs and args

    id: int
    user_id : int 
    date_posted: datetime
    author : UserPublic

