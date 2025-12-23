# Books GraphQL Example (Python)

This is a small example GraphQL API using `strawberry-graphql` + `fastapi`.

Quick steps (PowerShell on Windows):

1. Create & activate venv

```powershell
cd books-graphql
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

 # Books GraphQL Example (Python)

Lightweight example demonstrating a GraphQL API using `strawberry-graphql` and `fastapi`.
This repository provides a small in-memory example for local development and experimentation.

**Prerequisites**
- **Python**: 3.10+ recommended
- **Windows PowerShell** (instructions below target PowerShell)

**Local setup (PowerShell)**

Run these commands to create a virtual environment, activate it, install dependencies, and start the server:

```powershell
cd books-graphql
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8000
```

The GraphQL UI will be available at `http://localhost:8000/graphql`.

**GraphQL: Queries & Mutations**
Note: Strawberry exposes field names in camelCase by default (e.g. Python `author_info` → GraphQL `authorInfo`).

- **Get all books**:

```graphql
query {
  books {
    id
    title
    author
    year
  }
}
```

- **Get all authors** (added in this example):

```graphql
query {
  authors {
    name
    bio
    born
  }
}
```

- **Get a book and its author details** (book resolver calls REST endpoint):

```graphql
query {
  book(id: "1") {
    id
    title
    author
    year
    authorInfo {
      name
      bio
      born
    }
  }
}
```

- **Add a book** (mutation):

```graphql
mutation {
  addBook(title: "Dune", author: "Frank Herbert", year: 1965) {
    id
    title
    author
    year
  }
}
```

- **Add an author** (mutation added to server):

```graphql
mutation {
  addAuthor(name: "Isaac Asimov", bio: "American writer", born: 1920) {
    name
    bio
    born
  }
}
```

- **Add an author and a book in one operation**:

```graphql
mutation {
  addAuthorAndBook(
    name: "Ursula K. Le Guin",
    title: "The Left Hand of Darkness",
    year: 1969,
    bio: "American author",
    born: 1929
  ) {
    id
    title
    author
    year
  }
}
```

**REST endpoints**
- `GET /authors` — list all authors
- `GET /authors/{name}` — fetch one author by name

Use these to inspect or mock calls the GraphQL resolvers make.

**Notes & Caveats**
- Data is kept in-memory via `books_db` and `authors_db`; restarting the server resets data.
- The example includes a simple resolver (`Book.author_info`) that performs an async HTTP call to the local REST endpoint to demonstrate combining data from multiple APIs.
- For development, ensure `requirements.txt` has `fastapi`, `uvicorn`, `strawberry-graphql`, and `httpx`. If missing, install them directly:

```powershell
pip install fastapi uvicorn strawberry-graphql httpx
```

**Troubleshooting**
- If the GraphQL UI doesn't load, confirm the server is running and listening on port `8000` and that the virtual environment is activated.
- If imports fail locally (e.g. `strawberry`), run the `pip install` step above.

---
