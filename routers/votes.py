from fastapi import FastAPI, Response,status,HTTPException,Depends, APIRouter,Query
from sqlalchemy.orm import Session
from app import models,schemas,oauth2
from  app.database import get_db,engine
from typing import List, Optional


router= APIRouter(
    prefix="/votes",
    tags=["Votes"] 
)

@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.VoteResponse)
def vote(vote:schemas.Vote,db:Session=Depends(get_db),current_user:int=Depends(oauth2.current_user)):
   
    find_vode=db.query(models.Vote).filter(models.Vote.post_id==vote.post_id,models.Vote.user_id==current_user.id).first()
    
    
    if vote.dir==1:
        if find_vode:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"user with id '{current_user.id}' has already voted on post with id '{vote.post_id}'")
        else:
           
            new_vote=models.Vote(user_id=current_user.id, post_id=vote.post_id)
            new_vote_count=db.query(models.Post).filter(models.Post.id==vote.post_id).first()
            if not new_vote_count:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id '{vote.post_id}' does not exist")
            # posts table in this repo does not store vote_count; votes are derived via join.
            # Vote counting is handled in GET /posts/ query.
            
            db.add(new_vote)
            db.commit()
            return new_vote

    else:
        if not find_vode:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"vote does not exist")
        else:
                find_vote_count=db.query(models.Post).filter(models.Post.id==vote.post_id).first()
                if not find_vote_count:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id '{vote.post_id}' does not exist")
                # votes are derived via join; no vote_count column on posts.
                db.delete(find_vode)
                db.commit()
                return Response(status_code=status.HTTP_204_NO_CONTENT)


    
    
