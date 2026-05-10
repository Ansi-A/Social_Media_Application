from fastapi import FastAPI

from routers import post

from . import models 

from .database import engine
from routers import users,post,auth,votes
from fastapi.middleware.cors import CORSMiddleware
#models.Base.metadata.create_all(bind=engine)

app = FastAPI()
origins = ["http://localhost:4000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Hello World"}

 



app.include_router(post.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(votes.router)


                


                

    


	   
    


    

	
	       
           

    
            