from typing import Optional

from fastapi import FastAPI, HTTPException, status, Response
from fastapi.params import Body
from pydantic import BaseModel
from random import randrange
import time

#tool to conect python and postgres
import psycopg2
from psycopg2.extras import RealDictCursor

app= FastAPI()

class post(BaseModel):
    title: str
    content: str
    published: bool = True

while True:
  try:
    conn= psycopg2.connect(host= 'localhost', database= 'fastapi', user= 'postgres', password= '123',
                          cursor_factory=RealDictCursor)
    cursor= conn.cursor()
    print("db connected succesfully")
    break
  except Exception as error:
    print("db connection failed")
    print(error)
    time.sleep(1)

my_posts= [{'title': 'agenda', 'content':'build jarvis', 'id':1}, 
           {'title': 'character', 'content': 'work like mr.elon musk', 'id': 2}]

def find_posts(id):
    for p in my_posts:
        if id == p['id']:
            return p
        
def find_index_posts(id):
    for i in range(len(my_posts)):
        if my_posts[i]['id']== id:
            return i

@app.get("/")
def root():
    return {"message": "hello world"}

@app.get("/posts")
def get_posts():
    cursor.execute(""" select * from posts """)
    posts= cursor.fetchall()
    print(posts)
    return {"data": posts}

@app.post("/posts", status_code= status.HTTP_201_CREATED)
def create_posts(post: post):
    cursor.execute(""" insert into posts (title, content, published) values (%s, %s, %s) returning * """,
                   (post.title, post.content, post.published))
    
    new_post= cursor.fetchone()
    conn.commit()
    return {"new_post": new_post}

@app.get("/posts/{id}")
def get_posts(id: int):
    cursor.execute(""" select * from posts where id= %s """,
                   (str(id)))
    content= cursor.fetchone()
    if not content:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail= f"post with is {id} was not found")
    return content

@app.delete("/delete/{id}", status_code= status.HTTP_204_NO_CONTENT)
def delete_posts(id: int):
    cursor.execute(""" delete from posts where id = %s returning * """, 
                   (str(id)))
    deleted_post= cursor.fetchone()
    conn.commit()

    if deleted_post == None:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND,
                            detail= f"post with id: {id} does not exist")
    
    return Response(status_code= status.HTTP_204_NO_CONTENT)

@app.put("/update/{id}")
def update_post(id: int, post: post):
    cursor.execute(""" update posts set title = %s, content = %s, published = %s where id= %s returning * """,
    (post.title, post.content, post.published, str(id)))

    updated_post= cursor.fetchone()
    if updated_post== None:
                raise HTTPException(status_code= status.HTTP_404_NOT_FOUND,
                            detail= f"post with id: {id} does not exist")
    conn.commit()
    return updated_post