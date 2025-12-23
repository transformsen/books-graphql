import urllib.parse
import strawberry
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from strawberry.fastapi import GraphQLRouter
import httpx

@strawberry.type
class Book:
    id: strawberry.ID
    title: str
    author: str
    year: int

    @strawberry.field
    async def author_info(self) -> Optional["Author"]:
        """Fetch author details from a (simulated) external API/endpoint.

        This demonstrates how GraphQL can combine data from multiple APIs in
        a single query. The resolver performs an async HTTP call to the
        FastAPI author endpoint defined below.
        """
        # URL-encode author name for safe URLs
        name = urllib.parse.quote(self.author, safe="")
        url = f"http://localhost:8000/authors/{name}"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                return Author(name=data["name"], bio=data.get("bio", ""), born=data.get("born"))
        return None

# In-memory "database" for the example
books_db: List[Book] = [
    Book(id="1", title="The Hobbit", author="J.R.R. Tolkien", year=1937),
    Book(id="2", title="1984", author="George Orwell", year=1949),
]

# Simple in-memory author "service" to demonstrate combining APIs
authors_db = {
    "J.R.R. Tolkien": {"name": "J.R.R. Tolkien", "bio": "English writer, poet, philologist, and academic.", "born": 1892},
    "George Orwell": {"name": "George Orwell", "bio": "English novelist, essayist, journalist and critic.", "born": 1903},
}

@strawberry.type
class Query:
    @strawberry.field
    def books(self) -> List[Book]:
        """Return the list of books."""
        return books_db

    @strawberry.field
    def authors(self) -> List["Author"]:
        """Return the list of authors from the in-memory authors_db."""
        return [Author(name=a["name"], bio=a.get("bio", ""), born=a.get("born")) for a in authors_db.values()]

    @strawberry.field
    def book(self, id: strawberry.ID) -> Optional[Book]:
        """Return a single book by id."""
        for b in books_db:
            if b.id == id:
                return b
        return None

    @strawberry.field
    async def author(self, name: str) -> Optional["Author"]:
        """GraphQL field that fetches author information by name using the
        same REST-style endpoint below. This demonstrates calling another
        API from a GraphQL resolver."""
        # call the internal REST endpoint to simulate an external API call
        name_q = urllib.parse.quote(name, safe="")
        url = f"http://localhost:8000/authors/{name_q}"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                return Author(name=data["name"], bio=data.get("bio", ""), born=data.get("born"))
        return None

@strawberry.type
class Mutation:
    @strawberry.mutation
    def add_book(self, title: str, author: str, year: int) -> Book:
        """Add a new book and return it."""
        new = Book(id=str(len(books_db) + 1), title=title, author=author, year=year)
        books_db.append(new)
        return new

    @strawberry.mutation
    def add_author(self, name: str, bio: str = "", born: Optional[int] = None) -> "Author":
        """Add a new author to the in-memory authors_db and return it."""
        if name in authors_db:
            raise HTTPException(status_code=400, detail="Author already exists")
        authors_db[name] = {"name": name, "bio": bio, "born": born}
        return Author(name=name, bio=bio, born=born)

    @strawberry.mutation
    def add_author_and_book(self, name: str, title: str, year: int, bio: str = "", born: Optional[int] = None) -> Book:
        """Add an author (if missing) and a book in one operation, returning the book."""
        if name not in authors_db:
            authors_db[name] = {"name": name, "bio": bio, "born": born}
        new = Book(id=str(len(books_db) + 1), title=title, author=name, year=year)
        books_db.append(new)
        return new


@strawberry.type
class Author:
    name: str
    bio: str
    born: Optional[int]


schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema)

app = FastAPI(title="Books GraphQL Example")
app.include_router(graphql_app, prefix="/graphql")

# Optional root endpoint to confirm service is up
@app.get("/")
def root():
    return {"message": "Books GraphQL service running. Visit /graphql"}


# REST endpoints that could live in a separate service. We expose them here
# to illustrate how GraphQL resolvers can call out to REST APIs and merge
# the results into the GraphQL response.


@app.get("/authors")
async def list_authors():
    return list(authors_db.values())


@app.get("/authors/{name}")
async def get_author(name: str):
    author = authors_db.get(name)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author
