from fastapi import FastAPI, Response,status,HTTPException,Depends, APIRouter,Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app import models,schemas,oauth2
from  app.database import get_db,engine
from typing import List, Optional



router= APIRouter(
    prefix="/posts",
    tags=["Posts"] 
)


@router.get("/",response_model=List[schemas.PostOut])
def get_posts(db :Session = Depends(get_db),
              limit:int=Query(2,ge=1, le=10),
              skip:int=Query(0,ge=0,le=10),
              search:Optional[str]=""):
   #ost= db.query(models.Post).filter(models.Post.title.contains(search)).order_by(models.Post.time_stamp.desc()).limit(limit).offset(skip).all()
    
   #result=db.query(models.Post,func.count(models.Vote.post_id).label("Votes")).join(models.Vote,models.Vote.post_id == models.Post.id , isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).order_by(models.Post.time_stamp.desc()).limit(limit).offset(skip).all()
    results = db.query(
    models.Post,
    func.count(models.Vote.post_id).label("votes")
).join(
    models.Vote,
    models.Vote.post_id == models.Post.id,
    isouter=True
).group_by(
    models.Post.id
).filter(models.Post.title.contains(search)).order_by(models.Post.created_at.desc()).limit(limit).offset(skip).all()
    print(results)   
    

    return results


   



@router.post("/",response_model=schemas.PostResponse,status_code=status.HTTP_201_CREATED)
def create_post(post:schemas.PostCreate,db :Session = Depends(get_db),current_user:int=Depends(oauth2.current_user)):
    
    new_post= models.Post(**post.model_dump(),owner_id=current_user.id)

    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    
    
    return new_post


@router.get("/{id}")
def get_post_by_id(id: int,db :Session = Depends(get_db),current_user:int=Depends(oauth2.current_user),response_model=schemas.PostOut):
  # get= db.query(models.Post)
    get= db.query(
    models.Post,
    func.count(models.Vote.post_id).label("votes")
).join(
    models.Vote,
    models.Vote.post_id == models.Post.id,
    isouter=True
).filter(models.Post.id == id).first()
    if not get:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id '{id}' was not found")
   
    return get


@router.delete("/{id}")
def delete_post_by_id(id: int,db :Session = Depends(get_db),current_user:int=Depends(oauth2.current_user)):
    deleted=db.query(models.Post).filter(models.Post.id == id)
    post=deleted.first()
    
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id '{id}' was not found")
    if post.owner_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Not authorized to perform requested action")
    deleted.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id}",status_code=status.HTTP_200_OK,response_model=schemas.PostCreate)
def update_post_by_id(id:int,post:schemas.PostCreate,db :Session = Depends(get_db),current_user:int=Depends(oauth2.current_user)):
    updated=db.query(models.Post).filter(models.Post.id == id)
    query=updated.first()
    if not query:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id '{id}' was not found")
    if query.owner_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Not authorized to perform requested action")
    updated.update(post.model_dump(), synchronize_session=False)
    db.commit()
 
    return query
	