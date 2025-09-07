from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import func
from sqlalchemy.orm import Session
from app import Oauth2, models, schemas
from app.database import get_db
from typing import List, Optional


router = APIRouter( prefix="/posts",
                    tags=["Posts"]
                    ) 

@router.get("/", response_model=list[schemas.PostOut])
def get_posts(db: Session = Depends(get_db), current_user: int = Depends(Oauth2.get_current_user),
              limit: int = 10, skip: int = 0,search:Optional[str] = ""):
    # cursor.execute("""SELECT * FROM posts """)
    # posts = cursor.fetchall()m
    
    #posts = db.query(models.Post).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()

    posts = db.query(models.Post, func.count(models.Vote.post_id).label("votes")) \
        .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).all()
   
    return  posts

@router.post("/",status_code= status.HTTP_201_CREATED, response_model=schemas.Post)
def create_post(post: schemas.PostCreate,db: Session = Depends(get_db), current_user: int = Depends(Oauth2.get_current_user)):

    print("current user id", current_user.id)
    new_post = models.Post(owner_id = current_user.id,**post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return  new_post

@router.get("/{id}",response_model=schemas.Post)
def get_post(id: int, db: Session = Depends(get_db), current_user: int = Depends(Oauth2.get_current_user)):

 
    post = db.query(models.Post, func.count(models.Vote.post_id).label("votes")) \
        .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.id == id).first()
    print("query value",post)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail= f"post with id : {id} not found")
        
    return  post


@router.delete("/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int,db: Session = Depends(get_db), current_user: int = Depends(Oauth2.get_current_user)):

    post_query = db.query(models.Post).filter(models.Post.id == id)  
    post = post_query.first(); 
    
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"the given index id: {id} Not Found ")
    
    if post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform this action")
    
    
    post_query.delete(synchronize_session=False)
    db.commit()
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/sql")
def test_post(db: Session = Depends(get_db)):

    post = db.query(models.Post).all()

    return {"success": post}

@router.put("/{id}")
def update_post(id: int, post: schemas.PostCreate, db: Session = Depends(get_db), current_user: int = Depends(Oauth2.get_current_user)):
    db_post = db.query(models.Post).filter(models.Post.id == id).first()

    if db_post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id {id} not found")
    
    if db_post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform this action")
    
    db_post.title = post.title
    db_post.content = post.content
    if post.published is not None:
        db_post.published = post.published  

    db.commit()
    db.refresh(db_post)

    return db_post
    
